"""TASK-051 diagnosis: line cells built by downwind and sector4 on the first 60 train cases (B=2)."""
import pickle, sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from wildfire_rl import budget_learning as bl
S=sys.argv[1]
def job(idx):
    import torch; torch.set_num_threads(1)
    cases=pickle.load(open(S,"rb"))[:60]; bl.slim_cases(cases); env=bl.make_env(cases,2); out=[]
    for i in idx:
        for name in ("downwind","sector4"):
            obs,_=env.reset(options=dict(case_index=i,budget=2)); act=bl.rule_actor(name); done=False
            while not done: obs,r,done,_,info=env.step(act(env,obs))
            out.append(dict(i=i,rule=name,noop=info["noop_damage_cells"],line=int(env.fire.line.sum()),raw=info["raw_saved_cells"],retreats=info["retreats"],saved=info["saved_fraction"]))
    return out
if __name__=="__main__":
    with ProcessPoolExecutor(3) as p: rows=[r for part in p.map(job,[range(k,60,3) for k in range(3)]) for r in part]
    for name in ("downwind","sector4"):
        rr=[r for r in rows if r["rule"]==name]; L=np.array([r["line"] for r in rr]); N=np.array([r["noop"] for r in rr])
        print(name, "line cells mean %.1f median %.0f max %d | zero-line cases %d/60 | noop growth median %.0f | line/growth %.2f%% | retreats mean %.0f | saved mean %.4f"%(L.mean(),np.median(L),L.max(),(L==0).sum(),np.median(N),100*np.median(L/N),np.mean([r["retreats"] for r in rr]),np.mean([r["saved"] for r in rr])))
