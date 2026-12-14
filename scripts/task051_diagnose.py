"""TASK-051 diagnosis: why the PPO agents do not beat uniform random (TRAIN fires only).

Records every episode on the first N train cases at B=2: the first observation, all scripted
rules, timing variants of `downwind`, the tuned (K1-K3) and frozen-settings (base-0..2) models
deterministically and stochastically, uniform random, the action sequences and the policy's
probabilities at the first decision. No evaluation fire is loaded.

  python scripts/task051_diagnose.py --sample <run-1>/sample-train.pkl --models <json> --out <dir>
"""
import argparse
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
TIMINGS = {"d01": (0, 1), "d02": (0, 2), "d12": (1, 2), "d23": (2, 3), "d0": (0,), "d1": (1,)}
RANDOM_SEEDS = (0, 1, 2)
STOCHASTIC_SAMPLES = 2

_STATE = {}


def _init(sample, n_cases, models):
    try:
        import torch
        torch.set_num_threads(1)
    except ImportError:
        pass
    with open(sample, "rb") as fh:
        cases = pickle.load(fh)[:n_cases]
    bl.slim_cases(cases)
    _STATE["env"] = bl.make_env(cases, BUDGET)
    _STATE["models"] = {label: bl.load_model(rec["path"], rec["sha256"]) for label, rec in models.items()}


def _recording(act):
    actions = []

    def wrapped(env, obs):
        a = int(act(env, obs))
        actions.append(dict(decision=int(env.decision_index), action=a,
                            legal=int(env.action_masks()[1:].sum())))
        return a
    return wrapped, actions


def _episode(env, i, act):
    rec, actions = _recording(act)
    row = bl.run_policy(env, i, BUDGET, rec)
    row["actions"] = actions
    return row


def _timed_downwind(allowed):
    rule = bl.rule_actor("downwind")

    def act(env, obs):
        return rule(env, obs) if env.decision_index in allowed else 0
    return act


def _random(seed):
    rng = np.random.default_rng(seed)

    def act(env, _obs):
        return int(rng.choice(np.flatnonzero(env.action_masks())))
    return act


def _model(model, deterministic, seed=None):
    import torch

    def act(env, obs):
        if seed is not None:
            torch.manual_seed(seed * 100 + env.decision_index)
        a, _ = model.predict(obs, action_masks=env.action_masks(), deterministic=deterministic)
        return int(a)
    return act


def _first_probs(model, env, i):
    import torch
    obs, _ = env.reset(options=dict(case_index=i, budget=BUDGET))
    mask = np.asarray(env.action_masks(), dtype=bool)
    with torch.no_grad():
        dist = model.policy.get_distribution(torch.as_tensor(obs[None], dtype=torch.float32),
                                             action_masks=mask[None])
        p = dist.distribution.probs.numpy()[0]
        value = float(model.policy.predict_values(torch.as_tensor(obs[None], dtype=torch.float32))[0, 0])
    return [float(x) for x in p], value


def _case(i):
    env, models = _STATE["env"], _STATE["models"]
    obs0, _ = env.reset(options=dict(case_index=i, budget=BUDGET))
    out = dict(index=i, case=env.case.name, fire=bl.fire_of(env.case.name),
               noop_new_cells=int(env.noop_total), obs0=[float(x) for x in obs0],
               legal0=[bool(x) for x in env.action_masks()], episodes={})
    eps = out["episodes"]
    eps["noop"] = _episode(env, i, lambda e, o: 0)
    for name in bl.RULES:
        eps["rule:" + name] = _episode(env, i, bl.rule_actor(name))
    for tag, allowed in TIMINGS.items():
        eps["downwind@" + tag] = _episode(env, i, _timed_downwind(allowed))
    for k in RANDOM_SEEDS:
        eps["random:%d" % k] = _episode(env, i, _random(1000 * k + i))
    out["models"] = {}
    for label, model in models.items():
        eps["det:" + label] = _episode(env, i, _model(model, True))
        for s in range(STOCHASTIC_SAMPLES):
            eps["sto:%s:%d" % (label, s)] = _episode(env, i, _model(model, False, seed=1000 * s + i))
        probs, value = _first_probs(model, env, i)
        out["models"][label] = dict(first_probs=probs, value0=value)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sample", required=True)
    ap.add_argument("--models", required=True, help="JSON {label: {path, sha256}}")
    ap.add_argument("--cases", type=int, default=120)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    if Path(args.sample).name != "sample-train.pkl":
        raise SystemExit("diagnosis reads only the train split")
    models = json.loads(Path(args.models).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    done_path = out / "cases.jsonl"
    done = set()
    if done_path.exists():
        done = {json.loads(line)["index"] for line in done_path.read_text(encoding="utf-8").splitlines()}
    todo = [i for i in range(args.cases) if i not in done]
    with ProcessPoolExecutor(args.workers, initializer=_init,
                             initargs=(args.sample, args.cases, models)) as pool, \
            open(done_path, "a", encoding="utf-8") as fh:
        for n, row in enumerate(pool.map(_case, todo), 1):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if n % 10 == 0:
                print("%d/%d cases" % (n + len(done), args.cases), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
