"""Analysis of task051_diagnose.py output (TRAIN fires only): why PPO does not beat random.

  python scripts/task051_diagnose_analysis.py <dir>/cases.jsonl [--out report.json]
"""
import argparse
import json
from collections import Counter, defaultdict

import numpy as np

RULES = ["sector%d" % k for k in range(8)] + ["downwind"]
MODELS = ["K1", "K2", "K3", "frozen0", "frozen1", "frozen2"]


def boot_ci(d, n=10_000, seed=0):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    means = d[rng.integers(len(d), size=(n, len(d)))].mean(axis=1)
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def fire_cluster_ci(values, fires, n=10_000, seed=0):
    """CI of the mean, resampling fires (variants of one fire are not independent)."""
    by = defaultdict(list)
    for v, f in zip(values, fires):
        by[f].append(v)
    groups = [np.asarray(g) for g in by.values()]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pick = rng.integers(len(groups), size=len(groups))
        out.append(np.concatenate([groups[i] for i in pick]).mean())
    return float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    cases = [json.loads(line) for line in open(args.path, encoding="utf-8")]
    cases.sort(key=lambda c: c["index"])
    rep = dict(cases=len(cases), fires=len({c["fire"] for c in cases}))
    fires = [c["fire"] for c in cases]

    def saved(c, key):
        return c["episodes"][key]["saved"]

    rule = np.array([[saved(c, "rule:" + r) for r in RULES] for c in cases])  # cases x 9
    rand = np.array([[saved(c, "random:%d" % k) for k in range(3)] for c in cases])
    det = {m: np.array([saved(c, "det:" + m) for c in cases]) for m in MODELS}
    sto = {m: np.array([np.mean([saved(c, "sto:%s:%d" % (m, s)) for s in range(2)]) for c in cases])
           for m in MODELS}

    # ---- 1. how much does the choice matter at all?
    best = rule.max(axis=1)
    spread = rule.max(axis=1) - rule.min(axis=1)
    rep["choice_matters"] = dict(
        mean_saved_per_rule={r: float(rule[:, i].mean()) for i, r in enumerate(RULES)},
        median_saved_all_rule_case_pairs=float(np.median(rule)),
        share_pairs_below_0_5pct=float((rule < 0.005).mean()),
        share_pairs_negative=float((rule < 0).mean()),
        share_cases_best_rule_below_1pct=float((best < 0.01).mean()),
        mean_best_rule_per_case=float(best.mean()),
        median_best_rule_per_case=float(np.median(best)),
        mean_spread_best_minus_worst=float(spread.mean()),
        median_spread_best_minus_worst=float(np.median(spread)),
        top10pct_cases_share_of_total_best=float(np.sort(best)[::-1][:max(1, len(best) // 10)].sum() / best.sum()),
    )
    # ---- 2. crews: retreats and dispatches per rule
    rep["crews"] = {r: dict(
        mean_retreats=float(np.mean([c["episodes"]["rule:" + r]["retreats"] for c in cases])),
        mean_lines=float(np.mean([c["episodes"]["rule:" + r]["lines"] for c in cases])),
        close_calls=float(np.mean([c["episodes"]["rule:" + r]["close_calls"] for c in cases])))
        for r in RULES}
    # ---- 3. timing of downwind
    tags = ["d01", "d02", "d12", "d23", "d0", "d1"]
    rep["downwind_timing"] = {t: float(np.mean([saved(c, "downwind@" + t) for c in cases])) for t in tags}
    # ---- 4. same fire, different spread variant: identical first observation?
    by_fire = defaultdict(list)
    for i, c in enumerate(cases):
        by_fire[c["fire"]].append(i)
    multi = {f: ix for f, ix in by_fire.items() if len(ix) >= 2}
    same_obs = [all(np.allclose(cases[ix[0]]["obs0"], cases[j]["obs0"]) for j in ix[1:]) for ix in multi.values()]
    agree, corr = [], []
    for ix in multi.values():
        bests = [int(np.argmax(rule[j])) for j in ix]
        agree.append(Counter(bests).most_common(1)[0][1] / len(bests))
        for p in range(len(ix)):
            for q in range(p + 1, len(ix)):
                a, b = rule[ix[p]], rule[ix[q]]
                if a.std() > 0 and b.std() > 0:
                    corr.append(float(np.corrcoef(a, b)[0, 1]))
    # value of knowing the variant: per-variant oracle vs per-fire best fixed (same rule on all variants)
    per_variant_oracle = float(np.mean([rule[j].max() for ix in multi.values() for j in ix]))
    per_fire_best = float(np.mean([rule[ix].mean(axis=0).max() for ix in multi.values()]))
    rep["spread_variants"] = dict(
        fires_with_2plus_variants=len(multi), share_identical_first_observation=float(np.mean(same_obs)),
        share_variants_agreeing_on_best_rule=float(np.mean(agree)),
        mean_rank_correlation_between_variants=float(np.mean(corr)) if corr else None,
        oracle_knowing_the_variant=per_variant_oracle,
        best_fixed_per_fire_over_its_variants_in_sample=per_fire_best,
        best_single_rule_for_all=float(rule.mean(axis=0).max()))
    # ---- 5. split halves: does the best rule transfer between fire halves?
    fl = sorted(by_fire)
    h1 = [i for f in fl[0::2] for i in by_fire[f]]
    h2 = [i for f in fl[1::2] for i in by_fire[f]]
    b1, b2 = int(np.argmax(rule[h1].mean(0))), int(np.argmax(rule[h2].mean(0)))
    rep["rule_transfer_between_fire_halves"] = dict(
        best_on_half1=RULES[b1], its_value_on_half2=float(rule[h2, b1].mean()),
        best_on_half2=RULES[b2], best_value_on_half2=float(rule[h2, b2].mean()),
        downwind_half2=float(rule[h2, 8].mean()))
    # ---- 6. agents vs random, paired with fire-cluster CI
    rmean = rand.mean(axis=1)
    rep["random"] = dict(mean=float(rmean.mean()), per_seed=[float(x) for x in rand.mean(axis=0)])
    rep["agents"] = {}
    for m in MODELS:
        d = det[m] - rmean
        s = sto[m] - rmean
        acts = Counter()
        dispatch_decisions = Counter()
        for c in cases:
            for st in c["episodes"]["det:" + m]["actions"]:
                if st["action"]:
                    acts["sector%d" % (st["action"] - 1)] += 1
                    dispatch_decisions[st["decision"]] += 1
        p = np.array([c["models"][m]["first_probs"] for c in cases])
        rep["agents"][m] = dict(
            det_saved=float(det[m].mean()), sto_saved=float(sto[m].mean()),
            det_minus_random=float(d.mean()), det_minus_random_ci95_fire=fire_cluster_ci(d, fires),
            sto_minus_random=float(s.mean()), sto_minus_random_ci95_fire=fire_cluster_ci(s, fires),
            det_minus_downwind=float((det[m] - rule[:, 8]).mean()),
            det_minus_downwind_ci95_fire=fire_cluster_ci(det[m] - rule[:, 8], fires),
            distinct_first_actions=len({int(np.argmax(x)) for x in p}),
            first_action_noop_prob=float(p[:, 0].mean()), max_first_prob=float(p.max(axis=1).mean()),
            dispatched_sectors=dict(acts), dispatch_decision_hist=dict(dispatch_decisions),
            share_cases_det_equals_some_rule=float(np.mean([any(abs(det[m][i] - rule[i, k]) < 1e-12 for k in range(9))
                                                           for i in range(len(cases))])))
    # ---- 7. first observation: how informative is it (leave-fire-out kNN on rule values)
    X = np.array([c["obs0"] for c in cases])
    const = int((X.std(axis=0) < 1e-9).sum())
    Xs = (X - X.mean(0)) / np.where(X.std(0) > 1e-9, X.std(0), 1.0)
    picks = []
    for i in range(len(cases)):
        others = [j for j in range(len(cases)) if fires[j] != fires[i]]
        dist = np.linalg.norm(Xs[others] - Xs[i], axis=1)
        nn = [others[j] for j in np.argsort(dist)[:10]]
        legal = np.array(cases[i]["legal0"][1:] + [True])  # sectors + downwind always allowed
        est = np.where(legal, rule[nn].mean(axis=0), -np.inf)
        picks.append(rule[i, int(np.argmax(est))])
    rep["observation"] = dict(constant_features=const, features=X.shape[1],
                              knn_leave_fire_out_saved=float(np.mean(picks)),
                              knn_minus_downwind_ci95_fire=fire_cluster_ci(np.array(picks) - rule[:, 8], fires),
                              knn_minus_random=float(np.mean(picks) - rmean.mean()))
    txt = json.dumps(rep, indent=2)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
