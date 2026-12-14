"""TASK-007 runner (ADR-081): T3 with priority zones, fine-tunes P (w=10) and K (w=1), evaluation.

  # 1: build T3 with zones and the zones of the frozen TRAIN sample (no policy runs)
  python scripts/run_task007_priority.py build --config configs/frozen/task-007-priority-v1.json \
      --out <R>/.local/task-007/run-1 --local-root <R> --workers 3
  # 2: fine-tune P and K from the v3 models (10 seeds each), on the TRAIN sample with zones
  python scripts/run_task007_priority.py run --phase train --config ... --out ... --local-root <R> --workers 3
  # 3: P, K, v3 (widened, untrained) and the rules downwind / toward_zone on T3 at B = 2, 4
  python scripts/run_task007_priority.py run --phase eval --config ... --out ... --local-root <R> --workers 3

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
from wildfire_rl import priority as pr  # noqa: E402

REPORTS = ROOT / "reports" / "synthetic"
MANIFEST = REPORTS / "task-007-t3-manifest.json"
REPORT = REPORTS / "task-007-priority-v1.json"
ENV_OPTIONS = dict(crew="dozer", standoff=7, trend_features=True)  # setting S2
CONDITIONS = ("P", "K")
LABELS = ("P", "K", "V")  # V = v3 widened with zero zone weights, untrained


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

def check_config(cfg):
    """The frozen plan must match the tested module constants (no torch needed)."""
    expected = dict(
        task="TASK-007", adr="ADR-081",
        test_set=dict(name=hy.T3.name, start=hy.T3.start, stop=hy.T3.stop, salt=hy.T3.salt,
                      fires=hy.TEST_FIRES, variants=list(hy.TEST_VARIANTS)),
        zone=dict(radius=pr.ZONE_RADIUS, min_zone_noop=pr.MIN_ZONE_NOOP, tries=pr.MAX_ZONE_TRIES,
                  band=list(pr.ZONE_BAND), test_salt=pr.TEST_ZONE_SALT,
                  train_salt=pr.TRAIN_ZONE_SALT),
        contract=pr.CONTRACT_VERSION, zone_features=pr.ZONE_FEATURES,
        shape=[256, 256], min_noop_growth_cells=bl.MIN_GROWTH_CELLS, max_attempts=bl.MAX_ATTEMPTS,
        rules=["downwind", pr.TOWARD_ZONE], eval_budgets=[2, 4], primary_budgets=[2, 4],
        environment=ENV_OPTIONS, training_seeds=list(range(10)))
    for key, value in expected.items():
        if cfg.get(key) != value:
            raise SystemExit("config %r differs from the tested module" % key)
    models = cfg["v3_models"]
    if sorted(models, key=int) != [str(s) for s in range(10)]:
        raise SystemExit("v3_models needs the 10 v3 base models, seeds 0-9")
    if any(len(rec["sha256"]) != 64 for rec in models.values()):
        raise SystemExit("every model needs its sha256")
    ft = cfg["finetune"]
    if (ft.get("weights") != dict(P=pr.PRIORITY_WEIGHT, K=1) or ft.get("budget") != 2
            or ft.get("settings") != bl.TUNE_CANDIDATES["K1e"]
            or ft.get("training_seeds") != list(range(10)) or int(ft.get("decisions", 0)) <= 0
            or int(ft.get("checkpoint_every", 0)) <= 0 or len(ft["train_sample"]["sha256"]) != 64):
        raise SystemExit("finetune differs from the plan")
    stats = cfg["statistics"]
    if (stats.get("n_primary") != len(cfg["primary_budgets"]) or stats.get("min_effect") != 0.03
            or stats.get("cost_flag") != 0.02):
        raise SystemExit("statistics differ from ADR-081")


# --------------------------------------------------------------- samples

_SAMPLE = {}


def _load(path):
    """One case list with zones in memory per worker (T3 or the TRAIN sample), slimmed."""
    key = str(path)
    if key not in _SAMPLE:
        _SAMPLE.clear()
        with open(path, "rb") as fh:
            data = pickle.load(fh)
        bl.slim_cases(data["cases"])
        _SAMPLE[key] = data
    return _SAMPLE[key]


def _env(path, cfg, budget, weight, zone_features=True):
    data = _load(path)
    return pr.make_priority_env(data["cases"], data["zones"], budget, weight,
                                cfg["min_noop_growth_cells"], zone_features=zone_features,
                                **dict(cfg.get("environment") or {}))


# --------------------------------------------------------------- jobs

def _fresh(path):
    path = Path(path)
    if path.exists():
        path.unlink()
    return path


def _rules_job(paths, cfg, name, budget):
    env = _env(paths["test"], cfg, budget, cfg["finetune"]["weights"]["P"])
    return dict(rows=pr.evaluate(env, pr.actor(name), (budget,), name))


def _eval_job(paths, cfg, label, seed, budget, rec):
    env = _env(paths["test"], cfg, budget, cfg["finetune"]["weights"]["P"])
    model = bl.load_model(rec["path"], rec["sha256"])
    if label == "V":
        model = pr.widen_model(model, env, settings=cfg["finetune"]["settings"], seed=seed)
    rows = pr.evaluate(env, bl.model_actor(model), (budget,), label)
    for row in rows:
        row["seed"] = seed
    return dict(rows=rows)


def _train_job(paths, cfg, ckpt, cond, seed, base):
    ft = cfg["finetune"]
    env = _env(paths["train"], cfg, ft["budget"], ft["weights"][cond])
    model = pr.widen_model(bl.load_model(base["path"], base["sha256"]), env,
                           settings=ft["settings"], seed=seed)
    model = bl.train_chunked(env, ft["decisions"], seed=seed, model=model,
                             partial=Path(ckpt) / ("seed%d-%s.partial.zip" % (seed, cond)),
                             chunk=int(ft["checkpoint_every"]),
                             log_dir=Path(ckpt).parent / "logs" / ("train%s-%d" % (cond, seed)))
    rec = bl.save_model(model, _fresh(Path(ckpt) / ("seed%d-%s.zip" % (seed, cond))))
    rec["contract"] = pr.CONTRACT_VERSION
    return dict(checkpoint=rec, cases=len(env.cases))


_JOBS = dict(rules=_rules_job, eval=_eval_job, train=_train_job)


def _run_job(job):
    kind, paths, cfg, args = job
    started = time.time()
    try:
        result = _JOBS[kind](paths, cfg, *args)
    finally:
        for data in _SAMPLE.values():
            bl.release_caches(data["cases"])
    result["seconds"] = time.time() - started
    return result


def job_plan(cfg, phase, ckpt, done=None):
    """(name, kind, deps, build); ``eval`` needs the finished ``train`` jobs in ``done``."""
    seeds = cfg["training_seeds"]
    plan = []
    if phase == "train":
        for s in cfg["finetune"]["training_seeds"]:
            rec = cfg["v3_models"][str(s)]
            for cond in CONDITIONS:
                plan.append(("train%s-%d" % (cond, s), "train", (),
                             lambda d, s=s, cond=cond, rec=rec: (ckpt, cond, s, rec)))
    elif phase == "eval":
        for s in seeds:
            for b in cfg["eval_budgets"]:
                for cond in CONDITIONS:
                    plan.append(("eval%s-%d-B%d" % (cond, s, b), "eval", ("train%s-%d" % (cond, s),),
                                 lambda d, s=s, b=b, cond=cond:
                                 (cond, s, b, d["train%s-%d" % (cond, s)]["checkpoint"])))
                rec = cfg["v3_models"][str(s)]
                plan.append(("evalV-%d-B%d" % (s, b), "eval", (),
                             lambda d, s=s, b=b, rec=rec: ("V", s, b, rec)))
        for b in cfg["eval_budgets"]:
            for name in cfg["rules"]:
                plan.append(("rules-%s-B%d" % (name, b), "rules", (), lambda d, name=name, b=b: (name, b)))
    else:
        raise ValueError("phase must be train or eval")
    return plan


def run_jobs(pool, plan, paths, cfg, jobs_dir, workers, log=print, done=None):
    """Dependency-aware scheduling; each finished job is written at once, so a run resumes."""
    from concurrent.futures import FIRST_COMPLETED, wait
    jobs_dir = Path(jobs_dir)
    jobs_dir.mkdir(parents=True, exist_ok=True)
    done = dict(done or {})
    names = [p[0] for p in plan]
    for f in jobs_dir.glob("*.json"):
        if f.stem not in done:
            done[f.stem] = json.loads(f.read_text(encoding="utf-8"))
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
            log("%s done in %.0f s (%d/%d)" % (name, done[name]["seconds"],
                                               sum(n in done for n in names), len(plan)))
    return {n: done[n] for n in names}


def collect(done):
    rules = [r for n, d in done.items() if n.startswith("rules-") for r in d["rows"]]
    agents = [r for n, d in done.items() if n.startswith("eval") for r in d["rows"]]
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


def analyse(cfg, rows):
    """Pre-registered analysis of ADR-081: K - P in priority loss at B=2, 4 (Holm over 2)."""
    agents, rules = rows["agents"], rows["rules"]
    seeds = cfg["training_seeds"]
    stats = cfg["statistics"]
    ref = "downwind"
    fires = sorted({bl.fire_of(r["case"]) for r in rules if r["policy"] == ref})
    for b in cfg["eval_budgets"]:
        want = sorted(r["case"] for r in rules if r["policy"] == ref and r["budget"] == b)
        for name in cfg["rules"]:
            got = sorted(r["case"] for r in rules if r["policy"] == name and r["budget"] == b)
            if got != want:
                raise ValueError("rule %s B%d is not paired" % (name, b))
        for label in LABELS:
            for s in seeds:
                got = sorted(r["case"] for r in agents
                             if r["policy"] == label and r["budget"] == b and r["seed"] == s)
                if got != want:
                    raise ValueError("%s B%d seed %d is not paired with the rules" % (label, b, s))

    def rule_vec(name, b, key):
        pf = bl.per_fire([r for r in rules if r["policy"] == name and r["budget"] == b], key)
        return np.array([pf[f] for f in fires])

    def matrix(label, b, key):
        m = np.zeros((len(seeds), len(fires)))
        for i, s in enumerate(seeds):
            pf = bl.per_fire([r for r in agents if r["policy"] == label and r["budget"] == b
                              and r["seed"] == s], key)
            m[i] = [pf[f] for f in fires]
        return m

    primary = {}
    for b in cfg["primary_budgets"]:
        m = matrix("K", b, "priority_loss") - matrix("P", b, "priority_loss")
        primary["K_minus_P_priority_loss_B%d" % b] = _stats(m, stats, dict(
            P_mean=float(matrix("P", b, "priority_loss").mean()),
            K_mean=float(matrix("K", b, "priority_loss").mean())))
    adjusted = bl.holm({k: v["p"] for k, v in primary.items()})
    conclusions = {}
    for name, r in primary.items():
        r["p_holm"] = adjusted[name]
        r["supports_h2"] = bl.helps(adjusted[name], r["mean"], r["ci95"][0], stats["min_effect"])
        conclusions["H2_supported_B%s" % name.rsplit("B", 1)[1]] = r["supports_h2"]
    cost = {}
    for b in cfg["primary_budgets"]:
        m = matrix("P", b, "saved") - matrix("K", b, "saved")
        c = _stats(m, stats)
        c["flagged"] = bool(c["mean"] < -stats["cost_flag"])
        cost["P_minus_K_saved_B%d" % b] = c
    secondary_tests = {}
    for label in ("P", "K", "V"):
        for b in cfg["eval_budgets"]:
            for name in cfg["rules"]:
                secondary_tests["%s_vs_%s_priority_loss_B%d" % (label, name, b)] = _stats(
                    rule_vec(name, b, "priority_loss") - matrix(label, b, "priority_loss"), stats)
                secondary_tests["%s_vs_%s_saved_B%d" % (label, name, b)] = _stats(
                    matrix(label, b, "saved") - rule_vec(name, b, "saved"), stats)
    for b in cfg["eval_budgets"]:
        secondary_tests["K_minus_V_priority_loss_B%d" % b] = _stats(
            matrix("V", b, "priority_loss") - matrix("K", b, "priority_loss"), stats)
    secondary_means = {}
    for b in cfg["eval_budgets"]:
        for key in ("priority_loss", "saved", "weighted_saved"):
            for name in cfg["rules"]:
                secondary_means["%s_B%d_%s" % (name, b, key)] = float(rule_vec(name, b, key).mean())
            for label in LABELS:
                secondary_means["%s_B%d_%s" % (label, b, key)] = float(matrix(label, b, key).mean())
    safety = {}
    for b in cfg["primary_budgets"]:
        cc = matrix("P", b, "close_calls") - matrix("K", b, "close_calls")
        lo, hi = bl.two_level_bootstrap(cc, n=stats["bootstrap_resamples"], seed=stats["seed"])
        lost = {lab: sum(r["units_lost"] for r in agents if r["policy"] == lab and r["budget"] == b)
                / len(seeds) for lab in LABELS}
        safety["P_vs_K_B%d" % b] = dict(close_call_diff_mean=float(cc.mean()),
                                        close_call_diff_ci95=[lo, hi], units_lost_per_seed=lost,
                                        within_margin=bool(hi <= cfg["safety"]["close_call_margin"]))
    behaviour = {}
    tz = {(r["case"], r["budget"]): r["actions"] for r in rules if r["policy"] == pr.TOWARD_ZONE}
    dw = {(r["case"], r["budget"]): r["actions"] for r in rules if r["policy"] == ref}
    for label in LABELS:
        for b in cfg["primary_budgets"]:
            rs = [r for r in agents if r["policy"] == label and r["budget"] == b]
            behaviour["%s_B%d" % (label, b)] = dict(
                first_action_as_toward_zone=float(np.mean([r["actions"][0] == tz[(r["case"], b)][0]
                                                           for r in rs])),
                first_action_as_downwind=float(np.mean([r["actions"][0] == dw[(r["case"], b)][0]
                                                        for r in rs])),
                mean_lines=float(np.mean([r["lines"] for r in rs])))
    return dict(primary_tests=primary, conclusions=conclusions, cost=cost, safety=safety,
                secondary_tests=secondary_tests, secondary_means=secondary_means,
                behaviour=behaviour, fires=len(fires))


# --------------------------------------------------------------- commands

def _resolve(local_root, path):
    p = Path(path)
    return p if p.is_absolute() else Path(local_root) / p


def _commit():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()


def _dump(obj, path):
    tmp = Path(path).with_suffix(".tmp")
    with open(tmp, "wb") as fh:
        pickle.dump(obj, fh)
    os.replace(tmp, path)


def build(args, cfg, digest):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t3, tz = out / "t3.pkl", out / "train-zones.pkl"
    if t3.exists() or tz.exists():
        raise SystemExit("%s exists; T3 and the train zones are built once" % out)
    ts, zc = cfg["test_set"], cfg["zone"]
    zone = dict(radius=zc["radius"], min_zone_noop=zc["min_zone_noop"], tries=zc["tries"])
    train_path = _resolve(args.local_root, cfg["finetune"]["train_sample"]["path"])
    if sha256_file(train_path) != cfg["finetune"]["train_sample"]["sha256"]:
        raise SystemExit("TRAIN sample differs from the frozen config")
    started = time.time()
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        cases, zones, log = pr.build_zone_test_set(
            ts["start"], ts["stop"], ts["salt"], ts["fires"], spec=hy.T3, variants=ts["variants"],
            shape=tuple(cfg["shape"]), min_growth=cfg["min_noop_growth_cells"],
            max_attempts=cfg["max_attempts"], zone_salt=zc["test_salt"], zone=zone, pool=pool,
            chunk=args.chunk)
        with open(train_path, "rb") as fh:
            train = pickle.load(fh)
        train = train["train"] if isinstance(train, dict) else train
        bl.slim_cases(train)
        tzones, tlog = pr.build_train_zones(train, zc["train_salt"], zone=zone, pool=pool)
    _dump(dict(cases=cases, zones=zones), t3)
    kept = [c for c in train if c.name in tzones]
    _dump(dict(cases=kept, zones=tzones), tz)
    manifest = dict(
        schema_version="task-007-test-set/1.0", task="TASK-007", adr="ADR-081", test_set="T3",
        config=Path(args.config).as_posix(), config_sha256=digest, code_commit=_commit(),
        built_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        build_seconds=round(time.time() - started, 1),
        fires=log["accepted_fires"], cases=len(cases),
        seeds_used=dict(first=ts["start"], last=log["last_seed"],
                        note="every seed in [first, last] was built; seeds after last were not used"),
        accepted_seeds=log["accepted_seeds"], excluded_seeds=log["excluded_seeds"],
        fires_without_variant=log["fires_without_variant"],
        excluded_variants=log["excluded_variants"], zones=log["zones"],
        case_fingerprints={c.name: hy.case_fingerprint(c) for c in cases},
        set_fingerprint=hy.set_fingerprint(cases), zone_digest=pr.zone_digest(zones),
        pickle_sha256=sha256_file(t3),
        train_zones=dict(cases=len(kept), excluded=tlog["excluded"],
                         zone_digest=pr.zone_digest(tzones), pickle_sha256=sha256_file(tz)),
        policies_run_on_t3="none (only the generator, the no-op growth floor and the zone rule)")
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    (out / "t3-manifest.json").write_text(text, encoding="utf-8")
    Path(args.manifest).write_text(text, encoding="utf-8")
    print("T3: %d fires, %d cases, last seed %d; train zones %d (excluded %d)" % (
        manifest["fires"], manifest["cases"], log["last_seed"], len(kept), len(tlog["excluded"])))


def run_phase(args, cfg, digest):
    out = Path(args.out)
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    t3, tz = out / "t3.pkl", out / "train-zones.pkl"
    if manifest["config_sha256"] != digest:
        raise SystemExit("T3 manifest belongs to another config")
    if manifest["fires"] != cfg["test_set"]["fires"]:
        raise SystemExit("T3 does not have %d fires" % cfg["test_set"]["fires"])
    if sha256_file(t3) != manifest["pickle_sha256"]:
        raise SystemExit("t3.pkl differs from the committed manifest")
    if sha256_file(tz) != manifest["train_zones"]["pickle_sha256"]:
        raise SystemExit("train-zones.pkl differs from the committed manifest")
    paths = dict(test=str(t3), train=str(tz))
    cfg = json.loads(json.dumps(cfg))
    for rec in cfg["v3_models"].values():
        rec["path"] = str(_resolve(args.local_root, rec["path"]))
    ckpt = str(out / "checkpoints")
    started = time.time()
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        if args.phase == "train":
            run_jobs(pool, job_plan(cfg, "train", ckpt), paths, cfg, out / "jobs", args.workers,
                     log=lambda m: print(m, flush=True))
            print("training finished; next: run --phase eval", flush=True)
            return
        trained = {n: json.loads((out / "jobs" / (n + ".json")).read_text(encoding="utf-8"))
                   for n, *_ in job_plan(cfg, "train", ckpt)
                   if (out / "jobs" / (n + ".json")).exists()}
        if len(trained) != 2 * len(cfg["finetune"]["training_seeds"]):
            raise SystemExit("training is not finished (%d of %d)" % (
                len(trained), 2 * len(cfg["finetune"]["training_seeds"])))
        plan = job_plan(cfg, "eval", ckpt, trained)
        done = run_jobs(pool, plan, paths, cfg, out / "jobs", args.workers,
                        log=lambda m: print(m, flush=True), done=trained)
    rows = collect({n: d for n, d in done.items()})
    report = dict(
        schema_version="task-007-priority/1.0", task="TASK-007", adr=cfg["adr"],
        config=Path(args.config).as_posix(), config_sha256=digest, code_commit=_commit(),
        data="synthetic procedural fires only (T3 with zones; TRAIN sample with zones for the fine-tunes); "
             "no FEDS, VALIDATION or TEST 2024 data",
        test_set=dict(name="T3", fires=manifest["fires"], cases=manifest["cases"],
                      set_fingerprint=manifest["set_fingerprint"], zone_digest=manifest["zone_digest"]),
        analysis=analyse(cfg, rows),
        checkpoints={n: d["checkpoint"] for n, d in trained.items()},
        environment=dict(platform=platform.platform(), python=platform.python_version(),
                         workers=args.workers),
        cpu_seconds_all_jobs=round(sum(d["seconds"] for d in done.values()) +
                                   sum(d["seconds"] for d in trained.values()), 1),
        wall_seconds_this_invocation=round(time.time() - started, 1))
    path = Path(args.report or REPORT)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / "rows.json").write_text(json.dumps(rows) + "\n", encoding="utf-8")
    print("report:", path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("build", "run"))
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--phase", choices=("train", "eval"))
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
    if args.command == "build":
        build(args, cfg, digest)
    else:
        if not args.phase:
            parser.error("run needs --phase train or eval")
        run_phase(args, cfg, digest)


if __name__ == "__main__":
    main()
