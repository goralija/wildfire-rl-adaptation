"""TASK-051 descriptive (post hoc): agent and downwind actions on the evaluation fires at B=2, base seeds 0-2.

No training and no new test; ADR-077 stands. Output: <run-3>/eval-actions-B2.json.
"""
import json, pickle, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, "src")
from wildfire_rl import budget_learning as bl
RUN = Path(r"C:/Users/Korisnik/Desktop/wildfire-rl-adaptation/.local/task-051/run-3")
OPTS = dict(crew="dozer", standoff=7, trend_features=True)

def rec(act, store):
    def f(env, obs):
        a = int(act(env, obs)); store.append((int(env.decision_index), a)); return a
    return f

def job(seed):
    import torch; torch.set_num_threads(1)
    cases = pickle.load(open(RUN / "sample-eval.pkl", "rb")); bl.slim_cases(cases)
    env = bl.make_env(cases, 2, **OPTS)
    ck = json.loads((RUN / "jobs" / ("base-%d.json" % seed)).read_text())["checkpoint"]
    model = bl.load_model(ck["path"], ck["sha256"])
    out = []
    for i in range(len(cases)):
        a, w = [], []
        ra = bl.run_policy(env, i, 2, rec(bl.model_actor(model), a))
        rw = bl.run_policy(env, i, 2, rec(bl.rule_actor("downwind"), w))
        out.append(dict(case=ra["case"], seed=seed, agent=a, downwind=w, agent_saved=ra["saved"], downwind_saved=rw["saved"]))
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p:
        rows = [r for part in p.map(job, (0, 1, 2)) for r in part]
    (RUN / "eval-actions-B2.json").write_text(json.dumps(rows))
    print(len(rows))
