"""TASK-053: does the budget change the outcome on the ADR-065 platform? (ADR-067)

Opt-in research module, no learning. It reuses the frozen phase-B runner
(``ca_phase_b.run_episode``) unchanged and adds:

* sequence policies: shift i goes to sector ``seq[i]`` (waiting while that sector
  is illegal), so a plan may use different sectors in different shifts;
* per-case oracles: B=1 over 8 sectors and ``downwind``; B=2 over all 64 ordered
  sector pairs and ``downwind``; B=4 over the 8 fixed sectors, ``downwind`` and a
  greedy extension of the best B=2 pair (third and fourth shift chosen one at a
  time; "stop" is allowed because unused budget equals the shorter budget);
* a cross-seed score: the plan chosen on the case's spread seed is replayed on a
  second, deterministic spread seed of the same case. The in-sample maximum over
  more candidates is biased upwards by spread luck; the cross-seed score is not,
  and it measures a plan that carries over to another realisation of the fire.

Damage is the phase-B metric: unweighted charged saved fraction against the same-seed
no-op at 60 h.
"""
from __future__ import annotations

import hashlib
import itertools
import time
from dataclasses import replace
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np

from . import ca_phase_b as pb

VERSION = "budget-response-v1"
SECTORS = tuple(range(8))
BUDGETS = (1, 2, 4)


# ---------------------------------------------------------------------- policies

def sequence_policy(sequence: Sequence[int]) -> Callable[[pb.PolicyView], Optional[int]]:
    """Fresh stateful policy: shift i in sector ``sequence[i]``; waits while it is illegal."""
    seq = tuple(int(k) for k in sequence)
    state = {"next": 0}

    def policy(view: pb.PolicyView) -> Optional[int]:
        i = state["next"]
        if i >= len(seq) or not view.legal[seq[i]]:
            return None
        state["next"] = i + 1
        return seq[i]

    return policy


def plan_policy(plan: dict) -> Callable[[pb.PolicyView], Optional[int]]:
    """Replay a chosen plan; ``shifts`` caps a policy plan so a B=1 choice stays one shift."""
    if plan["type"] == "sequence":
        return sequence_policy(plan["sectors"])
    if plan["type"] != "policy":
        raise ValueError("unknown plan %r" % (plan,))
    inner = pb.make_policy(plan["name"])
    cap = plan.get("shifts")
    if cap is None:
        return inner
    state = {"used": 0}

    def policy(view: pb.PolicyView) -> Optional[int]:
        if state["used"] >= cap:
            return None
        sector = inner(view)
        if sector is not None:
            state["used"] += 1
        return sector

    return policy


# ------------------------------------------------------------------------- cases

# Seed salts already spent on analysed outcomes: phase B and TASK-053 (``with_other_seed``)
# and the TASK-040 common-line replicates. A new experiment must declare its own salt.
USED_SALTS = ("TASK048-alt", "TASK040")


def spread_variant(case: pb.LineCase, salt: str, index: int) -> pb.LineCase:
    """The same fire with another deterministic spread seed (added in review, 2026-12-07).

    Terrain, start, forcing and spread parameters stay identical; only the CA random
    numbers change. ``salt`` names the experiment (for example ``"TASK051-train"``), so
    training and evaluation seeds of different experiments never coincide with seeds
    already analysed. The name gets ``@salt:index`` so reports keep variants apart.
    """
    if not salt or ":" in salt or "@" in salt or salt in USED_SALTS:
        raise ValueError("salt must be a new, non-empty name without ':' or '@'")
    if type(index) is not int or index < 0:
        raise ValueError("index must be a non-negative integer")
    digest = hashlib.sha256(("%s:%s:%d" % (salt, case.name, index)).encode()).digest()
    return replace(case, name="%s@%s:%d" % (case.name, salt, index),
                   seed=int.from_bytes(digest[:8], "big") % (2 ** 31))


def make_large_case(seed: int, shape=(256, 256), min_growth_cells: int = 500,
                    max_attempts: int = 16, wind_adjustment: float = pb.ALIGNED_WIND_ADJUSTMENT):
    """Native generator with a no-op growth floor; a seed that never reaches it is excluded."""
    try:
        case = pb.make_synthetic_case(int(seed), shape=tuple(shape), wind_adjustment=wind_adjustment,
                                      min_growth_cells=int(min_growth_cells),
                                      max_attempts=int(max_attempts))
    except ValueError as exc:
        return None, {"seed": int(seed), "excluded": str(exc)}
    noop = pb.noop_final(case)
    prior = case.scar | case.front
    burned = noop.ever_burned
    edge = bool(burned[0].any() or burned[-1].any() or burned[:, 0].any() or burned[:, -1].any())
    return case, {"seed": int(seed), "case": case.name,
                  "noop_new_cells": int((burned & ~prior).sum()), "noop_edge": edge}


# ----------------------------------------------------------------------- oracles

def _best(values: Dict[str, Optional[float]]):
    """Deterministic argmax (first key in insertion order on ties); None values skipped."""
    best_key, best_value = None, None
    for key, value in values.items():
        if value is not None and (best_value is None or value > best_value):
            best_key, best_value = key, value
    return best_key, best_value


def evaluate_case(case: pb.LineCase, mode: str) -> dict:
    started = time.perf_counter()
    noop = pb.noop_final(case)
    episodes = [0]

    def run(policy, budget, target=case, reference=noop):
        episodes[0] += 1
        return pb.run_episode(target, mode, policy, int(budget), noop=reference)["charged_saved_fraction"]

    plans: Dict[str, Dict[str, dict]] = {"1": {}, "2": {}, "4": {}}
    b1: Dict[str, Optional[float]] = {}
    for k in SECTORS:
        name = "sector%d" % k
        b1[name] = run(pb.make_policy(name), 1)
        plans["1"][name] = {"type": "policy", "name": name, "shifts": 1}
    b1["downwind"] = run(pb.make_policy("downwind"), 1)
    plans["1"]["downwind"] = {"type": "policy", "name": "downwind", "shifts": 1}

    b2: Dict[str, Optional[float]] = {}
    for i, j in itertools.product(SECTORS, SECTORS):
        key = "%d,%d" % (i, j)
        b2[key] = run(sequence_policy((i, j)), 2)
        plans["2"][key] = {"type": "sequence", "sectors": [i, j]}
    b2["downwind"] = run(pb.make_policy("downwind"), 2)
    plans["2"]["downwind"] = {"type": "policy", "name": "downwind", "shifts": 2}

    b4: Dict[str, Optional[float]] = {}
    for k in SECTORS:
        name = "sector%d" % k
        b4[name] = run(pb.make_policy(name), 4)
        plans["4"][name] = {"type": "policy", "name": name, "shifts": 4}
    b4["downwind"] = run(pb.make_policy("downwind"), 4)
    plans["4"]["downwind"] = {"type": "policy", "name": "downwind", "shifts": 4}

    # Greedy extension of the best ordered pair (downwind excluded: it is not a sequence).
    pair_key, pair_value = _best({k: v for k, v in b2.items() if k != "downwind"})
    prefix = list(plans["2"][pair_key]["sectors"]) if pair_key else []
    value = pair_value
    greedy_steps: List[Dict[str, Optional[float]]] = []
    for budget in (3, 4):
        if not prefix or value is None:
            break
        step = {"stop": value}
        for k in SECTORS:
            step[str(k)] = run(sequence_policy(prefix + [k]), budget)
        greedy_steps.append(step)
        choice, best_value = _best(step)
        if choice == "stop":
            break
        prefix, value = prefix + [int(choice)], best_value
    if prefix:
        key = "greedy:" + ",".join(str(k) for k in prefix)
        b4[key] = value
        plans["4"][key] = {"type": "sequence", "sectors": list(prefix)}

    oracle, chosen = {}, {}
    for b, table in (("1", b1), ("2", b2), ("4", b4)):
        key, best = _best(table)
        oracle[b], chosen[b] = best, plans[b][key] if key else None
    # Unused budget equals the shorter budget, so B=4 may always play the B=2 choice.
    if oracle["2"] is not None and (oracle["4"] is None or oracle["2"] > oracle["4"]):
        oracle["4"], chosen["4"] = oracle["2"], chosen["2"]
    if oracle["1"] is not None and (oracle["2"] is None or oracle["1"] > oracle["2"]):
        oracle["2"], chosen["2"] = oracle["1"], chosen["1"]
        if oracle["2"] > oracle["4"]:
            oracle["4"], chosen["4"] = oracle["2"], chosen["2"]

    alt = pb.with_other_seed(case)
    alt_noop = pb.noop_final(alt)
    alt_new = int((alt_noop.ever_burned & ~(alt.scar | alt.front)).sum())
    cross = {b: (run(plan_policy(chosen[b]), int(b), target=alt, reference=alt_noop)
                 if chosen[b] is not None else None) for b in ("1", "2", "4")}
    best_pair = plans["2"][pair_key]["sectors"] if pair_key else None
    return dict(case=case.name, mode=mode, version=VERSION,
                noop_new_cells=int((noop.ever_burned & ~(case.scar | case.front)).sum()),
                alt_seed=int(alt.seed), alt_noop_new_cells=alt_new,
                b1=b1, b2=b2, b4=b4, greedy_steps=greedy_steps,
                greedy_b4_plan=list(prefix), best_pair=best_pair,
                best_pair_switches=bool(best_pair and best_pair[0] != best_pair[1]),
                oracle=oracle, chosen_plan=chosen, cross_seed=cross,
                episodes=episodes[0], seconds=time.perf_counter() - started)


# ---------------------------------------------------------------------- analysis

def responds_to_budget(diffs, min_effect: float = 0.02, n: int = 10_000, seed: int = 0) -> dict:
    values = [float(v) for v in diffs if v is not None]
    if not values:
        return dict(responds=False, mean=None, ci95=[None, None], n=0)
    lo, hi = pb.bootstrap_mean_ci(values, n=n, seed=seed)
    mean = float(np.mean(values))
    return dict(responds=bool(lo > 0 and mean >= min_effect), mean=mean, ci95=[lo, hi], n=len(values))


def decide(results: Dict[str, dict]) -> dict:
    """Pre-registered order (ADR-067): timed first, dispatch only if timed does not respond."""
    if results["timed"]["responds"]:
        return {"choice": "timed", "reason": "timed responds to budget; TASK-051 stays on timed"}
    if "dispatch" not in results:
        return {"choice": "run dispatch", "reason": "timed does not respond; run the dispatch stage"}
    if results["dispatch"]["responds"]:
        return {"choice": "propose dispatch",
                "reason": "only dispatch responds; propose it to the team in a new ADR"}
    return {"choice": "none", "reason": "neither variant responds; record the negative result"}


def _diff(rows, key, a, b):
    out = []
    for r in rows:
        x, y = r[key].get(a), r[key].get(b)
        out.append(None if x is None or y is None else x - y)
    return out


def summarize(rows: List[dict], min_effect: float = 0.02) -> dict:
    """Per-mode metrics from ``evaluate_case`` rows of one mode."""
    r1 = _diff(rows, "cross_seed", "4", "1")
    r2 = _diff(rows, "cross_seed", "2", "1")
    in_r1 = _diff(rows, "oracle", "4", "1")
    down = [None if r["b4"]["downwind"] is None or r["b1"]["downwind"] is None
            else r["b4"]["downwind"] - r["b1"]["downwind"] for r in rows]
    fixed4 = np.array([[r["b4"]["sector%d" % k] for k in SECTORS] for r in rows], dtype=float)
    oracle4 = np.array([r["oracle"]["4"] for r in rows], dtype=float)
    primary = responds_to_budget(r1, min_effect=min_effect)

    def mean(values):
        values = [v for v in values if v is not None]
        return float(np.mean(values)) if values else None

    return dict(
        cases=len(rows),
        primary_R1_cross_seed_b4_minus_b1=primary,
        R2_cross_seed_b2_minus_b1=dict(mean=mean(r2), ci95=list(pb.bootstrap_mean_ci(
            [v for v in r2 if v is not None]))),
        in_sample_oracle_b4_minus_b1=dict(mean=mean(in_r1), ci95=list(pb.bootstrap_mean_ci(
            [v for v in in_r1 if v is not None]))),
        downwind_b4_minus_b1=dict(mean=mean(down), ci95=list(pb.bootstrap_mean_ci(
            [v for v in down if v is not None]))),
        oracle_mean={b: mean([r["oracle"][b] for r in rows]) for b in ("1", "2", "4")},
        cross_seed_mean={b: mean([r["cross_seed"][b] for r in rows]) for b in ("1", "2", "4")},
        headroom_b4=float(np.nanmean(oracle4) - np.nanmax(np.nanmean(fixed4, axis=0))),
        best_pair_switch_share=float(np.mean([r["best_pair_switches"] for r in rows])),
        greedy_plan_length={str(n): int(sum(len(r["greedy_b4_plan"]) == n for r in rows))
                            for n in (2, 3, 4)},
        seconds_per_case_median=float(np.median([r["seconds"] for r in rows])),
        episodes=int(sum(r["episodes"] for r in rows)),
    )
