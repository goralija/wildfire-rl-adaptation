"""TASK-051 learnability check (ADR-072 addendum), on TRAIN fires only.

Reads base-<s> checkpoints and SB3 logs from a run directory and applies the criterion fixed
before the run: at least 2 of 3 seeds have mean normalized entropy <= 0.85 on the initial
observation AND a mean saved fraction above the uniform random legal policy, on the first
60 training cases at B=2. No evaluation fire is touched.

  python scripts/task051_learncheck.py --run .local/task-051/run-1 --seeds 0,1,2
"""
import argparse
import csv
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from wildfire_rl import budget_learning as bl  # noqa: E402

BUDGET = 2
N_CASES = 60
ENTROPY_MAX = 0.85
RANDOM_SEEDS = (0, 1, 2, 3, 4)


def _train_cases(sample, lo=0, hi=N_CASES):
    """Train cases lo..hi-1 from sample-train.pkl (or sample.pkl); never the evaluation fires."""
    sample = Path(sample)
    if sample.is_dir():
        split = sample / "sample-train.pkl"
        sample = split if split.exists() else sample / "sample.pkl"
    with open(sample, "rb") as fh:
        data = pickle.load(fh)
    cases = (data["train"] if isinstance(data, dict) else data)[lo:hi]
    bl.slim_cases(cases)
    return cases


def random_actor(seed):
    rng = np.random.default_rng(seed)

    def act(env, _obs):
        legal = np.flatnonzero(env.action_masks())
        return int(rng.choice(legal))
    return act


def normalized_entropy(model, env, n):
    import torch
    out = []
    for i in range(n):
        obs, _ = env.reset(options=dict(case_index=i, budget=BUDGET))
        mask = np.asarray(env.action_masks(), dtype=bool)
        with torch.no_grad():
            dist = model.policy.get_distribution(
                torch.as_tensor(obs[None], dtype=torch.float32), action_masks=mask[None])
            p = dist.distribution.probs.numpy()[0][mask]
        k = int(mask.sum())
        h = float(-(p[p > 0] * np.log(p[p > 0])).sum())
        out.append(h / np.log(k) if k > 1 else 0.0)
    return out


def _worker(args):
    kind, run, label, extra, sample, lo, hi = args
    try:
        import torch
        torch.set_num_threads(1)
    except ImportError:
        pass
    cases = _train_cases(sample, lo, hi)
    env = bl.make_env(cases, BUDGET)
    if kind == "model":
        rec = json.loads((Path(run) / "jobs" / ("%s.json" % label)).read_text())["checkpoint"]
        model = bl.load_model(rec["path"], rec["sha256"])
        rows = bl.evaluate(env, bl.model_actor(model), (BUDGET,), label)
        return dict(label=label, rows=rows, entropy=normalized_entropy(model, env, len(cases)))
    if kind == "random":
        return dict(label=label, rows=bl.evaluate(env, random_actor(extra), (BUDGET,), label))
    return dict(label=label, rows=bl.evaluate(env, bl.rule_actor(label), (BUDGET,), label))


def curve(run, label):
    path = Path(run) / "logs" / label / "progress.csv"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    def col(key):
        return [float(r[key]) for r in rows if r.get(key) not in (None, "")]

    def ends(key):
        v = col(key)
        if not v:
            return None
        k = max(1, len(v) // 10)
        return dict(first10pct=float(np.mean(v[:k])), last10pct=float(np.mean(v[-k:])))
    return dict(updates=len(rows), ep_rew_mean=ends("rollout/ep_rew_mean"),
                entropy_loss=ends("train/entropy_loss"), approx_kl=ends("train/approx_kl"),
                clip_fraction=ends("train/clip_fraction"),
                explained_variance=ends("train/explained_variance"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", required=True)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--labels", help="model labels in <run>/jobs (default base-<seed>)")
    ap.add_argument("--sample", help="sample-train.pkl or a run directory (default --run)")
    ap.add_argument("--cases", default="0:%d" % N_CASES, help="train case range lo:hi")
    ap.add_argument("--select", action="store_true",
                    help="ADR-073 tuning: apply budget_learning.choose_learner to the labels")
    args = ap.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    lo, hi = (int(x) for x in args.cases.split(":"))
    sample = args.sample or args.run
    labels = (args.labels.split(",") if args.labels
              else ["base-%d" % int(s) for s in args.seeds.split(",")])
    jobs = [("model", args.run, label, None) for label in labels]
    jobs += [("random", args.run, "random-%d" % k, k) for k in RANDOM_SEEDS]
    jobs += [("rule", args.run, name, None) for name in bl.RULES]
    jobs = [j + (sample, lo, hi) for j in jobs]
    with ProcessPoolExecutor(args.workers) as pool:
        res = {r["label"]: r for r in pool.map(_worker, jobs)}

    def mean_saved(label):
        return float(np.mean([r["saved"] for r in res[label]["rows"]]))
    random_mean = float(np.mean([mean_saved("random-%d" % k) for k in RANDOM_SEEDS]))
    rules = {name: mean_saved(name) for name in bl.RULES}
    best = max(bl.RULES, key=lambda n: (rules[n], -bl.RULES.index(n)))
    per_seed, passes = {}, 0
    for label in labels:
        ent = res[label]["entropy"]
        saved = mean_saved(label)
        ok = bool(np.mean(ent) <= ENTROPY_MAX and saved > random_mean)
        passes += ok
        per_seed[label] = dict(
            mean_normalized_entropy=float(np.mean(ent)), max_normalized_entropy=float(np.max(ent)),
            saved=saved, minus_random=saved - random_mean, minus_downwind=saved - rules["downwind"],
            minus_best_fixed_in_sample=saved - rules[best], lines_mean=float(np.mean(
                [r["lines"] for r in res[label]["rows"]])), passes=ok, curve=curve(args.run, label))
    report = dict(
        task="TASK-051 learnability check (ADR-072 addendum)", data="TRAIN fires only",
        cases=len(res["downwind"]["rows"]), case_range=[lo, hi], budget=BUDGET,
        criterion="at least 2 of %d seeds: mean normalized entropy <= %.2f and saved > uniform random"
                  % (len(labels), ENTROPY_MAX),
        uniform_random_saved=random_mean,
        uniform_random_per_seed={k: mean_saved("random-%d" % k) for k in RANDOM_SEEDS},
        rules_saved=rules, best_fixed_in_sample=best, seeds=per_seed,
        seeds_passing=passes, verdict="PASS" if passes >= 2 else "FAIL")
    if args.select:
        rows = {label: dict(entropy=per_seed[label]["mean_normalized_entropy"],
                            saved=per_seed[label]["saved"]) for label in labels}
        chosen = bl.choose_learner(rows, random_mean)
        report.update(task="TASK-051 learner tuning (ADR-073)", chosen=chosen,
                      verdict="CHOSEN" if chosen else "NONE")
        report.pop("seeds_passing")
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
