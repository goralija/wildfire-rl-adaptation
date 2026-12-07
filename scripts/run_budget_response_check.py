"""Run the pre-registered TASK-053 budget-response check (ADR-067) on synthetic fires only.

Usage (from the repository root, PYTHONPATH=src):
  python scripts/run_budget_response_check.py --config configs/frozen/budget-response-check-v1.json \
      --mode timed --out-dir .local/budget-response/run-1 --workers 3 [--pilot]

Stages follow the frozen rule: ``timed`` first; ``dispatch`` only when ``timed`` does
not respond to the budget. Per-case results go to the ignored ``--out-dir`` and are
reused on restart (resume refuses a changed config). ``--pilot`` runs the separate
pilot seeds and prints only no-op growth, exclusions and timing; its policy outcomes
are never printed or analysed. Without ``--pilot`` the compact report
``reports/synthetic/budget-response-check-v1.json`` is (re)written from every finished
stage.
"""
import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wildfire_rl import budget_response as br  # noqa: E402
from wildfire_rl import ca_phase_b as pb  # noqa: E402

REPORT = ROOT / "reports" / "synthetic" / "budget-response-check-v1.json"
MODES = ("timed", "dispatch")


def _lower_priority():
    try:
        os.nice(19)
    except (AttributeError, OSError):
        if sys.platform == "win32":
            import ctypes
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, 0x4000)  # BELOW_NORMAL


def growth_summary(values):
    """Median, minimum and maximum of per-case no-op growth (true median for even n)."""
    values = list(values)
    return dict(median=float(statistics.median(values)), min=min(values), max=max(values))


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_config(config):
    expected = dict(version=br.VERSION, phase_b_version=pb.VERSION,
                    decision_hours=list(pb.DECISION_HOURS), horizon_hours=pb.HORIZON_HOURS,
                    tail_hours=pb.TAIL_HOURS, shift_hours=pb.SHIFT_HOURS,
                    standoff={m: pb.STANDOFF[m] for m in MODES},
                    wind_adjustment=pb.ALIGNED_WIND_ADJUSTMENT)
    for key, value in expected.items():
        if config[key] != value:
            raise SystemExit("config %s=%r disagrees with code %r" % (key, config[key], value))


def run_case(seed, mode, config, pilot):
    _lower_priority()
    started = time.perf_counter()
    case, info = br.make_large_case(seed, shape=tuple(config["shape"]),
                                    min_growth_cells=config["min_noop_growth_cells"],
                                    max_attempts=config["max_attempts"],
                                    wind_adjustment=config["wind_adjustment"])
    selection_seconds = time.perf_counter() - started
    if case is None:
        return dict(seed=seed, mode=mode, excluded=info["excluded"], seconds=selection_seconds)
    row = br.evaluate_case(case, mode)
    row.update(seed=seed, noop_edge=info["noop_edge"], selection_seconds=selection_seconds,
               seconds_total=time.perf_counter() - started)
    if pilot:  # timing and growth only; outcomes are dropped before they are written
        row = {k: row[k] for k in ("seed", "case", "mode", "noop_new_cells", "noop_edge",
                                   "episodes", "seconds", "selection_seconds", "seconds_total")}
    return row


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # pragma: no cover
        return None


def load_stage(out_dir, seeds, mode):
    rows = []
    for s in seeds:
        path = out_dir / mode / ("case-%d.json" % s)
        if not path.exists():
            return None
        rows.append(json.loads(path.read_text(encoding="utf-8")))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.workers <= 3:
        raise SystemExit("AGENTS.md: at most three workers plus the coordinator")
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    check_config(config)
    config_sha = sha256_file(args.config)
    out_dir = Path(args.out_dir) / ("pilot" if args.pilot else "main")
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = out_dir / "config.sha256"
    if stamp.exists() and stamp.read_text().strip() != config_sha:
        raise SystemExit("output directory belongs to a different config")
    stamp.write_text(config_sha)
    seeds = config["pilot_seeds"] if args.pilot else config["seeds"]

    if args.mode == "dispatch" and not args.pilot:
        timed = load_stage(out_dir, seeds, "timed")
        if timed is None:
            raise SystemExit("the frozen rule runs dispatch only after the full timed stage")
        kept = [r for r in timed if not r.get("excluded")]
        verdict = br.decide({"timed": br.summarize(kept, config["min_effect"])
                             ["primary_R1_cross_seed_b4_minus_b1"]})
        if verdict["choice"] != "run dispatch":
            raise SystemExit("timed responds to budget; the dispatch stage is not run (%s)" % verdict)

    stage_dir = out_dir / args.mode
    stage_dir.mkdir(exist_ok=True)
    todo = [s for s in seeds if not (stage_dir / ("case-%d.json" % s)).exists()]
    started = time.time()
    print("mode %s: %d cases, %d to run, workers=%d" % (args.mode, len(seeds), len(todo), args.workers),
          flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_case, s, args.mode, config, args.pilot): s for s in todo}
        for done, future in enumerate(as_completed(futures), 1):
            row = future.result()
            (stage_dir / ("case-%d.json" % row["seed"])).write_text(json.dumps(row), encoding="utf-8")
            print("[%d/%d] seed %d %.0fs (elapsed %.1f min)%s" % (
                done, len(todo), row["seed"], row.get("seconds_total", row["seconds"]),
                (time.time() - started) / 60,
                " EXCLUDED" if row.get("excluded") else " noop=%d" % row["noop_new_cells"]), flush=True)
    rows = load_stage(out_dir, seeds, args.mode)
    if args.pilot:
        kept = [r for r in rows if not r.get("excluded")]
        print(json.dumps(dict(
            mode=args.mode, excluded=[r["seed"] for r in rows if r.get("excluded")],
            noop_new_cells=[r["noop_new_cells"] for r in kept],
            seconds_total=[round(r["seconds_total"], 1) for r in kept],
            selection_seconds=[round(r["selection_seconds"], 1) for r in rows if "selection_seconds" in r],
            episodes=[r["episodes"] for r in kept]), indent=1))
        return
    write_report(config, config_sha, out_dir, seeds, args)


def write_report(config, config_sha, out_dir, seeds, args):
    stages, decision_input = {}, {}
    for mode in MODES:
        rows = load_stage(out_dir, seeds, mode)
        if rows is None:
            continue
        kept = [r for r in rows if not r.get("excluded")]
        summary = br.summarize(kept, config["min_effect"])
        decision_input[mode] = summary["primary_R1_cross_seed_b4_minus_b1"]
        per_case = {r["case"]: dict(
            seed=r["seed"], noop_new_cells=r["noop_new_cells"], noop_edge=r["noop_edge"],
            alt_noop_new_cells=r["alt_noop_new_cells"],
            oracle={b: round(v, 6) for b, v in r["oracle"].items() if v is not None},
            cross_seed={b: (None if v is None else round(v, 6)) for b, v in r["cross_seed"].items()},
            chosen_plan=r["chosen_plan"], greedy_b4_plan=r["greedy_b4_plan"],
            downwind={"1": r["b1"]["downwind"], "2": r["b2"]["downwind"], "4": r["b4"]["downwind"]})
            for r in kept}
        stages[mode] = dict(summary=summary,
                            excluded_seeds=[dict(seed=r["seed"], reason=r["excluded"])
                                            for r in rows if r.get("excluded")],
                            noop_new_cells=growth_summary(r["noop_new_cells"] for r in kept),
                            edge_contact_cases=int(sum(r["noop_edge"] for r in kept)),
                            per_case=per_case)
    report = dict(
        schema_version="budget-response-check/1.0", task="TASK-053", adr="ADR-067",
        data="synthetic procedural fires only; no FEDS, VALIDATION or TEST data",
        config=args.config.replace("\\", "/"), config_sha256=config_sha, code_commit=git_commit(),
        environment=dict(python=platform.python_version(), platform=platform.platform(),
                         workers=args.workers),
        seeds_planned=len(seeds), stages=stages, decision=br.decide(decision_input))
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(dict(decision=report["decision"],
                          summaries={m: {k: v for k, v in s["summary"].items()}
                                     for m, s in stages.items()}), indent=1))
    print("wrote", REPORT)


if __name__ == "__main__":
    main()
