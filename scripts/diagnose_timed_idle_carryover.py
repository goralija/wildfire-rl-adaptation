"""Review diagnostic (2026-12-07): does banking idle crew minutes change ``timed`` outcomes?

In the frozen ``ca_phase_b._run_line`` (mode ``timed``) the crew's work clock advances on
every 2-minute substep of its 12 h shift, also while it waits for the hourly re-anchor or
when every remaining target cell is already burnt, lined or non-fuel. Those minutes are
banked and spent later, possibly several cells in one substep after the re-anchor. The
total work per shift stays capped at 12 h.

This script does not change the frozen module. ``run_timed`` is a copy of the ``timed``
path with one switch:

* ``bank_idle=True`` reproduces the frozen runner bit for bit (checked on every case);
* ``bank_idle=False`` adds the 2 minutes only when a buildable target cell exists, so
  idle time is lost.

Both runs use the same case, spread seed, policies and budgets. Only fixed policies are
used, as in phase B (8 sectors and ``downwind``); no learning, no FEDS, VALIDATION or
TEST 2024 data.

Usage (from the repository root):
  PYTHONPATH=src python scripts/diagnose_timed_idle_carryover.py --workers 3
"""
import argparse
import json
import os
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

from wildfire_rl import ca_phase_b as pb  # noqa: E402
from wildfire_rl.synthetic_ca import UNBURNED  # noqa: E402

REPORT = ROOT / "reports" / "synthetic" / "timed-idle-carryover-diagnostic-v1.json"
BUDGETS = (1, 2, 4)
# Phase B (ADR-064): frozen config seeds and generator settings.
PHASE_B = dict(name="phase-b", config="configs/frozen/ca-phase-b-comparison-v1.json",
               seeds=list(range(70000, 70060)), min_growth=pb.MIN_NOOP_GROWTH_CELLS,
               max_attempts=16)
# TASK-053 (ADR-067): larger fires, the same generator with a 500-cell no-op floor and
# up to 32 attempts (budget_response.make_large_case with the frozen plan's settings).
LARGE = dict(name="task-053-large", config="configs/frozen/budget-response-check-v1.json",
             seeds=list(range(71000, 71060)), min_growth=500, max_attempts=32)


def _buildable(fire, land, r, c):
    return (land.burnable[r, c] and fire.state[r, c] == UNBURNED and not fire.line[r, c]
            and pb.crew_minutes_per_cell(land, r, c) is not None)


def run_timed(case, policy, budget, *, bank_idle=True, hours=pb.TOTAL_HOURS):
    """Copy of ``ca_phase_b._run_line`` for mode ``timed`` with an idle-time switch.

    Returns (fire, lines, sectors, idle_minutes). ``idle_minutes`` counts the substeps in
    which the crew had no buildable target; with ``bank_idle=True`` they were banked.
    """
    fire = pb._start(case)
    land = case.landscape
    standoff = pb.STANDOFF["timed"]
    remaining, lines, sectors = budget, 0, []
    job = None
    idle = [0.0]

    for hour in range(hours):
        if hour in pb.DECISION_HOURS and hour < pb.HORIZON_HOURS and remaining > 0:
            sector = policy(pb._view(case, fire, hour, standoff))
            if sector is not None:
                cells = pb.sector_cells(fire, sector, standoff)
                if cells and any(land.burnable[r, c] for r, c in cells):
                    remaining -= 1
                    lines += 1
                    sectors.append(int(sector))
                    job = dict(sector=int(sector), cells=pb._centre_out(cells), index=0,
                               progress=0.0, anchored=hour,
                               left=pb.SHIFT_HOURS * pb.SUBSTEPS_PER_HOUR)

        def build(_sub, job=job, hour=hour):
            if job is None or job["left"] <= 0:
                return
            job["left"] -= 1
            if bank_idle:
                job["progress"] += pb.SUBSTEP_MINUTES
            if job["index"] >= len(job["cells"]) and job["anchored"] < hour:
                job["cells"] = pb._centre_out(pb.sector_cells(fire, job["sector"], standoff))
                job["index"] = 0
                job["anchored"] = hour
            while job["index"] < len(job["cells"]) and not _buildable(fire, land, *job["cells"][job["index"]]):
                job["index"] += 1  # nonfuel needs no line; a burnt cell is lost
            if job["index"] >= len(job["cells"]):
                idle[0] += pb.SUBSTEP_MINUTES
                return
            if not bank_idle:
                job["progress"] += pb.SUBSTEP_MINUTES
            while job["index"] < len(job["cells"]):
                r, c = job["cells"][job["index"]]
                if not _buildable(fire, land, r, c):
                    job["index"] += 1
                    continue
                cost = pb.crew_minutes_per_cell(land, r, c)
                if job["progress"] + 1e-9 < cost:
                    return
                job["progress"] -= cost
                fire.line[r, c] = True
                job["index"] += 1

        pb._advance_hour(fire, case.weather[hour], build)
    return fire, lines, sectors, idle[0]


def episode(case, policy_name, budget, noop, *, bank_idle):
    fire, lines, sectors, idle = run_timed(case, pb.make_policy(policy_name), budget,
                                           bank_idle=bank_idle)
    out = pb._outcome(case, fire, noop, mode="timed", policy=policy_name, budget=budget,
                      lines=lines, sectors=sectors, seconds=0.0, keep_masks=True)
    out["idle_minutes"] = idle
    return out


def _lower_priority():
    try:
        os.nice(19)
    except (AttributeError, OSError):
        if sys.platform == "win32":
            import ctypes
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, 0x4000)  # BELOW_NORMAL


def run_case(args):
    sample, seed = args
    try:
        case = pb.make_synthetic_case(seed, min_growth_cells=sample["min_growth"],
                                      max_attempts=sample["max_attempts"])
    except ValueError as exc:
        return dict(seed=seed, excluded=str(exc))
    noop = pb.noop_final(case)
    rows = []
    for budget in BUDGETS:
        for name in pb.POLICIES:
            frozen = pb.run_episode(case, "timed", pb.make_policy(name), budget, noop=noop,
                                    keep_masks=True)
            banked = episode(case, name, budget, noop, bank_idle=True)
            for key in ("line_mask", "burned_mask"):
                if not np.array_equal(frozen[key], banked[key]):
                    raise AssertionError("copy disagrees with the frozen runner: %s %s %s"
                                         % (case.name, name, budget))
            lost = episode(case, name, budget, noop, bank_idle=False)
            rows.append(dict(policy=name, budget=budget, lines=banked["lines_dispatched"],
                             banked=banked["charged_saved_fraction"],
                             lost=lost["charged_saved_fraction"],
                             cells_banked=banked["line_cells"], cells_lost=lost["line_cells"],
                             idle_minutes=banked["idle_minutes"]))
    return dict(seed=seed, case=case.name, noop_new_cells=frozen["noop_new_cells"], rows=rows)


def summarize(cases):
    kept = [c for c in cases if "rows" in c]
    rows = [r for c in kept for r in c["rows"]]
    out = dict(cases=len(kept), excluded_seeds=[c["seed"] for c in cases if "excluded" in c],
               episodes=len(rows))
    for budget in BUDGETS:
        sel = [r for r in rows if r["budget"] == budget and r["lines"]]
        diff = np.array([r["banked"] - r["lost"] for r in sel])
        oracle = [(max(r["banked"] for r in c["rows"] if r["budget"] == budget),
                   max(r["lost"] for r in c["rows"] if r["budget"] == budget)) for c in kept]
        out["B%d" % budget] = dict(
            episodes_with_a_line=len(sel),
            episodes_changed=int((np.abs(diff) > 1e-12).sum()),
            mean_change_pp=float(100 * diff.mean()), min_change_pp=float(100 * diff.min()),
            max_change_pp=float(100 * diff.max()),
            oracle_mean_banked=float(np.mean([o[0] for o in oracle])),
            oracle_mean_lost=float(np.mean([o[1] for o in oracle])),
            line_cells_per_shift_banked=float(np.mean([r["cells_banked"] / r["lines"] for r in sel])),
            line_cells_per_shift_lost=float(np.mean([r["cells_lost"] / r["lines"] for r in sel])),
            idle_minutes_per_shift=float(np.mean([r["idle_minutes"] / r["lines"] for r in sel])))
    down = {b: [[r for r in c["rows"] if r["budget"] == b and r["policy"] == "downwind"][0]
                for c in kept] for b in BUDGETS}
    for key in ("banked", "lost"):
        d = np.array([r4[key] - r1[key] for r1, r4 in zip(down[1], down[4])])
        out["downwind_b4_minus_b1_" + key] = dict(mean=float(d.mean()),
                                                  ci95=list(pb.bootstrap_mean_ci(d)))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out", default=str(REPORT))
    args = parser.parse_args(argv)
    started = time.time()
    report = dict(schema_version="timed-idle-carryover-diagnostic/1.0",
                  purpose="review diagnostic of the frozen ca_phase_b timed build clock; "
                          "not a pre-registered experiment and not used for any decision rule",
                  code_commit=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                             capture_output=True, text=True).stdout.strip(),
                  data="synthetic procedural fires only; no FEDS, VALIDATION or TEST 2024 data",
                  policies=list(pb.POLICIES), budgets=list(BUDGETS),
                  change="charged saved fraction with banked idle minutes (frozen) minus "
                         "with idle minutes lost; positive = banking helps",
                  samples={})
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_lower_priority) as pool:
        for sample in (PHASE_B, LARGE):
            cases = list(pool.map(run_case, [(sample, s) for s in sample["seeds"]]))
            report["samples"][sample["name"]] = dict(
                generator=dict(seeds=[sample["seeds"][0], sample["seeds"][-1]],
                               min_noop_growth_cells=sample["min_growth"],
                               max_attempts=sample["max_attempts"], config=sample["config"]),
                summary=summarize(cases))
            print(sample["name"], json.dumps(report["samples"][sample["name"]]["summary"]), flush=True)
    report["environment"] = dict(platform=platform.platform(), python=platform.python_version(),
                                 workers=args.workers)
    report["wall_seconds"] = round(time.time() - started, 1)
    Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
