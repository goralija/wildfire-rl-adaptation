"""TASK-057 runner (ADR-079): T2 test set, hybrid A (phase 2a) and fine-tune B (phase 2b).

  # phase 1: build T2 (no policy runs; only the generator and the no-op growth floor)
  python scripts/run_task057_hybrid.py build-t2 --config configs/frozen/task-057-hybrid-v1.json \
      --out <R>/.local/task-057/run-1 --workers 3
  # phase 2a: hybrid A and the 9 rules on T2 at B = 1, 2, 4
  python scripts/run_task057_hybrid.py run --phase A --config ... --out <R>/.local/task-057/run-1 \
      --local-root <R> --workers 3
  # phase 2b: fine-tune B on the TRAIN fires, then B on T2 (needs phase A finished)
  python scripts/run_task057_hybrid.py run --phase B --config ... --out ... --local-root <R> --workers 3

<R> is the main clone (the worktree has no .local). Synthetic fires only; no FEDS, VALIDATION or
TEST 2024 data. Every job writes its result at once, so a stopped run resumes with the same command.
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
from wildfire_rl import hybrid as hy  # noqa: E402

REPORTS = ROOT / "reports" / "synthetic"
MANIFEST = REPORTS / "task-057-t2-manifest.json"
REPORT = dict(A=REPORTS / "task-057-hybrid-A-v1.json", B=REPORTS / "task-057-hybrid-B-v1.json")
LABELS = dict(A=("A",), B=("A", "B"))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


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


# --------------------------------------------------------------- config

ENV_OPTIONS = dict(crew="dozer", standoff=7, trend_features=True)  # ADR-075/076 setting S2


def env_options(cfg):
    return dict(cfg.get("environment") or {})


def check_config(cfg):
    """The frozen plan must match the tested module constants (no torch needed)."""
    expected = dict(
        task="TASK-057", adr="ADR-079",
        test_set=dict(name=hy.T2.name, start=hy.T2.start, stop=hy.T2.stop, salt=hy.T2.salt,
                      fires=hy.TEST_FIRES, variants=list(hy.TEST_VARIANTS)),
        shape=[256, 256], min_noop_growth_cells=bl.MIN_GROWTH_CELLS, max_attempts=bl.MAX_ATTEMPTS,
        rules=list(bl.RULES), first_rule=hy.FIRST_RULE, eval_budgets=[1, 2, 4],
        primary_budgets=[2, 4], environment=ENV_OPTIONS, training_seeds=list(range(10)))
    for key, value in expected.items():
        if cfg.get(key) != value:
            raise SystemExit("config %r differs from the tested module" % key)
    models = cfg["hybrid_A"]["models"]
    if sorted(models, key=int) != [str(s) for s in range(10)]:
        raise SystemExit("hybrid_A needs the 10 v3 base models, seeds 0-9")
    for rec in models.values():
        if len(rec["sha256"]) != 64:
            raise SystemExit("every model needs its sha256")
    ft = cfg["finetune_B"]
    if (ft.get("settings_candidate") != "K1e" or ft.get("budget") != 2
            or ft.get("training_seeds") != list(range(10)) or int(ft.get("decisions", 0)) <= 0
            or int(ft.get("checkpoint_every", 0)) <= 0 or len(ft["train_sample"]["sha256"]) != 64):
        raise SystemExit("finetune_B differs from the plan")
    stats = cfg["statistics"]
    if stats.get("n_primary") != len(LABELS["B"]) * len(cfg["primary_budgets"]):
        raise SystemExit("n_primary must count every primary test")


# --------------------------------------------------------------- samples

_SAMPLE = {}


def _load(path):
    """One case list in memory per worker (T2 or the TRAIN sample), slimmed."""
    key = str(path)
    if key not in _SAMPLE:
        _SAMPLE.clear()
        with open(path, "rb") as fh:
            cases = pickle.load(fh)
        if isinstance(cases, dict):
            cases = cases["train"]
        bl.slim_cases(cases)
        _SAMPLE[key] = cases
    return _SAMPLE[key]


# --------------------------------------------------------------- jobs

def _fresh(path):
    path = Path(path)
    if path.exists():
        path.unlink()
    return path


def _rules_job(paths, cfg, name, budget):
    env = bl.make_env(_load(paths["test"]), budget, cfg["min_noop_growth_cells"], **env_options(cfg))
    return dict(rows=hy.evaluate_logged(env, bl.rule_actor(name), (budget,), name))


def _eval_job(paths, cfg, label, seed, budget, rec):
    env = bl.make_env(_load(paths["test"]), budget, cfg["min_noop_growth_cells"], **env_options(cfg))
    model = bl.load_model(rec["path"], rec["sha256"])
    rows = hy.evaluate_logged(env, hy.hybrid_actor(model, cfg["first_rule"]), (budget,), label)
    for row in rows:
        row["seed"] = seed
    return dict(rows=rows)


def _train_job(paths, cfg, ckpt, seed, base):
    ft = cfg["finetune_B"]
    env = hy.FirstDecisionByRule(
        bl.make_env(_load(paths["train"]), ft["budget"], cfg["min_noop_growth_cells"],
                    **env_options(cfg)), cfg["first_rule"])
    model = bl.load_model(base["path"], base["sha256"])
    model = bl.train_chunked(env, ft["decisions"], seed=seed, model=model,
                             partial=Path(ckpt) / ("seed%d-B.partial.zip" % seed),
                             chunk=int(ft["checkpoint_every"]),
                             log_dir=Path(ckpt).parent / "logs" / ("trainB-%d" % seed))
    return dict(checkpoint=bl.save_model(model, _fresh(Path(ckpt) / ("seed%d-B.zip" % seed))))


_JOBS = dict(rules=_rules_job, eval=_eval_job, train=_train_job)


def _run_job(job):
    kind, paths, cfg, args = job
    started = time.time()
    try:
        result = _JOBS[kind](paths, cfg, *args)
    finally:
        for cases in _SAMPLE.values():
            bl.release_caches(cases)
    result["seconds"] = time.time() - started
    return result


def job_plan(cfg, phase, ckpt):
    """(name, kind, deps, build) for one phase; the long training chain first in B."""
    plan = []
    seeds = cfg["training_seeds"]
    if phase == "A":
        for s in seeds:
            for b in cfg["eval_budgets"]:
                rec = cfg["hybrid_A"]["models"][str(s)]
                plan.append(("evalA-%d-B%d" % (s, b), "eval", (),
                             lambda done, s=s, b=b, rec=rec: ("A", s, b, rec)))
        for b in cfg["eval_budgets"]:
            for name in cfg["rules"]:
                plan.append(("rules-%s-B%d" % (name, b), "rules", (),
                             lambda done, name=name, b=b: (name, b)))
    elif phase == "B":
        for s in cfg["finetune_B"]["training_seeds"]:
            rec = cfg["hybrid_A"]["models"][str(s)]
            plan.append(("trainB-%d" % s, "train", (), lambda done, s=s, rec=rec: (ckpt, s, rec)))
        for s in cfg["finetune_B"]["training_seeds"]:
            for b in cfg["eval_budgets"]:
                plan.append(("evalB-%d-B%d" % (s, b), "eval", ("trainB-%d" % s,),
                             lambda done, s=s, b=b: ("B", s, b, done["trainB-%d" % s]["checkpoint"])))
    else:
        raise ValueError("phase must be A or B")
    return plan


def run_jobs(pool, plan, paths, cfg, jobs_dir, workers, log=print):
    """Dependency-aware scheduling; each finished job is written at once, so a run resumes."""
    from concurrent.futures import FIRST_COMPLETED, wait
    jobs_dir = Path(jobs_dir)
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
                running[pool.submit(_run_job, (kind, paths, cfg, build(done)))] = name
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


def collect(done, cfg, phase):
    rules = [r for n, d in done.items() if n.startswith("rules-") for r in d["rows"]]
    agents = [r for n, d in done.items()
              if any(n.startswith("eval%s-" % lab) for lab in LABELS[phase]) for r in d["rows"]]
    return dict(agents=agents, rules=rules)


# --------------------------------------------------------------- analysis

def _stats(m, stats, extra=None):
    fire_means = m.mean(axis=0)
    p = bl.sign_flip_test(fire_means, n=stats["sign_flip_resamples"], seed=stats["seed"])
    lo, hi = bl.two_level_bootstrap(m, n=stats["bootstrap_resamples"], seed=stats["seed"])
    seed_means = m.mean(axis=1)
    d = bl.describe(fire_means)
    out = dict(p=p, ci95=[lo, hi], fires=int(m.shape[1]), seed_min=float(seed_means.min()),
               seed_max=float(seed_means.max()), sign_test_p=hy.sign_test(fire_means),
               win_share=d["positive"] / float(m.shape[1]), **d)
    out.update(extra or {})
    return out


def analyse(cfg, phase, rows):
    """Pre-registered analysis of ADR-079 for phase A (interim) or B (final, Holm over 4)."""
    agents, rules = rows["agents"], rows["rules"]
    seeds = cfg["training_seeds"]
    labels = LABELS[phase]
    stats = cfg["statistics"]
    first = cfg["first_rule"]
    fires = sorted({bl.fire_of(r["case"]) for r in rules if r["policy"] == first})
    for label in labels:
        for b in cfg["eval_budgets"]:
            ref = sorted(r["case"] for r in rules if r["policy"] == first and r["budget"] == b)
            for s in seeds:
                got = sorted(r["case"] for r in agents
                             if r["policy"] == label and r["budget"] == b and r["seed"] == s)
                if got != ref:
                    raise ValueError("%s B%d seed %d is not paired with the rules" % (label, b, s))

    def rule_vec(name, b, key="saved"):
        pf = bl.per_fire([r for r in rules if r["policy"] == name and r["budget"] == b], key)
        return np.array([pf[f] for f in fires])

    def matrix(label, b, key="saved"):
        m = np.zeros((len(seeds), len(fires)))
        for i, s in enumerate(seeds):
            pf = bl.per_fire([r for r in agents if r["policy"] == label and r["budget"] == b
                              and r["seed"] == s], key)
            m[i] = [pf[f] for f in fires]
        return m

    def means(label, b):
        return dict(agent_mean=float(matrix(label, b).mean()), downwind_mean=float(rule_vec(first, b).mean()))

    primary = {}
    for label in labels:
        for b in cfg["primary_budgets"]:
            primary["%s_minus_downwind_B%d" % (label, b)] = _stats(
                matrix(label, b) - rule_vec(first, b), stats, means(label, b))
    safety = {}
    for label in labels:
        for b in cfg["primary_budgets"]:
            cc = matrix(label, b, "close_calls") - rule_vec(first, b, "close_calls")
            lost_agent = sum(r["units_lost"] for r in agents if r["policy"] == label and r["budget"] == b)
            lost_rule = sum(r["units_lost"] for r in rules if r["policy"] == first and r["budget"] == b)
            lo, hi = bl.two_level_bootstrap(cc, n=stats["bootstrap_resamples"], seed=stats["seed"])
            per_seed = lost_agent / len(seeds)
            safety["%s_B%d" % (label, b)] = dict(
                close_call_diff_mean=float(cc.mean()), close_call_diff_ci95=[lo, hi],
                units_lost_agent_per_seed=per_seed, units_lost_downwind=lost_rule,
                non_inferior=bool(hi <= cfg["safety"]["close_call_margin"] and per_seed <= lost_rule))
    conclusions = {}
    if phase == "A":
        # Holm over the 4 primary tests needs B; until then n_primary * p bounds the Holm p.
        for name, r in primary.items():
            r["p_bonferroni_bound"] = min(1.0, stats["n_primary"] * r["p"])
            r["helps_interim"] = bl.helps(r["p_bonferroni_bound"], r["mean"], r["ci95"][0],
                                          stats["min_effect"])
            b = int(name.rsplit("B", 1)[1])
            conclusions["A_beats_downwind_B%d_interim" % b] = bool(
                r["helps_interim"] and safety["A_B%d" % b]["non_inferior"])
    else:
        adjusted = bl.holm({k: v["p"] for k, v in primary.items()})
        for name, r in primary.items():
            r["p_holm"] = adjusted[name]
            r["helps"] = bl.helps(adjusted[name], r["mean"], r["ci95"][0], stats["min_effect"])
            label, b = name.split("_", 1)[0], int(name.rsplit("B", 1)[1])
            conclusions["%s_beats_downwind_B%d" % (label, b)] = bool(
                r["helps"] and safety["%s_B%d" % (label, b)]["non_inferior"])
    secondary_tests = {}
    for label in labels:
        for b in cfg["eval_budgets"]:
            if b not in cfg["primary_budgets"]:
                secondary_tests["%s_minus_downwind_B%d" % (label, b)] = _stats(
                    matrix(label, b) - rule_vec(first, b), stats, means(label, b))
    if phase == "B":
        for b in cfg["eval_budgets"]:
            secondary_tests["B_minus_A_B%d" % b] = _stats(matrix("B", b) - matrix("A", b), stats)
    secondary_means = {}
    for b in cfg["eval_budgets"]:
        for name in cfg["rules"]:
            secondary_means["%s_B%d" % (name, b)] = float(rule_vec(name, b).mean())
        for label in labels:
            secondary_means["%s_B%d" % (label, b)] = float(matrix(label, b).mean())
    lo_b, hi_b = min(cfg["eval_budgets"]), max(cfg["eval_budgets"])
    for name in list(cfg["rules"]) + list(labels):
        secondary_means["%s_B%d_minus_B%d" % (name, hi_b, lo_b)] = (
            secondary_means["%s_B%d" % (name, hi_b)] - secondary_means["%s_B%d" % (name, lo_b)])
    behaviour = {}
    ref_actions = {(r["case"], r["budget"]): r["actions"] for r in rules if r["policy"] == first}
    for label in labels:
        for b in cfg["primary_budgets"]:
            rs = [r for r in agents if r["policy"] == label and r["budget"] == b]
            same2 = [r["actions"][1] == ref_actions[(r["case"], b)][1] for r in rs]
            behaviour["%s_B%d" % (label, b)] = dict(
                second_action_as_downwind_share=float(np.mean(same2)),
                mean_lines=float(np.mean([r["lines"] for r in rs])))
    return dict(primary_tests=primary, conclusions=conclusions, safety=safety,
                secondary_tests=secondary_tests, secondary_means=secondary_means,
                budget_one_check={label: hy.budget_one_check(agents, rules, label) for label in labels},
                behaviour=behaviour)


# --------------------------------------------------------------- commands

def _resolve(local_root, path):
    p = Path(path)
    return p if p.is_absolute() else Path(local_root) / p


def build_t2(args, cfg, digest):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pkl = out / "t2.pkl"
    if pkl.exists():
        raise SystemExit("%s exists; T2 is built once" % pkl)
    ts = cfg["test_set"]
    started = time.time()
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        cases, log = hy.build_test_set(ts["start"], ts["stop"], ts["salt"], ts["fires"], spec=hy.T2,
                                       variants=ts["variants"], shape=tuple(cfg["shape"]),
                                       min_growth=cfg["min_noop_growth_cells"],
                                       max_attempts=cfg["max_attempts"], pool=pool,
                                       chunk=args.chunk)
    prints = {c.name: hy.case_fingerprint(c) for c in cases}
    tmp = out / "t2.tmp.pkl"
    with open(tmp, "wb") as fh:
        pickle.dump(cases, fh)
    os.replace(tmp, pkl)
    manifest = dict(
        schema_version="task-057-test-set/1.0", task="TASK-057", adr="ADR-079", test_set="T2",
        config=Path(args.config).as_posix(), config_sha256=digest,
        code_commit=_commit(), built_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        build_seconds=round(time.time() - started, 1),
        fires=log["accepted_fires"], cases=len(cases),
        seeds_used=dict(first=ts["start"], last=log["last_seed"],
                        note="every seed in [first, last] was built; seeds after last were not used"),
        accepted_seeds=log["accepted_seeds"], excluded_seeds=log["excluded_seeds"],
        fires_without_variant=log["fires_without_variant"],
        excluded_variants=log["excluded_variants"],
        case_fingerprints=prints, set_fingerprint=hy.set_fingerprint(cases),
        pickle_sha256=sha256_file(pkl),
        policies_run_on_t2="none (only the generator and the no-op growth floor)")
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    (out / "t2-manifest.json").write_text(text, encoding="utf-8")
    Path(args.manifest).write_text(text, encoding="utf-8")
    print("T2: %d fires, %d cases, last seed %d, set %s" % (
        manifest["fires"], manifest["cases"], log["last_seed"], manifest["set_fingerprint"][:12]))


def _commit():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()


def run_phase(args, cfg, digest):
    out = Path(args.out)
    phase = args.phase
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    t2 = out / "t2.pkl"
    if manifest["config_sha256"] != digest:
        raise SystemExit("T2 manifest belongs to another config")
    if manifest["fires"] != cfg["test_set"]["fires"]:
        raise SystemExit("T2 does not have %d fires" % cfg["test_set"]["fires"])
    if sha256_file(t2) != manifest["pickle_sha256"]:
        raise SystemExit("t2.pkl differs from the committed manifest")
    paths = dict(test=str(t2))
    if phase == "B":
        train = _resolve(args.local_root, cfg["finetune_B"]["train_sample"]["path"])
        if sha256_file(train) != cfg["finetune_B"]["train_sample"]["sha256"]:
            raise SystemExit("TRAIN sample differs from the frozen config")
        paths["train"] = str(train)
        missing = [n for n, *_ in job_plan(cfg, "A", "") if not (out / "jobs" / (n + ".json")).exists()]
        if missing:
            raise SystemExit("phase A is not finished (%d jobs missing)" % len(missing))
    cfg = json.loads(json.dumps(cfg))
    for rec in cfg["hybrid_A"]["models"].values():
        rec["path"] = str(_resolve(args.local_root, rec["path"]))
    started = time.time()
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        plan = job_plan(cfg, phase, str(out / "checkpoints"))
        done = run_jobs(pool, plan, paths, cfg, out / "jobs", args.workers,
                        log=lambda m: print(m, flush=True))
    if phase == "B":
        done.update({n: json.loads((out / "jobs" / (n + ".json")).read_text(encoding="utf-8"))
                     for n, *_ in job_plan(cfg, "A", "")})
    rows = collect(done, cfg, phase)
    report = dict(
        schema_version="task-057-hybrid/1.0", task="TASK-057", adr=cfg["adr"], phase=phase,
        config=Path(args.config).as_posix(), config_sha256=digest, code_commit=_commit(),
        data="synthetic procedural fires only (T2); no FEDS, VALIDATION or TEST 2024 data",
        test_set=dict(name="T2", fires=manifest["fires"], cases=manifest["cases"],
                      set_fingerprint=manifest["set_fingerprint"]),
        analysis=analyse(cfg, phase, rows),
        checkpoints_B={str(s): done["trainB-%d" % s]["checkpoint"] for s in cfg["training_seeds"]}
        if phase == "B" else None,
        environment=dict(platform=platform.platform(), python=platform.python_version(),
                         workers=args.workers),
        cpu_seconds_all_jobs=round(sum(d["seconds"] for d in done.values()), 1),
        wall_seconds_this_invocation=round(time.time() - started, 1))
    path = Path(args.report or REPORT[phase])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / ("rows-%s.json" % phase)).write_text(json.dumps(rows) + "\n", encoding="utf-8")
    ok = all(v["ok"] for v in report["analysis"]["budget_one_check"].values())
    print("report:", path)
    if not ok:
        print("WARNING: the B=1 identity check FAILED; stop and investigate (ADR-079)", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("build-t2", "run"))
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--phase", choices=("A", "B"))
    parser.add_argument("--local-root", default=str(ROOT))
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--report")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--chunk", type=int, default=24)
    args = parser.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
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
    if args.command == "build-t2":
        build_t2(args, cfg, digest)
    else:
        if not args.phase:
            parser.error("run needs --phase A or B")
        run_phase(args, cfg, digest)


if __name__ == "__main__":
    main()
