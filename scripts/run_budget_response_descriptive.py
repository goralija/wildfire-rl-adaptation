"""Post-hoc, descriptive TASK-053 addendum: the same budget-response measurement on
``dispatch`` for the 36 cases of the frozen ``timed`` run (ADR-068 addendum).

This is NOT a pre-registered decision run. The ADR-067 rule already fired on ``timed``.
The addendum only describes how the three line-control variants compare on identical
large fires; any platform change needs a new ADR and the team.

Usage (repository root, PYTHONPATH=src):
  python scripts/run_budget_response_descriptive.py --mode dispatch \
      --timed-dir .local/budget-response/run-1/main/timed \
      --out-dir .local/budget-response/descriptive --workers 3
  python scripts/run_budget_response_descriptive.py --report \
      --timed-dir ... --out-dir ...
"""
import argparse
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
sys.path.insert(0, str(ROOT / "scripts"))

from wildfire_rl import budget_response as br  # noqa: E402
from run_budget_response_check import _lower_priority, sha256_file  # noqa: E402

CONFIG = ROOT / "configs" / "frozen" / "budget-response-check-v1.json"
REPORT = ROOT / "reports" / "synthetic" / "budget-response-descriptive-v1.json"
MODES = ("dispatch",)  # the user excluded instant on 2026-12-06


def run_case(seed, mode, config):
    _lower_priority()
    started = time.perf_counter()
    case, info = br.make_large_case(seed, shape=tuple(config["shape"]),
                                    min_growth_cells=config["min_noop_growth_cells"],
                                    max_attempts=config["max_attempts"],
                                    wind_adjustment=config["wind_adjustment"])
    if case is None:
        raise RuntimeError("seed %d was a kept timed case but is excluded now" % seed)
    row = br.evaluate_case(case, mode)
    row.update(seed=seed, noop_edge=info["noop_edge"], seconds_total=time.perf_counter() - started)
    return row


def kept_timed(timed_dir):
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(timed_dir).glob("case-*.json"))]
    return [r for r in rows if not r.get("excluded")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--timed-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if not 1 <= args.workers <= 3:
        raise SystemExit("AGENTS.md: at most three workers plus the coordinator")
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    timed = kept_timed(args.timed_dir)
    seeds = [r["seed"] for r in timed]
    if len(seeds) != 36:
        raise SystemExit("expected the 36 kept cases of the frozen timed run, got %d" % len(seeds))
    out = Path(args.out_dir)
    if args.report:
        return write_report(config, timed, out)
    stage = out / args.mode
    stage.mkdir(parents=True, exist_ok=True)
    todo = [s for s in seeds if not (stage / ("case-%d.json" % s)).exists()]
    started = time.time()
    print("mode %s: %d cases, %d to run" % (args.mode, len(seeds), len(todo)), flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_case, s, args.mode, config): s for s in todo}
        for done, future in enumerate(as_completed(futures), 1):
            row = future.result()
            (stage / ("case-%d.json" % row["seed"])).write_text(json.dumps(row), encoding="utf-8")
            print("[%d/%d] seed %d %.0fs (elapsed %.1f min)" % (
                done, len(todo), row["seed"], row["seconds_total"], (time.time() - started) / 60), flush=True)


def write_report(config, timed, out):
    by_mode = {"timed": timed}
    for mode in MODES:
        rows = [json.loads((out / mode / ("case-%d.json" % r["seed"])).read_text(encoding="utf-8"))
                for r in timed]
        by_mode[mode] = rows
    for mode, rows in by_mode.items():
        if [r["noop_new_cells"] for r in rows] != [r["noop_new_cells"] for r in timed]:
            raise SystemExit("%s cases differ from the timed cases" % mode)
    summaries = {m: br.summarize(rows, config["min_effect"]) for m, rows in by_mode.items()}
    per_case = {}
    for mode, rows in by_mode.items():
        for r in rows:
            per_case.setdefault(r["case"], {"noop_new_cells": r["noop_new_cells"]})[mode] = dict(
                oracle={b: round(v, 6) for b, v in r["oracle"].items() if v is not None},
                cross_seed={b: (None if v is None else round(v, 6)) for b, v in r["cross_seed"].items()})
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # pragma: no cover
        commit = None
    report = dict(
        schema_version="budget-response-descriptive/1.0", task="TASK-053 addendum",
        adr="ADR-068 addendum (post-hoc, descriptive; not a decision run)",
        data="synthetic procedural fires only; the 36 kept cases of the frozen timed run",
        config=str(CONFIG.relative_to(ROOT)).replace("\\", "/"), config_sha256=sha256_file(CONFIG),
        code_commit=commit, environment=dict(python=platform.python_version(), platform=platform.platform()),
        summaries=summaries, per_case=per_case)
    REPORT.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({m: {k: s[k] for k in ("primary_R1_cross_seed_b4_minus_b1",
                                             "R2_cross_seed_b2_minus_b1", "in_sample_oracle_b4_minus_b1",
                                             "downwind_b4_minus_b1", "oracle_mean", "cross_seed_mean",
                                             "headroom_b4", "best_pair_switch_share",
                                             "seconds_per_case_median")}
                      for m, s in summaries.items()}, indent=1))
    print("wrote", REPORT)


if __name__ == "__main__":
    main()
