"""TASK-051 runner: budget learning and fine-tuning on the dispatch platform (ADR-071).

Pilot (timing only; outcomes are discarded before anything is written):
  python scripts/run_task051_budget_learning.py --pilot --workers 3

Full run (only with the frozen plan; refuses a different config in the same output dir):
  python scripts/run_task051_budget_learning.py --config configs/frozen/task-051-budget-learning-v1.json \
      --out .local/task-051/run-1 --workers 3

Needs the RL extra (requirements/rl-windows-py311.freeze.txt). Synthetic fires only; no FEDS,
VALIDATION or TEST data. Per-seed results are written as they finish, so a stopped run resumes.
"""
import argparse
import hashlib
import json
import os
import pickle
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from wildfire_rl import budget_learning as bl  # noqa: E402
from wildfire_rl import budget_response as br  # noqa: E402

REPORT = ROOT / "reports" / "synthetic" / "task-051-budget-learning-v1.json"


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _lower_priority():
    try:
        os.nice(19)
    except (AttributeError, OSError):
        if sys.platform == "win32":
            import ctypes
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, 0x4000)  # BELOW_NORMAL
    try:
        import torch
        torch.set_num_threads(1)
    except ImportError:
        pass


# --------------------------------------------------------------- sample

def _build_one(args):
    seed, salt, variants, min_growth, max_attempts = args
    return bl.build_cases((seed,), salt, variants, min_growth=min_growth, max_attempts=max_attempts)


def build_sample(pool, seeds, salt, variants, cfg):
    jobs = [(s, salt, tuple(variants), cfg["min_noop_growth_cells"], cfg["max_attempts"]) for s in seeds]
    cases, log = [], dict(excluded_seeds=[], excluded_variants=[], fires=0, cases=[])
    for part, plog in pool.map(_build_one, jobs):
        cases += part
        for key in ("excluded_seeds", "excluded_variants", "cases"):
            log[key] += plog[key]
        log["fires"] += plog["fires"]
    return cases, log


# --------------------------------------------------------------- rules

_SAMPLE = {}


def _load(path):
    if path not in _SAMPLE:
        with open(path, "rb") as fh:
            _SAMPLE[path] = pickle.load(fh)
    return _SAMPLE[path]


def _rule_job(args):
    path, which, name, budget, min_growth = args
    cases = _load(path)[which]
    env = bl.make_env(cases, budget, min_growth)
    return bl.evaluate(env, bl.rule_actor(name), (budget,), name)


def _oracle_job(args):
    """Per-case oracle of ADR-067 (upper bound only, biased upwards) and its cross-seed replay."""
    path, index = args
    res = br.evaluate_case(_load(path)["eval"][index], "dispatch")
    return dict(case=res["case"], oracle=res["oracle"], cross_seed=res["cross_seed"],
                episodes=res["episodes"])


# --------------------------------------------------------------- agents

def _seed_job(args):
    path, seed, cfg, ckpt_dir = args
    sample = _load(path)
    train, evals, g = sample["train"], sample["eval"], cfg["min_noop_growth_cells"]
    settings = cfg["learner"]["settings"]
    started = time.time()
    out = dict(seed=seed, checkpoints={}, rows=[], seconds={})
    t = time.time()
    base = bl.train(bl.make_env(train, cfg["base_budget"], g), cfg["learner"]["base_decisions"],
                    seed=seed, settings=settings)
    out["seconds"]["base"] = time.time() - t
    out["checkpoints"]["base"] = bl.save_model(base, Path(ckpt_dir) / ("seed%d-base.zip" % seed))
    variants = {"ft%d" % b: b for b in cfg["target_budgets"]}
    variants["control"] = cfg["base_budget"]
    for label, budget in variants.items():
        t = time.time()
        model = bl.load_model(out["checkpoints"]["base"]["path"], out["checkpoints"]["base"]["sha256"])
        model = bl.train(bl.make_env(train, budget, g), cfg["learner"]["finetune_decisions"],
                         seed=seed, model=model)
        out["seconds"][label] = time.time() - t
        out["checkpoints"][label] = bl.save_model(model, Path(ckpt_dir) / ("seed%d-%s.zip" % (seed, label)))
    plan = [("base", b) for b in cfg["eval_budgets"]]
    plan += [("ft%d" % b, b) for b in cfg["target_budgets"]]
    plan += [("control", b) for b in cfg["target_budgets"]]
    t = time.time()
    for label, budget in plan:
        rec = out["checkpoints"][label]
        model = bl.load_model(rec["path"], rec["sha256"])
        env = bl.make_env(evals, budget, g)
        for row in bl.evaluate(env, bl.model_actor(model), (budget,), label):
            row["seed"] = seed
            out["rows"].append(row)
    out["seconds"]["eval"] = time.time() - t
    out["seconds"]["total"] = time.time() - started
    return out


# --------------------------------------------------------------- analysis

def _agent_matrix(rows, label, budget, seeds, fires, key="saved"):
    m = np.zeros((len(seeds), len(fires)))
    for i, s in enumerate(seeds):
        pf = bl.per_fire([r for r in rows if r["policy"] == label and r["budget"] == budget
                          and r["seed"] == s], key)
        for j, f in enumerate(fires):
            m[i, j] = pf[f]
    return m


def analyse(cfg, agent_rows, rule_eval_rows, best_fixed, oracle_rows=()):
    seeds = cfg["learner"]["training_seeds"]
    fires = sorted({bl.fire_of(r["case"]) for r in rule_eval_rows})
    for label in {r["policy"] for r in agent_rows}:
        for b in {r["budget"] for r in agent_rows if r["policy"] == label}:
            for s in seeds:
                got = sorted(r["case"] for r in agent_rows
                             if r["policy"] == label and r["budget"] == b and r["seed"] == s)
                ref = sorted(r["case"] for r in rule_eval_rows
                             if r["policy"] == "downwind" and r["budget"] == b)
                if got != ref:
                    raise ValueError("agent %s B%d seed %d is not paired with the rules" % (label, b, s))
    stats = cfg["statistics"]

    def rule_pf(name, b, key="saved"):
        return bl.per_fire([r for r in rule_eval_rows if r["policy"] == name and r["budget"] == b], key)

    def agent(label, b, key="saved"):
        return _agent_matrix(agent_rows, label, b, seeds, fires, key)

    contrasts = {}
    B0 = cfg["base_budget"]
    contrasts["C1_base_minus_downwind_B%d" % B0] = agent("base", B0) - np.array(
        [rule_pf("downwind", B0)[f] for f in fires])
    bf = best_fixed[str(B0)]
    contrasts["C1_base_minus_best_fixed_B%d" % B0] = agent("base", B0) - np.array(
        [rule_pf(bf, B0)[f] for f in fires])
    for b in cfg["target_budgets"]:
        contrasts["C2_ft_minus_base_B%d" % b] = agent("ft%d" % b, b) - agent("base", b)
        contrasts["C2k_ft_minus_control_B%d" % b] = agent("ft%d" % b, b) - agent("control", b)
    pvals, results = {}, {}
    for name, m in contrasts.items():
        fire_means = m.mean(axis=0)
        pvals[name] = bl.sign_flip_test(fire_means, n=stats["sign_flip_resamples"], seed=stats["seed"])
        lo, hi = bl.two_level_bootstrap(m, n=stats["bootstrap_resamples"], seed=stats["seed"])
        seed_means = m.mean(axis=1)
        results[name] = dict(p=pvals[name], ci95=[lo, hi], fires=len(fires),
                             seed_min=float(seed_means.min()), seed_max=float(seed_means.max()),
                             **bl.describe(fire_means))
    adjusted = bl.holm(pvals)
    for name in results:
        r = results[name]
        r["p_holm"] = adjusted[name]
        r["helps"] = bl.helps(adjusted[name], r["mean"], r["ci95"][0], stats["min_effect"])
    safety = {}
    checks = [("base", B0)] + [("ft%d" % b, b) for b in cfg["target_budgets"]]
    for label, b in checks:
        cc = agent(label, b, "close_calls") - np.array([rule_pf("downwind", b, "close_calls")[f] for f in fires])
        lost_agent = sum(r["units_lost"] for r in agent_rows if r["policy"] == label and r["budget"] == b)
        lost_rule = sum(r["units_lost"] for r in rule_eval_rows if r["policy"] == "downwind" and r["budget"] == b)
        lo, hi = bl.two_level_bootstrap(cc, n=stats["bootstrap_resamples"], seed=stats["seed"])
        per_seed_lost = lost_agent / len(seeds)
        safety["%s_B%d" % (label, b)] = dict(
            close_call_diff_mean=float(cc.mean()), close_call_diff_ci95=[lo, hi],
            units_lost_agent_per_seed=per_seed_lost, units_lost_downwind=lost_rule,
            non_inferior=bool(hi <= cfg["safety"]["close_call_margin"] and per_seed_lost <= lost_rule))
    conclusions = {}
    for b in cfg["target_budgets"]:
        both = results["C2_ft_minus_base_B%d" % b]["helps"] and results["C2k_ft_minus_control_B%d" % b]["helps"]
        conclusions["finetuning_helps_B%d" % b] = bool(both and safety["ft%d_B%d" % (b, b)]["non_inferior"])
    conclusions["C1_base_beats_rules"] = bool(
        results["C1_base_minus_downwind_B%d" % B0]["helps"]
        and results["C1_base_minus_best_fixed_B%d" % B0]["helps"]
        and safety["base_B%d" % B0]["non_inferior"])
    secondary = {}
    for b in cfg["eval_budgets"]:
        for name in bl.RULES:
            secondary["%s_B%d" % (name, b)] = float(np.mean(list(rule_pf(name, b).values())))
    for label in ["base"] + ["ft%d" % b for b in cfg["target_budgets"]] + ["control"]:
        for b in sorted({r["budget"] for r in agent_rows if r["policy"] == label}):
            secondary["%s_B%d" % (label, b)] = float(agent(label, b).mean())
    b_lo, b_hi = min(cfg["eval_budgets"]), max(cfg["eval_budgets"])
    for name in list(bl.RULES) + ["base"]:
        if "%s_B%d" % (name, b_lo) in secondary and "%s_B%d" % (name, b_hi) in secondary:
            secondary["%s_B%d_minus_B%d" % (name, b_hi, b_lo)] = (
                secondary["%s_B%d" % (name, b_hi)] - secondary["%s_B%d" % (name, b_lo)])
    for b in cfg["eval_budgets"]:
        for kind, name in (("oracle", "oracle_upper_bound_B%d"), ("cross_seed", "oracle_cross_seed_B%d")):
            vals = {}
            for r in oracle_rows:
                if r[kind].get(str(b)) is not None:
                    vals.setdefault(bl.fire_of(r["case"]), []).append(r[kind][str(b)])
            if vals:
                secondary[name % b] = float(np.mean([np.mean(v) for v in vals.values()]))
    return dict(primary_tests=results, conclusions=conclusions, safety=safety,
                secondary_means=secondary)


# --------------------------------------------------------------- main

def _pilot_worker(args):
    """One worker's timing; returns seconds only (outcomes are dropped here)."""
    path, worker, steps, episodes = args
    sample = _load(path)
    train, evals = sample["train"], sample["eval"]
    out = {}
    t = time.time()
    model = bl.train(bl.make_env(train, bl.BASE_BUDGET), steps, seed=worker)
    out["train_seconds_per_decision"] = (time.time() - t) / steps
    env = bl.make_env(evals, bl.BASE_BUDGET)
    for name, act in (("agent", bl.model_actor(model)), ("rule", bl.rule_actor("downwind"))):
        t = time.time()
        for k in range(episodes):
            bl.run_policy(env, k % len(evals), bl.BASE_BUDGET, act)
        out["%s_eval_seconds_per_episode" % name] = (time.time() - t) / episodes
    t = time.time()
    n = br.evaluate_case(evals[worker % len(evals)], "dispatch")["episodes"]
    out["oracle_seconds_per_case"] = time.time() - t
    out["oracle_episodes_per_case"] = n
    return out


def pilot(args):
    """Timing only, with the workers running in parallel as in the full run.

    No saved fractions, returns or safety counts leave the workers."""
    cfg = dict(min_noop_growth_cells=bl.MIN_GROWTH_CELLS, max_attempts=bl.MAX_ATTEMPTS)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    timing = {}
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        t = time.time()
        train, tlog = build_sample(pool, bl.PILOT_SEEDS, "TASK051-pilot-train", bl.TRAIN_VARIANTS, cfg)
        evals, elog = build_sample(pool, bl.PILOT_SEEDS, "TASK051-pilot-eval", bl.EVAL_VARIANTS, cfg)
        timing["sample_seconds_per_seed"] = (time.time() - t) / (2 * len(bl.PILOT_SEEDS))
        timing["pilot_seeds"] = list(bl.PILOT_SEEDS)
        timing["pilot_fires_accepted"] = tlog["fires"]
        timing["pilot_train_cases"], timing["pilot_eval_cases"] = len(train), len(evals)
        path = out / "pilot-sample.pkl"
        with open(path, "wb") as fh:
            pickle.dump(dict(train=train, eval=evals), fh)
        t = time.time()
        jobs = [(str(path), w, args.pilot_steps, args.pilot_episodes) for w in range(args.workers)]
        workers = list(pool.map(_pilot_worker, jobs))
        timing["parallel_wall_seconds"] = time.time() - t
    timing["per_worker"] = workers
    for key in workers[0]:
        timing["mean_" + key] = float(np.mean([w[key] for w in workers]))
    timing["settings"] = dict(pilot_steps=args.pilot_steps, pilot_episodes=args.pilot_episodes)
    timing["environment"] = dict(platform=platform.platform(), processor=platform.processor(),
                                 python=platform.python_version(), workers=args.workers,
                                 logical_cpus=os.cpu_count())
    (out / "pilot-timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(timing, indent=2))


def check_config(cfg):
    """The frozen plan must match the tested module constants and the learner defaults."""
    from wildfire_rl.common_control_rl import PPO_SETTINGS
    expected = dict(
        task="TASK-051",
        seeds=dict(train=list(bl.TRAIN_SEEDS), eval=list(bl.EVAL_SEEDS)),
        salts=dict(train=bl.TRAIN_SALT, eval=bl.EVAL_SALT),
        variants=dict(train=list(bl.TRAIN_VARIANTS), eval=list(bl.EVAL_VARIANTS)),
        min_noop_growth_cells=bl.MIN_GROWTH_CELLS, max_attempts=bl.MAX_ATTEMPTS,
        base_budget=bl.BASE_BUDGET, target_budgets=list(bl.TARGET_BUDGETS),
        eval_budgets=list(bl.EVAL_BUDGETS), policies=list(bl.RULES))
    for key, value in expected.items():
        if cfg.get(key) != value:
            raise SystemExit("config %r differs from the tested module" % key)
    if cfg["learner"]["settings"] != PPO_SETTINGS:
        raise SystemExit("learner settings differ from common_control_rl.PPO_SETTINGS")
    if len(cfg["learner"]["training_seeds"]) != 10:
        raise SystemExit("ADR-030 requires 10 training seeds")


def full(args):
    cfg_path = Path(args.config)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    check_config(cfg)
    digest = sha256_file(cfg_path)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = out / "config.sha256"
    if stamp.exists() and stamp.read_text().strip() != digest:
        raise SystemExit("output directory belongs to a different config")
    stamp.write_text(digest + "\n")
    started = time.time()
    sample_path = out / "sample.pkl"
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        if sample_path.exists():
            with open(sample_path, "rb") as fh:
                sample = pickle.load(fh)
        else:
            train, tlog = build_sample(pool, cfg["seeds"]["train"], cfg["salts"]["train"],
                                       cfg["variants"]["train"], cfg)
            evals, elog = build_sample(pool, cfg["seeds"]["eval"], cfg["salts"]["eval"],
                                       cfg["variants"]["eval"], cfg)
            sample = dict(train=train, eval=evals, train_log=tlog, eval_log=elog)
            with open(sample_path, "wb") as fh:
                pickle.dump(sample, fh)
        print("sample: %d train / %d eval cases" % (len(sample["train"]), len(sample["eval"])), flush=True)
        path = str(sample_path)
        rules_path = out / "rules.json"
        if rules_path.exists():
            rules = json.loads(rules_path.read_text(encoding="utf-8"))
        else:
            g = cfg["min_noop_growth_cells"]
            jobs = [(path, w, n, b, g) for w in ("train", "eval") for b in cfg["eval_budgets"] for n in bl.RULES]
            parts = list(pool.map(_rule_job, jobs))
            rules = dict(train=[r for (j, p) in zip(jobs, parts) if j[1] == "train" for r in p],
                         eval=[r for (j, p) in zip(jobs, parts) if j[1] == "eval" for r in p])
            rules["oracle"] = list(pool.map(_oracle_job, [(path, i) for i in range(len(sample["eval"]))]))
            rules_path.write_text(json.dumps(rules) + "\n", encoding="utf-8")
        print("rules done", flush=True)
        ckpt = out / "checkpoints"
        todo = [s for s in cfg["learner"]["training_seeds"] if not (out / ("seed%d.json" % s)).exists()]
        jobs = [(path, s, cfg, str(ckpt)) for s in todo]
        for res in pool.map(_seed_job, jobs):
            (out / ("seed%d.json" % res["seed"])).write_text(json.dumps(res) + "\n", encoding="utf-8")
            print("seed %d done in %.0f s" % (res["seed"], res["seconds"]["total"]), flush=True)
    agent_rows, seeds_info = [], {}
    for s in cfg["learner"]["training_seeds"]:
        res = json.loads((out / ("seed%d.json" % s)).read_text(encoding="utf-8"))
        agent_rows += res["rows"]
        seeds_info[str(s)] = dict(checkpoints=res["checkpoints"], seconds=res["seconds"])
    best_fixed = {str(b): bl.choose_best_fixed(rules["train"], b)[0] for b in cfg["eval_budgets"]}
    report = dict(
        schema_version="task-051-budget-learning/1.0", task="TASK-051", adr=cfg["adr"],
        config=cfg_path.as_posix(), config_sha256=digest,
        code_commit=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                   text=True).stdout.strip(),
        data="synthetic procedural fires only; no FEDS, VALIDATION or TEST 2024 data",
        sample=dict(train_log={k: v for k, v in sample["train_log"].items()},
                    eval_log={k: v for k, v in sample["eval_log"].items()}),
        best_fixed_on_train=best_fixed,
        analysis=analyse(cfg, agent_rows, rules["eval"], best_fixed, rules["oracle"]),
        seeds=seeds_info,
        environment=dict(platform=platform.platform(), processor=platform.processor(),
                         python=platform.python_version(), workers=args.workers),
        wall_seconds_this_invocation=round(time.time() - started, 1))
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    rows_path = out / "rows.json"
    rows_path.write_text(json.dumps(dict(agents=agent_rows, rules=rules)) + "\n", encoding="utf-8")
    print("report:", report_path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--pilot-steps", type=int, default=800)
    parser.add_argument("--pilot-episodes", type=int, default=12)
    parser.add_argument("--config")
    parser.add_argument("--out", default=str(ROOT / ".local" / "task-051" / "pilot"))
    parser.add_argument("--report", default=str(REPORT))
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    if args.pilot:
        pilot(args)
    elif args.config:
        full(args)
    else:
        parser.error("--pilot or --config is required")


if __name__ == "__main__":
    main()
