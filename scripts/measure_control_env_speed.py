"""Review 2026-12-07: rough wall-clock speed of TimedLineEnv / DispatchLineEnv on TASK-053-size fires.

Usage (from the repository root): python scripts/measure_control_env_speed.py timed|dispatch
(only the environment present on the branch can be measured)
Random legal actions, 3 large cases (seeds 71000, 71001, 71003), B in {1, 2, 4}, 3 episodes per case and budget.
Cold = first episode of a case (includes the cached no-op reference); warm = later episodes.
"""
import json, os, platform, sys, time
from pathlib import Path
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(n, "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np  # noqa: E402
from wildfire_rl.budget_response import make_large_case  # noqa: E402

kind = sys.argv[1]
if kind == "timed":
    from wildfire_rl.timed_control import TimedLineEnv as Env
else:
    from wildfire_rl.dispatch_control import DispatchLineEnv as Env

cases = []
for seed in (71000, 71001, 71003):
    case, meta = make_large_case(seed, max_attempts=32)
    assert case is not None, meta
    cases.append(case)
env = Env(cases, budgets=(1, 2, 4))
rng = np.random.default_rng(0)
cold, warm, decisions = [], [], 0
for i in range(len(cases)):
    for rep, budget in enumerate((1, 2, 4, 1, 2, 4, 1, 2, 4)):
        t = time.perf_counter()
        env.reset(options=dict(case_index=i, budget=budget))
        done = False
        while not done:
            legal = np.flatnonzero(env.action_masks())
            _, _, term, trunc, _ = env.step(int(rng.choice(legal)))
            decisions += 1
            done = term or trunc
        (cold if rep == 0 else warm).append(time.perf_counter() - t)
episodes = len(cold) + len(warm)
total = sum(cold) + sum(warm)
per_dec = total / decisions
print(json.dumps(dict(env=kind, cases=[c.name for c in cases], episodes=episodes, decisions=decisions,
                      cold_episode_s=round(float(np.mean(cold)), 2),
                      warm_episode_s=round(float(np.mean(warm)), 2),
                      seconds_per_decision=round(per_dec, 3),
                      cpu_hours_100k_decisions=round(per_dec * 1e5 / 3600, 1),
                      cpu_hours_1m_decisions=round(per_dec * 1e6 / 3600, 1),
                      platform=platform.platform(), processor=platform.processor(),
                      python=platform.python_version())))
