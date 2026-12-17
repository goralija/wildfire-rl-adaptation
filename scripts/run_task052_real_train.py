"""TASK-052 runner: hybrid A and the rules on real FEDS fires, TRAIN (ADR-083), VALIDATION (ADR-084), TEST 2024 (ADR-085).

  # 1) prepare in .venv (rasterio, pyproj): load, verify, build variants, floor, urban subset
  .venv/Scripts/python.exe scripts/run_task052_real_train.py prepare \
      --config configs/frozen/task-052-real-train-v1.json --out <R>/.local/task-052/run-1 --local-root <R>
  # 2) evaluate in .local/rl-venv (torch): no training, at most 3 workers
  .local/rl-venv/Scripts/python.exe scripts/run_task052_real_train.py run \
      --config configs/frozen/task-052-real-train-v1.json --out <R>/.local/task-052/run-1 --local-root <R> --workers 3

<R> is the main clone (the worktree has no .local). The split comes from the frozen config:
task-052-real-train-v1.json (TRAIN, phase 4), task-052-real-validation-v1.json (VALIDATION, phase 5,
scored once) or task-052-real-test-v1.json (TEST 2024, phase 6, scored once and last; opened only
when that file is the frozen ADR-085 plan, see wildfire_rl.test_gate). Every job writes its result
at once, so a stopped run resumes.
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
from wildfire_rl import real_cases as rc  # noqa: E402
from wildfire_rl import test_gate as tg  # noqa: E402

REPORTS = ROOT / "reports" / "synthetic"
ENV_OPTIONS = dict(crew="dozer", standoff=7, trend_features=True)  # S2, as ADR-079


def paths_for(cfg):
    """Committed manifest, report and the local pickle name of the config's split."""
    tag = {rc.PHASE4_SPLIT: "train", rc.VALIDATION_SPLIT: "validation",
           rc.TEST_SPLIT: "test"}[cfg["data"]["split"]]
    return dict(manifest=REPORTS / ("task-052-real-%s-manifest.json" % tag),
                report=REPORTS / ("task-052-real-%s-v1.json" % tag),
                pickle="real-%s.pkl" % tag)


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


def _commit():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()


# --------------------------------------------------------------- config

def check_config(cfg):
    """The frozen plan must match the tested module constants (no torch needed)."""
    adr = cfg.get("adr") if cfg.get("adr") in ("ADR-084", "ADR-085") else "ADR-083"
    test = adr == "ADR-085"
    validation = adr in ("ADR-084", "ADR-085")  # the ADR-084 decision applies to both
    salt = rc.TEST_SALT if test else rc.VALIDATION_SALT if validation else rc.SALT
    expected = dict(
        task=rc.TASK, adr=adr, map_size=rc.MAP_SIZE,
        wind_adjustment=rc.WIND_ADJUSTMENT,
        salt=salt, variants=list(rc.VARIANTS),
        min_noop_growth_cells=rc.MIN_GROWTH_CELLS, min_fires=1 if validation else rc.MIN_FIRES,
        environment=ENV_OPTIONS, first_rule=hy.FIRST_RULE, rules=list(bl.RULES),
        training_seeds=list(range(10)))
    for key, value in expected.items():
        if cfg.get(key) != value:
            raise SystemExit("config %r differs from the tested module" % key)
    data = cfg["data"]
    if test:
        if (data.get("split") != rc.TEST_SPLIT or data.get("fires") is not None
                or data.get("year") != tg.TEST_YEAR):
            raise SystemExit("ADR-085 uses every 2024 TEST cohort fire (count set by the cohort)")
        if (data.get("fuel_release") != tg.TEST_FUEL_RELEASE
                or data.get("fuel_service") != tg.TEST_FUEL_SERVICE):
            raise SystemExit("ADR-085 fuel is LANDFIRE LF2023 (LF2024 would leak the 2024 fires)")
        md5 = data.get("feds_md5") or {}
        if (md5.get("perimeter_2024") != tg.TEST_FEDS_FILE_MD5["perimeter"][tg.TEST_YEAR]
                or md5.get("fireline_2024") != tg.TEST_FEDS_FILE_MD5["fireline"][tg.TEST_YEAR]):
            raise SystemExit("FEDS 2024 MD5 pins differ from wildfire_rl.test_gate")
        if (data.get("cohort_rules") or {}).get("cap", "missing") is not None:
            raise SystemExit("the ADR-085 cohort has no cap")
    else:
        split, fires = (rc.VALIDATION_SPLIT, 20) if validation else (rc.PHASE4_SPLIT, 98)
        if data.get("split") != split or data.get("fires") != fires:
            raise SystemExit("%s uses the %d %s fires only" % (cfg["adr"], fires, split.upper()))
        for key in ("manifest_sha256", "input_reference_sha256" if validation else "weather_sha256"):
            if len(data.get(key) or "") != 64:
                raise SystemExit("data needs %s" % key)
    if validation:
        dec = cfg.get("decision") or {}
        if (dec.get("budget") != 2 or dec.get("margin") != rc.NONINFERIORITY_MARGIN
                or dec.get("min_fires_for_test") != rc.MIN_FIRES_FOR_TEST):
            raise SystemExit("decision differs from ADR-084")
        if "gate_D6" in cfg:
            raise SystemExit("the phase-4 gate is not part of %s" % adr)
    urban = cfg["urban_zone"]
    if (urban.get("fuel_code") != rc.URBAN_FUEL or urban.get("min_zone_noop") != rc.URBAN_MIN_ZONE_NOOP
            or urban.get("weight") != pr.PRIORITY_WEIGHT):
        raise SystemExit("urban_zone differs from the plan")
    budgets = {k: v["budgets"] for k, v in cfg["policies"].items()}
    if budgets != dict(A=[1, 2, 4], downwind=[1, 2, 4], v3=[2], sectors=[2], urban=[2]):
        raise SystemExit("policy budgets differ from the plan")
    if not validation:
        gate = cfg["gate_D6"]
        if gate.get("min_mean_difference") != 0.0 or gate.get("budget") != 2:
            raise SystemExit("gate_D6 differs from the plan")
    if cfg["safety"].get("close_call_margin") != 0.25:
        raise SystemExit("safety margin differs from ADR-079")
    for group in ("v3_models", "P_models"):
        models = cfg[group]
        if sorted(models, key=int) != [str(s) for s in range(10)]:
            raise SystemExit("%s needs seeds 0-9" % group)
        if any(len(rec["sha256"]) != 64 for rec in models.values()):
            raise SystemExit("every model needs its sha256")


# --------------------------------------------------------------- prepare (.venv)

def compare_receipts(input_root, reference, scenario_ids):
    """LANDFIRE fuel and terrain sha256 of local receipts against a committed coverage report.

    The mask npz hash is not reproducible across builds, so masks are recorded by cell counts.
    """
    ref = {c["scenario_id"]: c for c in reference["cases"]}
    out = dict(fuel_match=0, terrain_match=0, mismatches=[], masks={})
    for sid in scenario_ids:
        rec = json.loads((Path(input_root) / sid / "input-receipt.json").read_text(encoding="utf-8"))
        bad = []
        for field in ("fuel", "terrain"):
            if rec[field]["sha256"] == ref[sid][field + "_sha256"]:
                out[field + "_match"] += 1
            else:
                bad.append(field)
        if bad:
            out["mismatches"].append(dict(scenario_id=sid, fields=bad))
        state = rec["initial_feds_state"]
        out["masks"][sid] = dict(burn_scar_cells=int(state["burn_scar_cells"]),
                                 active_front_cells=int(state["active_front_cells"]))
    return out


def test_scope(preflight, scenario_ids):
    """ADR-085: cohort cases that fit the fixed map are evaluated; the others are listed."""
    if preflight.get("test_cases_loaded") is not True:
        raise SystemExit("the map preflight is not the TEST preflight")
    rows = {r["scenario_id"]: r for r in preflight["cases"]}
    missing = [sid for sid in scenario_ids if sid not in rows]
    if missing:
        raise SystemExit("no map preflight for TEST cases %s" % missing)
    fitting = [sid for sid in scenario_ids if rows[sid]["fits_grid"]]
    return fitting, [sid for sid in scenario_ids if not rows[sid]["fits_grid"]]


def check_cohort_report(report, manifest_sha, plan_sha):
    """The committed TEST cohort build report must name this manifest, this plan and a passed gate."""
    if report.get("schema_version") != "test2024-cohort-build/1.0":
        raise SystemExit("not a TEST cohort build report")
    if report.get("manifest_sha256") != manifest_sha:
        raise SystemExit("the TEST manifest differs from the cohort build report")
    if report.get("test_plan_sha256") != plan_sha:
        raise SystemExit("the TEST cohort was built under another plan")
    if (report.get("replication") or {}).get("passes") is not True:
        raise SystemExit("the 2023 replication gate did not pass")


def _test_inputs(args, cfg, manifest_path, input_root):
    """ADR-085 checks before loading: plan, cohort report, map preflight, LANDFIRE coverage."""
    plan = Path(args.config)
    plan_sha = tg.require_test_plan(plan)
    manifest_sha = sha256_file(manifest_path)
    check_cohort_report(json.loads(tg.COHORT_REPORT.read_text(encoding="utf-8")), manifest_sha, plan_sha)
    from wildfire_rl.feds_simfire_setup import load_split_cases
    ids = list(load_split_cases(rc.TEST_SPLIT, manifest_path, test_plan=plan))
    preflight = json.loads(tg.PREFLIGHT_REPORT.read_text(encoding="utf-8"))
    if preflight.get("episode_manifest_sha256") != manifest_sha:
        raise SystemExit("the map preflight was made from another TEST manifest")
    fitting, not_fitting = test_scope(preflight, ids)
    coverage = json.loads(tg.INPUT_COVERAGE_REPORT.read_text(encoding="utf-8"))
    if coverage.get("split") != rc.TEST_SPLIT or coverage.get("fuel_release") != tg.TEST_FUEL_RELEASE:
        raise SystemExit("the LANDFIRE coverage report is not the LF2023 TEST report")
    status = {r["scenario_id"]: r["status"] for r in coverage["cases"]}
    loadable = [sid for sid in fitting if status.get(sid) == "verified"]
    ref = dict(cases=[r for r in coverage["cases"] if r["status"] == "verified"])
    receipts = compare_receipts(input_root, ref, loadable)
    return dict(plan=plan, manifest_sha=manifest_sha, ids=ids, fitting=fitting,
                not_fitting=not_fitting, loadable=loadable,
                not_loaded=[sid for sid in fitting if sid not in loadable], receipts=receipts)


def prepare(args, cfg, digest):
    out = Path(args.out)
    paths = paths_for(cfg)
    pkl = out / paths["pickle"]
    split = cfg["data"]["split"]
    if pkl.exists():
        raise SystemExit("%s exists; the real %s set is prepared once" % (pkl, split.upper()))
    root = Path(args.local_root)
    data = cfg["data"]
    manifest_path = ROOT / data["manifest"]
    weather_path = root / data["weather"]
    input_root = root / data["input_root"]
    test = split == rc.TEST_SPLIT
    scope = _test_inputs(args, cfg, manifest_path, input_root) if test else None
    if not test and sha256_file(manifest_path) != data["manifest_sha256"]:
        raise SystemExit("episode manifest differs from the frozen config")
    weather_sha = sha256_file(weather_path)
    if data.get("weather_sha256") and weather_sha != data["weather_sha256"]:
        raise SystemExit("gridMET file differs from the frozen config")
    from wildfire_rl.feds_simfire_setup import load_split_cases
    ids = scope["fitting"] if test else list(load_split_cases(split, manifest_path))
    total = len(ids)
    receipts = scope["receipts"] if test else None
    if data.get("input_reference") and not test:
        ref_path = ROOT / data["input_reference"]
        if sha256_file(ref_path) != data["input_reference_sha256"]:
            raise SystemExit("input reference differs from the frozen config")
        receipts = compare_receipts(input_root, json.loads(ref_path.read_text(encoding="utf-8")), ids)
    started = time.time()
    if test:
        loaded = rc.load_real_line_cases(split, manifest_path=manifest_path, weather_path=weather_path,
                                         input_root=input_root, scenario_ids=scope["loadable"],
                                         test_plan=scope["plan"])
    else:
        loaded = rc.load_real_line_cases(split, manifest_path=manifest_path,
                                         weather_path=weather_path, input_root=input_root)
    base = [c for c, _ in loaded]
    meta = {c.name: m for c, m in loaded}
    cases, zones, log = rc.build_real_set(base, cfg["salt"], cfg["variants"],
                                          min_growth=cfg["min_noop_growth_cells"],
                                          zone_min=cfg["urban_zone"]["min_zone_noop"])
    tmp = out / (paths["pickle"] + ".tmp")
    with open(tmp, "wb") as fh:
        pickle.dump(dict(cases=cases, zones=zones), fh)
    os.replace(tmp, pkl)
    accepted = len(log["accepted_fires"])
    manifest = dict(
        schema_version="task-052-real-set/1.0", task=rc.TASK, adr=cfg["adr"],
        config=Path(args.config).as_posix(), config_sha256=digest, code_commit=_commit(),
        built_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        build_seconds=round(time.time() - started, 1), split=split,
        fires_total=total, fires_loaded=len(loaded), accepted_fires=accepted,
        cases=len(cases), urban_variants=len(zones), enough_fires=accepted >= cfg["min_fires"],
        test_allowed=(accepted >= cfg["decision"]["min_fires_for_test"]) if "decision" in cfg else None,
        weather_sha256=weather_sha, input_receipts=receipts,
        fires_below_floor=log["fires_below_floor"], excluded_variants=log["excluded_variants"],
        variants=log["variants"], urban=log["urban"], fire_metadata=meta,
        case_fingerprints={c.name: hy.case_fingerprint(c) for c in cases},
        set_fingerprint=hy.set_fingerprint(cases), pickle_sha256=sha256_file(pkl),
        policies_run="none (only loading, the no-op runs and the growth floor)")
    if test:
        manifest.update(
            cohort_manifest=data["manifest"], cohort_manifest_sha256=scope["manifest_sha"],
            cohort_cases=len(scope["ids"]), cases_not_fitting_map=scope["not_fitting"],
            cases_without_inputs=scope["not_loaded"], fuel_release=data["fuel_release"],
            fuel_rule=data["fuel_rule"])
    text = json.dumps(manifest, indent=2, sort_keys=True, default=_json) + "\n"
    (out / "manifest.json").write_text(text, encoding="utf-8")
    Path(args.manifest or paths["manifest"]).write_text(text, encoding="utf-8")
    print("real %s: %d/%d fires loaded, %d pass the floor (%d cases), %d urban variants"
          % (split.upper(), len(loaded), total, accepted, len(cases), len(zones)))
    if receipts is not None:
        print("inputs vs reference: fuel %d/%d, terrain %d/%d match"
              % (receipts["fuel_match"], total, receipts["terrain_match"], total))
    if test:
        print("TEST cohort: %d cases, %d fit the map (%d listed as not fitting), %d without inputs; "
              "fuel LANDFIRE LF2023 (pre-event; LF2024 would leak the 2024 fires)"
              % (len(scope["ids"]), total, len(scope["not_fitting"]), len(scope["not_loaded"])))
        if len(loaded) != total:
            print("STOP: not every fitting TEST case loaded; this is a failed technical check "
                  "(ADR-085 item 8); report before any policy runs")
    if accepted < cfg["min_fires"]:
        print("STOP: fewer than %d fires pass the floor; decide in an %s addendum before "
              "any policy runs" % (cfg["min_fires"], cfg["adr"]))
    elif manifest["test_allowed"] is False:
        print("NOTE: fewer than %d fires pass the floor; the result will be descriptive only "
              "(%s)" % (cfg["decision"]["min_fires_for_test"], cfg["adr"]))


def _json(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(type(value))


# --------------------------------------------------------------- jobs (rl-venv)

_SAMPLE = {}


def _load(path):
    key = str(path)
    if key not in _SAMPLE:
        _SAMPLE.clear()
        with open(path, "rb") as fh:
            data = pickle.load(fh)
        bl.slim_cases(data["cases"])
        _SAMPLE[key] = data
    return _SAMPLE[key]


def _env(path, cfg, budget):
    return bl.make_env(_load(path)["cases"], budget, cfg["min_noop_growth_cells"],
                       **dict(cfg["environment"]))


def _penv(path, cfg, budget):
    d = _load(path)
    return pr.make_priority_env(d["cases"], d["zones"], budget, cfg["urban_zone"]["weight"],
                                cfg["min_noop_growth_cells"], **dict(cfg["environment"]))


def _job_A(path, cfg, seed, budget):
    rec = cfg["v3_models"][str(seed)]
    model = bl.load_model(rec["path"], rec["sha256"])
    rows = hy.evaluate_logged(_env(path, cfg, budget), hy.hybrid_actor(model, cfg["first_rule"]),
                              (budget,), "A")
    return dict(rows=[dict(r, seed=seed) for r in rows])


def _job_v3(path, cfg, seed, budget):
    rec = cfg["v3_models"][str(seed)]
    model = bl.load_model(rec["path"], rec["sha256"])
    rows = hy.evaluate_logged(_env(path, cfg, budget), bl.model_actor(model), (budget,), "v3")
    return dict(rows=[dict(r, seed=seed) for r in rows])


def _job_rules(path, cfg, name, budget):
    return dict(rows=hy.evaluate_logged(_env(path, cfg, budget), bl.rule_actor(name), (budget,), name))


def _job_urbanP(path, cfg, seed, budget):
    rec = cfg["P_models"][str(seed)]
    model = bl.load_model(rec["path"], rec["sha256"])
    rows = pr.evaluate(_penv(path, cfg, budget), bl.model_actor(model), (budget,), "P")
    return dict(rows=[dict(r, seed=seed) for r in rows])


def _job_urban_rules(path, cfg, name, budget):
    return dict(rows=pr.evaluate(_penv(path, cfg, budget), pr.actor(name), (budget,), name))


_JOBS = {"A": _job_A, "v3": _job_v3, "rules": _job_rules, "urbanP": _job_urbanP,
         "urban-rules": _job_urban_rules}


def _run_job(job):
    kind, path, cfg, args = job
    started = time.time()
    try:
        result = _JOBS[kind](path, cfg, *args)
    finally:
        for data in _SAMPLE.values():
            bl.release_caches(data["cases"])
    result["seconds"] = time.time() - started
    return result


def job_plan(cfg, urban=True):
    """(name, kind, args) for every evaluation job; the urban jobs only if there are zones."""
    pol, seeds, plan = cfg["policies"], cfg["training_seeds"], []
    for s in seeds:
        for b in pol["A"]["budgets"]:
            plan.append(("A-%d-B%d" % (s, b), "A", (s, b)))
        for b in pol["v3"]["budgets"]:
            plan.append(("v3-%d-B%d" % (s, b), "v3", (s, b)))
    for b in pol["downwind"]["budgets"]:
        plan.append(("rules-downwind-B%d" % b, "rules", ("downwind", b)))
    for name in cfg["rules"]:
        if name == "downwind":
            continue
        for b in pol["sectors"]["budgets"]:
            plan.append(("rules-%s-B%d" % (name, b), "rules", (name, b)))
    if urban:
        for b in pol["urban"]["budgets"]:
            for s in seeds:
                plan.append(("urbanP-%d-B%d" % (s, b), "urbanP", (s, b)))
            for name in ("downwind", pr.TOWARD_ZONE):
                plan.append(("urban-rules-%s-B%d" % (name, b), "urban-rules", (name, b)))
    return plan


def run_jobs(pool, plan, path, cfg, jobs_dir, workers, log=print):
    """Each finished job is written at once, so a stopped run resumes with the same command."""
    from concurrent.futures import FIRST_COMPLETED, wait
    jobs_dir = Path(jobs_dir)
    jobs_dir.mkdir(parents=True, exist_ok=True)
    done = {}
    for name, *_ in plan:
        f = jobs_dir / (name + ".json")
        if f.exists():
            done[name] = json.loads(f.read_text(encoding="utf-8"))
    waiting = [p for p in plan if p[0] not in done]
    running = {}
    while waiting or running:
        while waiting and len(running) < workers:
            name, kind, args = waiting.pop(0)
            running[pool.submit(_run_job, (kind, path, cfg, args))] = name
        finished, _ = wait(running, return_when=FIRST_COMPLETED)
        for fut in finished:
            name = running.pop(fut)
            done[name] = fut.result()
            (jobs_dir / (name + ".json")).write_text(json.dumps(done[name]) + "\n", encoding="utf-8")
            log("%s done in %.0f s (%d/%d)" % (name, done[name]["seconds"], len(done), len(plan)))
    return done


def collect(done):
    out = dict(agents=[], rules=[], urban=[])
    for name, d in done.items():
        key = ("urban" if name.startswith("urban") else
               "rules" if name.startswith("rules-") else "agents")
        out[key] += d["rows"]
    return out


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


def analyse(cfg, rows, prep):
    """ADR-083: the D6 gate (technical, A - downwind at B=2 >= 0, safety) and descriptions."""
    agents, rules, urban = rows["agents"], rows["rules"], rows.get("urban") or []
    seeds, stats, first = cfg["training_seeds"], cfg["statistics"], cfg["first_rule"]
    pol = cfg["policies"]
    fires = sorted({bl.fire_of(r["case"]) for r in rules if r["policy"] == first})
    for label in ("A", "v3"):
        for b in pol[label]["budgets"]:
            ref = sorted(r["case"] for r in rules if r["policy"] == first and r["budget"] == b)
            for s in seeds:
                got = sorted(r["case"] for r in agents
                             if r["policy"] == label and r["budget"] == b and r["seed"] == s)
                if got != ref:
                    raise ValueError("%s B%d seed %d is not paired with downwind" % (label, b, s))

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

    a_minus = {}
    for b in pol["A"]["budgets"]:
        a_minus["B%d" % b] = _stats(matrix("A", b) - rule_vec(first, b), stats,
                                    dict(A_mean=float(matrix("A", b).mean()),
                                         downwind_mean=float(rule_vec(first, b).mean())))
    safety = {}
    for b in pol["A"]["budgets"]:
        if b == 1:
            continue
        cc = matrix("A", b, "close_calls") - rule_vec(first, b, "close_calls")
        lo, hi = bl.two_level_bootstrap(cc, n=stats["bootstrap_resamples"], seed=stats["seed"])
        lost_a = sum(r["units_lost"] for r in agents if r["policy"] == "A" and r["budget"] == b)
        lost_d = sum(r["units_lost"] for r in rules if r["policy"] == first and r["budget"] == b)
        per_seed = lost_a / float(len(seeds))
        safety["B%d" % b] = dict(close_call_diff_mean=float(cc.mean()), close_call_diff_ci95=[lo, hi],
                                 units_lost_A_per_seed=per_seed, units_lost_downwind=lost_d,
                                 non_inferior=bool(hi <= cfg["safety"]["close_call_margin"]
                                                   and per_seed <= lost_d))
    b1 = hy.budget_one_check(agents, rules, "A")
    invalid = int(sum(r["invalid"] for r in agents if r["policy"] == "A"))
    gb = int((cfg.get("gate_D6") or cfg.get("decision"))["budget"])
    expected_fires = cfg["data"]["fires"] if cfg["data"]["fires"] is not None else prep["fires_total"]
    technical = bool(prep["fires_loaded"] == prep["fires_total"] == expected_fires
                     and prep["fires_total"] > 0 and b1["ok"] and invalid == 0)
    safe = bool(safety["B%d" % gb]["non_inferior"])
    verdicts = {}
    if "gate_D6" in cfg:
        performance = bool(a_minus["B%d" % gb]["mean"] >= cfg["gate_D6"]["min_mean_difference"])
        verdicts["gate_D6"] = dict(
            technical=technical, performance=performance, safety=safe,
            passes=technical and performance and safe, fires_loaded=prep["fires_loaded"],
            fires_total=prep["fires_total"], accepted_fires=prep["accepted_fires"],
            invalid_actions_A=invalid, budget=gb)
    if "decision" in cfg:
        verdicts["decision"] = _decision(cfg["decision"], a_minus["B%d" % gb], technical, safe,
                                         prep, invalid)
    descriptive = {}
    for b in pol["v3"]["budgets"]:
        descriptive["v3_minus_downwind_B%d" % b] = _stats(matrix("v3", b) - rule_vec(first, b), stats)
        descriptive["A_minus_v3_B%d" % b] = _stats(matrix("A", b) - matrix("v3", b), stats)
    means = {}
    for name in cfg["rules"]:
        budgets = pol["downwind"]["budgets"] if name == first else pol["sectors"]["budgets"]
        for b in budgets:
            means["%s_B%d" % (name, b)] = float(rule_vec(name, b).mean())
    for label in ("A", "v3"):
        for b in pol[label]["budgets"]:
            means["%s_B%d" % (label, b)] = float(matrix(label, b).mean())
    best = max((n for n in cfg["rules"]), key=lambda n: means.get("%s_B%d" % (n, gb), -np.inf))
    behaviour = {}
    ref_actions = {(r["case"], r["budget"]): r["actions"] for r in rules if r["policy"] == first}
    for b in pol["A"]["budgets"]:
        rs = [r for r in agents if r["policy"] == "A" and r["budget"] == b]
        behaviour["A_B%d" % b] = dict(
            second_action_as_downwind_share=float(np.mean(
                [r["actions"][1] == ref_actions[(r["case"], b)][1] for r in rs])),
            mean_lines=float(np.mean([r["lines"] for r in rs])),
            fire_out_early=int(sum(r["fire_out_early"] for r in rs)))
    urban_out = dict(variants=0)
    if urban:
        cases_u = sorted({r["case"] for r in urban if r["policy"] == first})
        urban_out = dict(variants=len(cases_u), fires=len({bl.fire_of(c) for c in cases_u}),
                         priority_loss={}, saved={})
        for name in sorted({r["policy"] for r in urban}):
            rs = [r for r in urban if r["policy"] == name]
            urban_out["priority_loss"][name] = float(np.mean([r["priority_loss"] for r in rs]))
            urban_out["saved"][name] = float(np.mean([r["saved"] for r in rs]))
    return dict(verdicts, A_minus_downwind=a_minus, safety=safety, budget_one_check=b1,
                descriptive=descriptive, means=means, best_rule_B2=best, behaviour=behaviour,
                urban=urban_out)


def _decision(dec, main, technical, safe, prep, invalid):
    """ADR-084: non-inferiority with margin, then (fixed sequence) superiority."""
    test_allowed = prep["accepted_fires"] >= dec["min_fires_for_test"]
    out = dict(budget=dec["budget"], margin=dec["margin"], test_allowed=bool(test_allowed),
               technical=technical, safety=safe, fires_loaded=prep["fires_loaded"],
               fires_total=prep["fires_total"], accepted_fires=prep["accepted_fires"],
               invalid_actions_A=invalid, mean=main["mean"], ci95=main["ci95"], p=main["p"],
               non_inferior=None, better=None)
    if not (technical and safe):
        out["verdict"] = "failed_check"
    elif not test_allowed:
        out["verdict"] = "descriptive_only"
    else:
        out["non_inferior"] = bool(main["ci95"][0] > -dec["margin"])
        out["better"] = bool(out["non_inferior"] and bl.helps(main["p"], main["mean"],
                                                               main["ci95"][0], 0.0))
        out["verdict"] = ("better" if out["better"] else
                          "not_worse" if out["non_inferior"] else "not_shown")
    return out


# --------------------------------------------------------------- run (rl-venv)

def _resolve(local_root, path):
    p = Path(path)
    return p if p.is_absolute() else Path(local_root) / p


def run(args, cfg, digest):
    out = Path(args.out)
    paths = paths_for(cfg)
    manifest = json.loads(Path(args.manifest or paths["manifest"]).read_text(encoding="utf-8"))
    pkl = out / paths["pickle"]
    if manifest["config_sha256"] != digest:
        raise SystemExit("the prepared set belongs to another config")
    if sha256_file(pkl) != manifest["pickle_sha256"]:
        raise SystemExit("%s differs from the committed manifest" % pkl)
    if not manifest["enough_fires"]:
        raise SystemExit("fewer than %d fires pass the floor; %s addendum first"
                         % (cfg["min_fires"], cfg["adr"]))
    if manifest["split"] != cfg["data"]["split"]:
        raise SystemExit("the prepared set is another split")
    cfg = json.loads(json.dumps(cfg))
    for group in ("v3_models", "P_models"):
        for rec in cfg[group].values():
            rec["path"] = str(_resolve(args.local_root, rec["path"]))
    started = time.time()
    plan = job_plan(cfg, urban=manifest["urban_variants"] > 0)
    with ProcessPoolExecutor(args.workers, initializer=_lower_priority) as pool:
        done = run_jobs(pool, plan, str(pkl), cfg, out / "jobs", args.workers,
                        log=lambda m: print(m, flush=True))
    rows = collect(done)
    prep = dict(fires_loaded=manifest["fires_loaded"], fires_total=manifest["fires_total"],
                accepted_fires=manifest["accepted_fires"])
    report = dict(
        schema_version="task-052-real-train/1.0", task=rc.TASK, adr=cfg["adr"],
        config=Path(args.config).as_posix(), config_sha256=digest, code_commit=_commit(),
        data=("%d real FEDS %s fires (FEDS start, LANDFIRE fuel and terrain, gridMET weather); "
              "spread by the project CA; %s"
              % (manifest["fires_total"], cfg["data"]["split"].upper(),
                 "TEST 2024 scored once under ADR-085; fuel LANDFIRE LF2023, the pre-event map "
                 "(LF2024 would likely contain the 2024 fires: information leakage)"
                 if cfg["data"]["split"] == rc.TEST_SPLIT else "no TEST data")),
        prepared=dict(prep, cases=manifest["cases"], urban_variants=manifest["urban_variants"],
                      set_fingerprint=manifest["set_fingerprint"],
                      fires_below_floor=manifest["fires_below_floor"]),
        analysis=analyse(cfg, rows, prep),
        environment=dict(platform=platform.platform(), python=platform.python_version(),
                         workers=args.workers),
        cpu_seconds_all_jobs=round(sum(d["seconds"] for d in done.values()), 1),
        wall_seconds_this_invocation=round(time.time() - started, 1))
    path = Path(args.report or paths["report"])
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / "rows.json").write_text(json.dumps(rows) + "\n", encoding="utf-8")
    print("report:", path)
    g = report["analysis"].get("gate_D6")
    if g:
        print("gate D6: technical %s, performance %s, safety %s -> %s"
              % (g["technical"], g["performance"], g["safety"], "PASSES" if g["passes"] else "CLOSED"))
    d = report["analysis"].get("decision")
    if d:
        print("%s verdict: %s (A - downwind B2 mean %+.4f, 95%% CI [%+.4f, %+.4f], %d fires)"
              % (cfg["adr"], d["verdict"], d["mean"], d["ci95"][0], d["ci95"][1], d["accepted_fires"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("prepare", "run"))
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--local-root", default=str(ROOT))
    parser.add_argument("--manifest", help="default: the committed manifest of the config's split")
    parser.add_argument("--report")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    cfg_path = Path(args.config)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    check_config(cfg)
    if cfg.get("adr") == "ADR-085":
        tg.require_test_plan(cfg_path)  # TEST opens only under the unchanged frozen plan
    digest = sha256_file(cfg_path)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = out / "config.sha256"
    if stamp.exists() and stamp.read_text().strip() != digest:
        raise SystemExit("output directory belongs to a different config")
    stamp.write_text(digest + "\n")
    (prepare if args.command == "prepare" else run)(args, cfg, digest)


if __name__ == "__main__":
    main()
