"""TASK-051 learner tuning (ADR-073): train the three candidates, TRAIN fires only.

Each candidate trains one MaskablePPO from scratch (learner seed TUNE_SEED, 20,000 decisions,
B=2) on the frozen train split. The choice is then made by
``task051_learncheck.py --select`` on train cases 60-119 (the learnability check uses 0-59).

  python scripts/task051_tune.py --sample <run-1>/sample-train.pkl --out <tune-dir> --workers 3
"""
import argparse
import json
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wildfire_rl import budget_learning as bl  # noqa: E402

DECISIONS = 20_000  # same as the frozen base_decisions


def _job(args):
    name, sample, out, decisions = args
    try:
        import torch
        torch.set_num_threads(1)
    except ImportError:
        pass
    with open(sample, "rb") as fh:
        cases = pickle.load(fh)
    bl.slim_cases(cases)
    label = "base-%s" % name
    ckpt = Path(out) / "checkpoints" / ("%s.zip" % label)
    if ckpt.exists():
        ckpt.unlink()  # left by an unfinished job
    started = time.time()
    model = bl.train(bl.make_env(cases, bl.BASE_BUDGET), decisions, seed=bl.TUNE_SEED,
                     settings=bl.TUNE_CANDIDATES[name], log_dir=Path(out) / "logs" / label)
    rec = dict(checkpoint=bl.save_model(model, ckpt), settings=bl.TUNE_CANDIDATES[name],
               seed=bl.TUNE_SEED, decisions=decisions, seconds=time.time() - started)
    (Path(out) / "jobs" / ("%s.json" % label)).write_text(json.dumps(rec) + "\n", encoding="utf-8")
    return label, rec["seconds"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sample", required=True, help="the frozen run's sample-train.pkl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--decisions", type=int, default=DECISIONS)
    args = ap.parse_args(argv)
    if args.workers > 3:
        raise SystemExit("at most 3 workers plus the coordinator")
    if Path(args.sample).name != "sample-train.pkl":
        raise SystemExit("tuning reads only the train split (sample-train.pkl)")
    out = Path(args.out)
    (out / "jobs").mkdir(parents=True, exist_ok=True)
    todo = [n for n in sorted(bl.TUNE_CANDIDATES) if not (out / "jobs" / ("base-%s.json" % n)).exists()]
    jobs = [(n, args.sample, str(out), args.decisions) for n in todo]
    with ProcessPoolExecutor(args.workers) as pool:
        for label, seconds in pool.map(_job, jobs):
            print("%s done in %.0f s" % (label, seconds), flush=True)


if __name__ == "__main__":
    main()
