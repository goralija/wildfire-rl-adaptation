"""ADR-074 signal check: is there something to learn in a setting? TRAIN fires only, no learning.

Per train case and setting: all 9 rules at B in {1, 2, 4}; the first observation; and at
B=2 a second-decision table (first crew by `downwind` at hour 0, then every action at
hour 12, with the hour-12 observation including the fire-trend features). Resumable.

  python scripts/task051_signal_check.py --sample <run-1>/sample-train.pkl --out <dir> --setting S1
  python scripts/task051_signal_check.py --out <dir> --analyse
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
from wildfire_rl import signal_check as sc  # noqa: E402

SETTINGS = {  # ADR-074, fixed before any measurement
    "S0": dict(crew="hand", standoff=4),   # the frozen setting (reference)
    "S1": dict(crew="dozer", standoff=4),
    "S2": dict(crew="dozer", standoff=7),
}
REALISM_ORDER = ("S0", "S1", "S2")  # tie-break: the setting closer to the frozen one
N_CASES = 120  # train cases 0-119, as the diagnosis
BUDGETS = (1, 2, 4)
_STATE = {}


def _init(sample, n_cases, setting):
    with open(sample, "rb") as fh:
        cases = pickle.load(fh)[:n_cases]
    bl.slim_cases(cases)
    opts = dict(SETTINGS[setting], trend_features=True)
    _STATE["envs"] = {b: bl.make_env(cases, b, **opts) for b in BUDGETS}


def _run(env, i, b, first, second=None):
    """Play one episode: `first(env, obs)` acts until decision 1, then `second` if given."""
    obs, _ = env.reset(options=dict(case_index=i, budget=b))
    done, info, obs1 = False, {}, None
    while not done:
        if env.decision_index == 1 and second is not None:
            obs1 = [float(x) for x in obs]
            action = second
        elif env.decision_index == 0 or second is None:
            action = first(env, obs)
        else:
            action = 0
        obs, _, done, _, info = env.step(int(action))
    return float(info["saved_fraction"]), obs1


def _case(i):
    envs = _STATE["envs"]
    env2 = envs[2]
    obs0, _ = env2.reset(options=dict(case_index=i, budget=2))
    out = dict(index=i, case=env2.case.name, fire=bl.fire_of(env2.case.name),
               obs0=[float(x) for x in obs0], rules={})
    for b in BUDGETS:
        out["rules"][str(b)] = [_run(envs[b], i, b, bl.rule_actor(r))[0] for r in bl.RULES]
    downwind = bl.rule_actor("downwind")
    second, obs1 = [], None
    for a in range(9):
        saved, o1 = _run(env2, i, 2, downwind, second=a)
        second.append(saved)
        obs1 = obs1 or o1
    out["second"], out["obs1"] = second, obs1
    return out


def collect(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / ("%s.jsonl" % args.setting)
    done = set()
    if path.exists():
        done = {json.loads(line)["index"] for line in path.read_text(encoding="utf-8").splitlines()}
    todo = [i for i in range(N_CASES) if i not in done]
    with ProcessPoolExecutor(args.workers, initializer=_init,
                             initargs=(args.sample, N_CASES, args.setting)) as pool, \
            open(path, "a", encoding="utf-8") as fh:
        for n, row in enumerate(pool.map(_case, todo), 1):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if n % 20 == 0:
                print("%s: %d/%d" % (args.setting, n + len(done), N_CASES), flush=True)
    print("%s done" % args.setting, flush=True)


def analyse_setting(rows):
    rows = sorted(rows, key=lambda r: r["index"])
    fires = [r["fire"] for r in rows]
    v = {b: np.array([r["rules"][str(b)] for r in rows]) for b in BUDGETS}
    second = np.array([r["second"] for r in rows])
    u1 = sc.impact(v[2].max(axis=1))
    u2a = sc.learnability(np.array([r["obs0"] for r in rows]), v[2], fires)
    u2b = sc.learnability(np.array([r["obs1"] for r in rows]), second, fires)
    u3 = sc.budget_dependence(v[2], v[4], fires)
    best_lo = max([u2a[k]["ci95"][0] for k in ("knn", "ridge") if u2a[k]["passes"]] +
                  [u2b[k]["ci95"][0] for k in ("knn", "ridge") if u2b[k]["passes"]] + [-np.inf])
    return dict(cases=len(rows), fires=len(set(fires)), U1=u1, U2_first_decision=u2a,
                U2_second_decision=u2b, U3_reported=u3,
                rule_means={b: {r: float(v[b][:, k].mean()) for k, r in enumerate(bl.RULES)}
                            for b in BUDGETS},
                passes=bool(u1["passes"] and (u2a["passes"] or u2b["passes"])),
                best_passing_ci_low=float(best_lo))


def analyse(args):
    out = Path(args.out)
    report = {}
    for s in SETTINGS:
        p = out / ("%s.jsonl" % s)
        rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
        if len(rows) == N_CASES:
            report[s] = analyse_setting(rows)
        else:
            report[s] = dict(incomplete=len(rows))
    passing = [s for s in REALISM_ORDER if report[s].get("passes")]
    chosen = max(passing, key=lambda s: (report[s]["best_passing_ci_low"], -REALISM_ORDER.index(s))) \
        if passing else None
    report["chosen"] = chosen
    report["verdict"] = "CHOSEN" if chosen else "NONE"
    text = json.dumps(report, indent=2, default=float)
    (out / "signal-check.json").write_text(text + "\n", encoding="utf-8")
    print(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sample")
    ap.add_argument("--out", required=True)
    ap.add_argument("--setting", choices=sorted(SETTINGS))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--analyse", action="store_true")
    args = ap.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    if args.analyse:
        analyse(args)
        return
    if not args.sample or Path(args.sample).name != "sample-train.pkl" or not args.setting:
        raise SystemExit("--sample <...>/sample-train.pkl and --setting are required")
    collect(args)


if __name__ == "__main__":
    main()
