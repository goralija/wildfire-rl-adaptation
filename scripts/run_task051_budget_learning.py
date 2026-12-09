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


def _split_path(path, which):
    p = Path(path)
    return p.with_name("%s-%s%s" % (p.stem, which, p.suffix))


def write_splits(path, sample):
    """One file per split, so a worker holds only the cases its job needs."""
    for which in ("train", "eval"):
        with open(_split_path(path, which), "wb") as fh:
            pickle.dump(sample[which], fh)


def _load(path, which):
    """The ``which`` split, from its own file when written; one split in memory per worker."""
    key = (str(path), which)
    if key not in _SAMPLE:
        _SAMPLE.clear()  # drop the other split before loading this one
        split = _split_path(path, which)
        if split.exists():
            with open(split, "rb") as fh:
                _SAMPLE[key] = pickle.load(fh)
        else:
            with open(path, "rb") as fh:
                _SAMPLE[key] = pickle.load(fh)[which]
        bl.slim_cases(_SAMPLE[key])  # a third less memory per worker; same results (tested)
    return _SAMPLE[key]


# --------------------------------------------------------------- agents

def _fresh(path):
    """A checkpoint left by a job that did not finish (no result file) is removed first."""
    path = Path(path)
    if path.exists():
        path.unlink()
    return path


def _log_dir(ckpt, name):
    """SB3 per-update diagnostics (progress.csv) next to the checkpoints (ADR-072 addendum)."""
    return Path(ckpt).parent / "logs" / name


def _base_job(path, cfg, ckpt, seed):
    train, g = _load(path, "train"), cfg["min_noop_growth_cells"]
    env = bl.make_env(train, cfg["base_budget"], g, **env_options(cfg))
    every = cfg["learner"].get("checkpoint_every")
    if every:  # ADR-076: periodic checkpoints, a stopped job resumes from the last one
        model = bl.train_chunked(env, cfg["learner"]["base_decisions"], seed=seed,
                                 settings=cfg["learner"]["settings"], chunk=int(every),
                                 partial=Path(ckpt) / ("seed%d-base.partial.zip" % seed),
                                 log_dir=_log_dir(ckpt, "base-%d" % seed))
    else:
        model = bl.train(env, cfg["learner"]["base_decisions"], seed=seed,
                         settings=cfg["learner"]["settings"], log_dir=_log_dir(ckpt, "base-%d" % seed))
    return dict(checkpoint=bl.save_model(model, _fresh(Path(ckpt) / ("seed%d-base.zip" % seed))))


def _finetune_job(path, cfg, ckpt, seed, label, budget, base):
    train, g = _load(path, "train"), cfg["min_noop_growth_cells"]
    model = bl.load_model(base["path"], base["sha256"])
    model = bl.train(bl.make_env(train, budget, g, **env_options(cfg)), cfg["learner"]["finetune_decisions"], seed=seed,
                     model=model, log_dir=_log_dir(ckpt, "%s-%d" % (label, seed)))
    return dict(checkpoint=bl.save_model(model, _fresh(Path(ckpt) / ("seed%d-%s.zip" % (seed, label)))))


def _eval_job(path, cfg, seed, label, budget, rec):
    evals, g = _load(path, "eval"), cfg["min_noop_growth_cells"]
    model = bl.load_model(rec["path"], rec["sha256"])
    rows = bl.evaluate(bl.make_env(evals, budget, g, **env_options(cfg)), bl.model_actor(model), (budget,), label)
    for row in rows:
        row["seed"] = seed
    return dict(rows=rows)


def _rules_job(path, cfg, which, name, budget):
    cases = _load(path, which)
    env = bl.make_env(cases, budget, cfg["min_noop_growth_cells"], **env_options(cfg))
    return dict(rows=bl.evaluate(env, bl.rule_actor(name), (budget,), name))


def _oracle_job(path, cfg, index):
    """Per-case oracle of ADR-067 (upper bound only, biased upwards) and its cross-seed replay."""
    res = br.evaluate_case(_load(path, "eval")[index], "dispatch")
    return dict(case=res["case"], oracle=res["oracle"], cross_seed=res["cross_seed"],
                episodes=res["episodes"])


_JOBS = dict(base=_base_job, finetune=_finetune_job, eval=_eval_job, rules=_rules_job,
             oracle=_oracle_job)


def _run_job(job):
    kind, path, cfg, args, kwargs = job
    started = time.time()
    try:
        result = _JOBS[kind](path, cfg, *args, **kwargs)
    finally:
        for cases in _SAMPLE.values():
            bl.release_caches(cases)
    result["seconds"] = time.time() - started
    return result


def job_plan(cfg, n_eval, ckpt):
    """All jobs as (name, kind, deps, build). ``build(done)`` returns (args, kwargs).

    Listed in scheduling priority: the learner chain first, rules and oracle fill idle workers."""
    plan = []
    for s in cfg["learner"]["training_seeds"]:
        plan.append(("base-%d" % s, "base", (), lambda done, s=s: ((ckpt, s), {})))
    tuned = [("ft%d" % b, b) for b in cfg["target_budgets"]] + [("control", cfg["base_budget"])]
    for s in cfg["learner"]["training_seeds"]:
        for label, b in tuned:
            plan.append(("%s-%d" % (label, s), "finetune", ("base-%d" % s,),
                         lambda done, s=s, label=label, b=b:
                         ((ckpt, s, label, b, done["base-%d" % s]["checkpoint"]), {})))
    evals = [("base", b) for b in cfg["eval_budgets"]]
    evals += [("ft%d" % b, b) for b in cfg["target_budgets"]]
    evals += [("control", b) for b in cfg["target_budgets"]]
    for s in cfg["learner"]["training_seeds"]:
        for label, b in evals:
            dep = "%s-%d" % (label, s)
            plan.append(("eval-%s-B%d-%d" % (label, b, s), "eval", (dep,),
                         lambda done, s=s, label=label, b=b, dep=dep:
                         ((s, label, b, done[dep]["checkpoint"]), {})))
    for which in ("train", "eval"):
        for b in cfg["eval_budgets"]:
            for name in bl.RULES:
                plan.append(("rules-%s-%s-B%d" % (which, name, b), "rules", (),
                             lambda done, which=which, name=name, b=b: ((which, name, b), {})))
    if not env_options(cfg):  # the ADR-067 oracle knows only the frozen dispatch setting
        for i in range(n_eval):
            plan.append(("oracle-%d" % i, "oracle", (), lambda done, i=i: ((i,), {})))
    return plan


def run_jobs(pool, plan, path, cfg, jobs_dir, workers, log=print):
    """Dependency-aware scheduling; each finished job is written at once, so a run resumes."""
    from concurrent.futures import FIRST_COMPLETED, wait
    jobs_dir.mkdir(parents=True, exist_ok=True)
    done = {}
    for name, *_ in plan:
        f = jobs_dir / (name + ".json")
        if f.exists():
            done[name] = json.loads(f.read_text(encoding="utf-8"))
    running = {}
    waiting = [p for p in plan if p[0] not in done]
    while waiting or running:
        for item in list(waiting):
            if len(running) >= workers:
                break
            name, kind, deps, build = item
            if all(d in done for d in deps):
                args, kwargs = build(done)
                running[pool.submit(_run_job, (kind, path, cfg, args, kwargs))] = name
                waiting.remove(item)
        if not running:
            raise RuntimeError("unschedulable jobs: %s" % [w[0] for w in waiting])
        finished, _ = wait(running, return_when=FIRST_COMPLETED)
        for fut in finished:
            name = running.pop(fut)
            done[name] = fut.result()
            (jobs_dir / (name + ".json")).write_text(json.dumps(done[name]) + "\n", encoding="utf-8")
            log("%s done in %.0f s (%d/%d)" % (name, done[name]["seconds"], len(done), len(plan)))
    return done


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
    with open(path, "rb") as fh:
        sample = pickle.load(fh)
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


ENV_OPTION_KEYS = ("crew", "standoff", "trend_features")


def env_options(cfg):
    """DispatchLineEnv options of the config (ADR-074/075); empty for the frozen v1 setting."""
    env = cfg.get("environment") or {}
    unknown = set(env) - set(ENV_OPTION_KEYS)
    if unknown:
        raise SystemExit("unknown environment options: %s" % sorted(unknown))
    return dict(env)


def check_config(cfg):
    """The frozen plan must match the tested module constants and the learner defaults."""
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
    if "tuned_candidate" in cfg["learner"]:
        # ADR-073/075 configs: exactly one tested tuning candidate, unchanged
        tuned = cfg["learner"]["tuned_candidate"]
        if tuned not in bl.TUNE_CANDIDATES or cfg["learner"]["settings"] != bl.TUNE_CANDIDATES[tuned]:
            raise SystemExit("config must use one TUNE_CANDIDATES entry unchanged")
    else:
        from wildfire_rl.common_control_rl import PPO_SETTINGS  # needs torch (RL extra)
        if cfg["learner"]["settings"] != PPO_SETTINGS:
            raise SystemExit("learner settings differ from common_control_rl.PPO_SETTINGS")
    if len(cfg["learner"]["training_seeds"]) != 10:
        raise SystemExit("ADR-030 requires 10 training seeds")


def select_jobs(plan, names, jobs_dir):
    """A subset of the frozen job plan (e.g. the learnability check, ADR-072 addendum).

    Jobs keep their names and outputs, so a later full invocation skips them. Every dependency
    must be in the subset or already finished."""
    wanted = [n.strip() for n in names.split(",") if n.strip()]
    known = {p[0]: p for p in plan}
    unknown = [n for n in wanted if n not in known]
    if unknown:
        raise SystemExit("unknown job(s): %s" % unknown)
    for n in wanted:
        for dep in known[n][2]:
            if dep not in wanted and not (Path(jobs_dir) / (dep + ".json")).exists():
                raise SystemExit("job %s needs %s first" % (n, dep))
    return [known[n] for n in wanted]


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
        meta_path = out / "sample-meta.json"
        if not meta_path.exists():
            if sample_path.exists():
                with open(sample_path, "rb") as fh:
                    sample = pickle.load(fh)
            else:
                # No local names for the case lists: ``del sample`` below must free them.
                sample = {}
                for which in ("train", "eval"):
                    sample[which], sample[which + "_log"] = build_sample(
                        pool, cfg["seeds"][which], cfg["salts"][which], cfg["variants"][which], cfg)
                with open(sample_path, "wb") as fh:
                    pickle.dump(sample, fh)
            write_splits(sample_path, sample)
            meta_path.write_text(json.dumps(dict(
                n_train=len(sample["train"]), n_eval=len(sample["eval"]),
                train_fires=sample["train_log"]["fires"], eval_fires=sample["eval_log"]["fires"],
                train_log=sample["train_log"], eval_log=sample["eval_log"])) + "\n", encoding="utf-8")
            del sample  # the coordinator keeps only counts and logs
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        print("sample: %d train / %d eval cases (%d / %d fires)" % (
            meta["n_train"], meta["n_eval"], meta["train_fires"], meta["eval_fires"]), flush=True)
        path = str(sample_path)
        plan = job_plan(cfg, meta["n_eval"], str(out / "checkpoints"))
        if args.only:
            plan = select_jobs(plan, args.only, out / "jobs")
        done = run_jobs(pool, plan, path, cfg, out / "jobs", args.workers,
                        log=lambda m: print(m, flush=True))
    if args.only:
        print("--only: %d job(s) done; no analysis or report" % len(plan), flush=True)
        return
    rules = dict(train=[r for n, d in done.items() if n.startswith("rules-train-") for r in d["rows"]],
                 eval=[r for n, d in done.items() if n.startswith("rules-eval-") for r in d["rows"]],
                 oracle=[d for n, d in done.items() if n.startswith("oracle-")])
    agent_rows = [r for n, d in done.items() if n.startswith("eval-") for r in d["rows"]]
    seeds_info = {str(s): {label: dict(checkpoint=done["%s-%d" % (label, s)]["checkpoint"],
                                       seconds=done["%s-%d" % (label, s)]["seconds"])
                           for label in ["base", "control"] + ["ft%d" % b for b in cfg["target_budgets"]]}
                  for s in cfg["learner"]["training_seeds"]}
    job_seconds = round(sum(d["seconds"] for d in done.values()), 1)
    best_fixed = {str(b): bl.choose_best_fixed(rules["train"], b)[0] for b in cfg["eval_budgets"]}
    report = dict(
        schema_version="task-051-budget-learning/1.0", task="TASK-051", adr=cfg["adr"],
        config=cfg_path.as_posix(), config_sha256=digest,
        code_commit=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                   text=True).stdout.strip(),
        data="synthetic procedural fires only; no FEDS, VALIDATION or TEST 2024 data",
        sample=dict(train_log=meta["train_log"], eval_log=meta["eval_log"]),
        best_fixed_on_train=best_fixed,
        analysis=analyse(cfg, agent_rows, rules["eval"], best_fixed, rules["oracle"]),
        seeds=seeds_info,
        environment=dict(platform=platform.platform(), processor=platform.processor(),
                         python=platform.python_version(), workers=args.workers),
        cpu_seconds_all_jobs=job_seconds,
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
    parser.add_argument("--only", help="comma-separated job names from the frozen plan; no analysis")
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
