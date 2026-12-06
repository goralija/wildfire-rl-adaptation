"""Run the pre-registered TASK-048 phase-B comparison (ADR-064) on synthetic fires only.

Usage (from the repository root, PYTHONPATH=src):
  python scripts/run_ca_phase_b_comparison.py --config configs/frozen/ca-phase-b-comparison-v1.json \
      --out-dir .local/ca-phase-b/run-1 --workers 3 [--pilot]

Per-case results go to the ignored ``--out-dir`` and are reused on restart (resume
refuses a changed config). Without ``--pilot`` a compact report is written to
``reports/synthetic/ca-phase-b-comparison-v1.json``. ``--pilot`` only times the code on
the separate pilot seeds; its outcomes are never analysed.
"""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wildfire_rl import ca_phase_b as pb  # noqa: E402

REPORT = ROOT / "reports" / "synthetic" / "ca-phase-b-comparison-v1.json"


def _lower_priority():
    try:
        os.nice(19)
    except (AttributeError, OSError):
        if sys.platform == "win32":
            import ctypes
            BELOW_NORMAL = 0x4000
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, BELOW_NORMAL)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_config(config):
    """The frozen config must match the module constants it documents."""
    expected = dict(version=pb.VERSION, modes=list(pb.MODES), primary_modes=list(pb.PRIMARY_MODES),
                    policies=list(pb.POLICIES), standoff=pb.STANDOFF,
                    decision_hours=list(pb.DECISION_HOURS), horizon_hours=pb.HORIZON_HOURS,
                    tail_hours=pb.TAIL_HOURS, shift_hours=pb.SHIFT_HOURS,
                    wind_adjustment=pb.ALIGNED_WIND_ADJUSTMENT,
                    min_noop_growth_cells=pb.MIN_NOOP_GROWTH_CELLS)
    for key, value in expected.items():
        if config[key] != value:
            raise SystemExit("config %s=%r disagrees with code %r" % (key, config[key], value))


def run_case(seed, config):
    _lower_priority()
    started = time.perf_counter()
    try:
        case = pb.make_synthetic_case(seed, shape=tuple(config["shape"]),
                                      wind_adjustment=config["wind_adjustment"])
    except ValueError as exc:
        # Operational addendum to ADR-064: a seed whose generator never yields a fire
        # with the pre-registered no-op growth is excluded and recorded, not replaced.
        # The test depends on the no-op only, never on any policy outcome.
        return dict(seed=seed, case=None, excluded=str(exc), records=[],
                    seconds=time.perf_counter() - started)
    noop = pb.noop_final(case)
    records = []
    for mode in config["modes"]:
        for budget in config["budgets"]:
            for name in config["policies"]:
                out = pb.run_episode(case, mode, pb.make_policy(name), budget,
                                     policy_name=name, noop=noop)
                records.append(out)
    sens = pb.sensitivity(case)
    return dict(seed=seed, case=case.name, records=records, sensitivity=sens,
                urban_cells=int(case.landscape.urban.sum()),
                seconds=time.perf_counter() - started)


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # pragma: no cover - outside a checkout
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 3:
        raise SystemExit("AGENTS.md: at most three workers plus the coordinator")
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    check_config(config)
    config_sha = sha256_file(args.config)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = out_dir / "config.sha256"
    if stamp.exists() and stamp.read_text().strip() != config_sha:
        raise SystemExit("output directory belongs to a different config")
    stamp.write_text(config_sha)
    seeds = config["pilot_seeds"] if args.pilot else config["seeds"]
    todo = [s for s in seeds if not (out_dir / ("case-%d.json" % s)).exists()]
    started = time.time()
    print("cases: %d total, %d to run, workers=%d" % (len(seeds), len(todo), args.workers), flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_case, s, config): s for s in todo}
        for done, future in enumerate(as_completed(futures), 1):
            result = future.result()
            path = out_dir / ("case-%d.json" % result["seed"])
            path.write_text(json.dumps(result), encoding="utf-8")
            print("[%d/%d] seed %d %.1fs (elapsed %.1f min)%s" % (
                done, len(todo), result["seed"], result["seconds"], (time.time() - started) / 60,
                " EXCLUDED: " + result["excluded"] if result.get("excluded") else ""),
                flush=True)
    loaded = [json.loads((out_dir / ("case-%d.json" % s)).read_text(encoding="utf-8")) for s in seeds]
    excluded = [dict(seed=r["seed"], reason=r["excluded"]) for r in loaded if r.get("excluded")]
    results = [r for r in loaded if not r.get("excluded")]
    if args.pilot:
        timing = {r["case"]: round(r["seconds"], 1) for r in results}
        per_mode = {}
        for mode in config["modes"]:
            per_mode[mode] = round(sum(x["seconds"] for r in results for x in r["records"]
                                       if x["mode"] == mode) / len(results), 1)
        print(json.dumps({"pilot_case_seconds": timing, "mean_seconds_per_case_by_mode": per_mode}, indent=1))
        return
    write_report(config, config_sha, results, args, excluded)


def write_report(config, config_sha, results, args, excluded=()):
    records = [x for r in results for x in r["records"]]
    cases = [r["case"] for r in results]
    metrics = pb.summarize(records, cases, modes=config["modes"], budgets=tuple(config["budgets"]))
    rule = config["decision"]
    choice = pb.choose_platform({m: metrics[m] for m in pb.PRIMARY_MODES},
                                headroom_ratio=rule["headroom_ratio"],
                                max_cost_ratio=rule["max_cost_ratio"])
    sens = [r["sensitivity"] for r in results]
    base = [s["base_new_cells"] for s in sens]
    alignment = {}
    for row, key in (("P-11 urban", "urban_nonfuel"), ("P-12 wind", "wind_x3"),
                     ("P-13 seed", "other_seed"), ("P-10 crop", "crop128")):
        values = [s[key + "_new_cells"] for s in sens]
        rel = [abs(v - b) / b for v, b in zip(values, base) if b > 0 and v is not None]
        alignment[row] = dict(variant=key, required=pb.alignment_required(base, values,
                                                                           rule["alignment_threshold"]),
                              median_relative_change=float(sorted(rel)[len(rel) // 2]) if rel else None,
                              edge_contact_cases=int(sum(bool(s[key + "_edge"]) for s in sens)))
    alignment["base_edge_contact_cases"] = int(sum(bool(s["base_edge"]) for s in sens))
    urban_cases = [s for s in sens if s["urban_cells"] > 0]
    alignment["P-11 urban"]["cases_with_urban"] = len(urban_cases)
    alignment["P-11 urban"]["median_relative_change_urban_cases"] = (
        float(sorted(abs(s["urban_nonfuel_new_cells"] - s["base_new_cells"]) / s["base_new_cells"]
                     for s in urban_cases)[len(urban_cases) // 2]) if urban_cases else None)
    per_case = {}
    for r in results:
        rows = {}
        for x in r["records"]:
            rows.setdefault(x["mode"], {}).setdefault(str(x["budget"]), {})[x["policy"]] = (
                None if x["charged_saved_fraction"] is None else round(x["charged_saved_fraction"], 6))
        per_case[r["case"]] = dict(noop_new_cells=r["records"][0]["noop_new_cells"],
                                   urban_cells=r["urban_cells"], saved_fraction=rows,
                                   sensitivity=r["sensitivity"])
    report = dict(
        schema_version="ca-phase-b-comparison/1.0", task="TASK-048 phase B", adr="ADR-064/ADR-065",
        data="synthetic procedural fires only; no FEDS, VALIDATION or TEST data",
        config=args.config.replace("\\", "/"), config_sha256=config_sha, code_commit=git_commit(),
        environment=dict(python=platform.python_version(), platform=platform.platform(),
                         workers=args.workers),
        seeds_planned=len(config["seeds"]), excluded_seeds=list(excluded),
        cases=len(cases), episodes=len(records),
        wall_seconds_per_case=dict(median=float(sorted(r["seconds"] for r in results)[len(results) // 2]),
                                   total=float(sum(r["seconds"] for r in results))),
        metrics=metrics, decision=choice, alignment=alignment, per_case=per_case)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(dict(decision=choice, alignment=alignment,
                          metrics={m: {k: v for k, v in metrics[m].items()
                                       if k in ("eligible", "downwind_b4_minus_b1",
                                                "downwind_b4_minus_b1_ci95", "oracle_mean",
                                                "headroom_b1", "seconds", "line_cells_per_shift_b1",
                                                "units_lost", "close_calls")}
                                   for m in metrics}), indent=1))
    print("wrote", REPORT)


if __name__ == "__main__":
    main()
