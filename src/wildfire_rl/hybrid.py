"""TASK-057 (ADR-078/079): hybrid A, fine-tune B and the new synthetic test sets.

- Hybrid: the first unit (0 h) is sent by the ``downwind`` rule, every later decision
  (12, 24, 36 h) by a learned model. ADR-074 found no learnable advantage at 0 h; the loss
  analysis of ADR-077 found the agent losing mostly by moving that first unit.
- ``FirstDecisionByRule``: a training wrapper whose ``reset`` plays the rule at 0 h, so PPO
  only sees, and gets gradient from, the decisions from 12 h on (option B).
- Test sets T2/T3: the first 187 accepted fires from a fixed, never-used seed, with two
  spread variants each and the TASK-051 growth floor.

No torch here; training goes through ``budget_learning.train``/``train_chunked``.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence, Tuple

import gymnasium as gym
import numpy as np

from . import budget_learning as bl
from . import ca_phase_b as pb
from .budget_response import USED_SALTS, make_large_case, spread_variant


@dataclass(frozen=True)
class TestSetSpec:
    name: str
    start: int  # first fire seed
    stop: int   # exclusive; the next test set starts here
    salt: str


T2 = TestSetSpec("T2", 76000, 77000, "TASK057-test2")
T3 = TestSetSpec("T3", 77000, 78000, "TASK057-test3")
TEST_FIRES = 187
TEST_VARIANTS = (0, 1)
FIRST_RULE = "downwind"

# Every fire-seed range used before TASK-057 (ADR-078 addendum). Test sets refuse all of
# them; ``budget_learning.USED_SEED_RANGES`` (pre-TASK-051 work) is refused as well.
USED_FIRE_SEEDS = (
    ("TASK-051 train", 72000, 72199),
    ("TASK-051 timing pilot", 72990, 72992),
    ("TASK-051 eval (ADR-077 test)", 73000, 73099),
    ("unit tests", 74000, 74099),
    ("kept free (ADR-078 addendum)", 74100, 75999),
)
USED_TEST_SALTS = ("TASK051-train", "TASK051-eval", "TASK051-test")


def _refuse_used(seed: int) -> None:
    if type(seed) is not int or seed < 0:
        raise ValueError("seeds must be non-negative integers")
    if seed >= bl.USED_SEED_FLOOR or any(lo <= seed <= hi for lo, hi in bl.USED_SEED_RANGES):
        raise ValueError("seed %d was used before TASK-051" % seed)
    for name, lo, hi in USED_FIRE_SEEDS:
        if name != "unit tests" and lo <= seed <= hi:
            raise ValueError("seed %d is in the used range %r" % (seed, name))


def check_test_seeds(seeds, spec: TestSetSpec) -> None:
    """A test-set seed must be new and inside its own set's range."""
    for s in seeds:
        s = int(s) if isinstance(s, (int, np.integer)) else s
        _refuse_used(s)
        if any(lo <= s <= hi for _, lo, hi in USED_FIRE_SEEDS):
            raise ValueError("seed %d is not free for a test set" % s)
        if not spec.start <= s < spec.stop:
            raise ValueError("seed %d is outside %s [%d, %d)" % (s, spec.name, spec.start, spec.stop))


def _build_seed(args):
    """One seed: (seed, fire found?, cases that pass the floor, excluded variants)."""
    seed, salt, variants, shape, min_growth, max_attempts = args
    case, meta = make_large_case(seed, shape=shape, min_growth_cells=min_growth,
                                 max_attempts=max_attempts)
    if case is None:
        return seed, False, [], []
    kept, dropped = [], []
    for k in variants:
        v = spread_variant(case, salt, int(k))
        growth = bl.noop_growth(v)
        if growth < min_growth:
            dropped.append(dict(case=v.name, noop_new_cells=growth))
        else:
            kept.append(v)
    bl.release_caches([case])
    return seed, True, kept, dropped


def build_test_set(start: int, stop: int, salt: str, n_fires: int, *, test_set: bool = True,
                   spec: Optional[TestSetSpec] = None, variants: Sequence[int] = TEST_VARIANTS,
                   shape=(256, 256), min_growth: int = bl.MIN_GROWTH_CELLS,
                   max_attempts: int = bl.MAX_ATTEMPTS, pool=None, chunk: int = 24
                   ) -> Tuple[List[pb.LineCase], dict]:
    """The first ``n_fires`` accepted fires from seed ``start`` upwards (ADR-079).

    A fire is accepted when the generator finds a fire with >= ``min_growth`` no-op cells
    within ``max_attempts`` and at least one of its spread variants also reaches the floor
    (the TASK-051 filter; a failing variant is dropped and logged, as before). Seeds are
    taken strictly in order; ``pool`` (``map``-style executor) builds blocks of ``chunk``
    seeds in parallel, and results after the ``n_fires``-th accepted seed are discarded, so
    the set does not depend on the number of workers.
    """
    if salt in USED_SALTS or salt in USED_TEST_SALTS or not salt:
        raise ValueError("salt %r was already used" % salt)
    seeds_all = range(int(start), int(stop))
    if test_set:
        check_test_seeds(seeds_all, spec or _spec_for(start, stop, salt))
    else:
        for s in seeds_all:
            _refuse_used(s)
    cases: List[pb.LineCase] = []
    log = dict(start=int(start), salt=salt, variants=list(variants), min_growth=int(min_growth),
               max_attempts=int(max_attempts), shape=list(shape), accepted_seeds=[],
               excluded_seeds=[], fires_without_variant=[], excluded_variants=[])
    mapper = pool.map if pool is not None else map
    pos = int(start)
    while len(log["accepted_seeds"]) < n_fires:
        if pos >= stop:
            raise ValueError("only %d accepted fires in [%d, %d), %d needed"
                             % (len(log["accepted_seeds"]), start, stop, n_fires))
        block = range(pos, min(pos + int(chunk), int(stop)))
        pos = block.stop
        jobs = [(s, salt, tuple(variants), tuple(shape), int(min_growth), int(max_attempts))
                for s in block]
        for seed, found, kept, dropped in mapper(_build_seed, jobs):
            if len(log["accepted_seeds"]) >= n_fires:
                continue  # built in the same block, after the cut: not part of the set
            log["excluded_variants"] += dropped
            if not found:
                log["excluded_seeds"].append(int(seed))
            elif not kept:
                log["fires_without_variant"].append(dict(seed=int(seed), variants=dropped))
            else:
                log["accepted_seeds"].append(int(seed))
                cases += kept
    log["accepted_fires"] = len(log["accepted_seeds"])
    log["last_seed"] = log["accepted_seeds"][-1]
    log["cases"] = [c.name for c in cases]
    return cases, log


def _spec_for(start, stop, salt):
    for spec in (T2, T3):
        if spec.start == start and spec.stop >= stop and spec.salt == salt:
            return spec
    raise ValueError("no registered test set starts at %d with salt %r" % (start, salt))


def case_fingerprint(case: pb.LineCase) -> str:
    """sha256 over everything that defines a case (name, seed, terrain, start, weather, params)."""
    h = hashlib.sha256()
    h.update(case.name.encode())
    h.update(str(int(case.seed)).encode())
    land = case.landscape
    for arr in (land.fuel, land.elevation, case.scar, case.front):
        a = np.ascontiguousarray(arr)
        h.update(str(a.dtype).encode())
        h.update(str(a.shape).encode())
        h.update(a.tobytes())
    if getattr(land, "ros_noise", None) is not None:
        h.update(np.ascontiguousarray(land.ros_noise).tobytes())
    h.update(repr(tuple(case.weather)).encode())
    h.update(repr(case.params).encode())
    return h.hexdigest()


def set_fingerprint(cases: Sequence[pb.LineCase]) -> str:
    return hashlib.sha256("\n".join(case_fingerprint(c) for c in cases).encode()).hexdigest()


# ---------------------------------------------------------------- policies

def hybrid_actor(model, first_rule: str = FIRST_RULE) -> Callable:
    """The rule decides at 0 h (decision 0); the model decides from 12 h on."""
    rule, agent = bl.rule_actor(first_rule), bl.model_actor(model)

    def act(env, obs):
        return rule(env, obs) if env.decision_index == 0 else agent(env, obs)
    return act


def run_logged(env, case_index: int, budget: int, act) -> dict:
    """``budget_learning.run_policy`` plus the action taken at each decision."""
    actions: List[int] = []

    def logged(e, obs):
        a = int(act(e, obs))
        actions.append(a)
        return a
    row = bl.run_policy(env, case_index, budget, logged)
    row["actions"] = actions
    return row


def evaluate_logged(env, act, budgets: Sequence[int], label: str) -> List[dict]:
    rows = []
    for b in budgets:
        for i in range(len(env.cases)):
            row = run_logged(env, i, b, act)
            row["policy"] = label
            rows.append(row)
    return rows


def budget_one_check(agent_rows, rule_rows, label: str) -> dict:
    """At B=1 the hybrid must equal ``downwind`` wherever the rule dispatched at 0 h.

    With one unit the rule spends it at 0 h, so the model can only choose no-op afterwards.
    Where the rule did not dispatch at 0 h (no legal sector, fire out) the model may act,
    so those cases are counted but not required to be identical.
    """
    ref = {r["case"]: r for r in rule_rows if r["policy"] == FIRST_RULE and r["budget"] == 1}
    required, mismatches, skipped = 0, [], set()
    for r in agent_rows:
        if r["policy"] != label or r["budget"] != 1:
            continue
        d = ref[r["case"]]
        if r["actions"][0] != d["actions"][0]:
            mismatches.append(dict(case=r["case"], seed=r.get("seed"), why="first action"))
            continue
        if d["actions"][0] == 0:
            skipped.add(r["case"])
            continue
        required += 1
        if (r["saved"] != d["saved"] or r["close_calls"] != d["close_calls"]
                or r["units_lost"] != d["units_lost"]):
            mismatches.append(dict(case=r["case"], seed=r.get("seed"), why="outcome"))
    seeds = {r.get("seed") for r in agent_rows if r["policy"] == label and r["budget"] == 1}
    return dict(ok=not mismatches, identical_cases_required=required // max(len(seeds), 1),
                rule_no_dispatch_at_0h=len(skipped), mismatches=mismatches[:20],
                n_mismatches=len(mismatches))


# ---------------------------------------------------------------- training

class FirstDecisionByRule(gym.Wrapper):
    """``reset`` plays the rule's 0 h decision and returns the 12 h observation (option B).

    PPO then makes decisions 1-3 only, with the same 82-value observation and masks. The
    rule's reward (``first_reward``) is not given to PPO: with gamma = 1 it is a constant
    of the episode that the later decisions cannot change. The episode cannot end at the
    first step (the env always has four decisions), so ``reset`` never returns a terminal
    state; after an early fire-out the masks allow only no-op, as in the base training.
    """

    def __init__(self, env, first_rule: str = FIRST_RULE):
        super().__init__(env)
        self._rule = bl.rule_actor(first_rule)
        self.first_reward = 0.0

    def reset(self, *, seed=None, options=None):
        obs, _ = self.env.reset(seed=seed, options=options)
        obs, reward, done, truncated, info = self.env.step(self._rule(self.env.unwrapped, obs))
        if done or truncated:
            raise AssertionError("an episode cannot end at the first decision")
        self.first_reward = float(reward)
        return obs, info

    def action_masks(self) -> np.ndarray:
        return self.env.unwrapped.action_masks()

    @property
    def cases(self):
        return self.env.unwrapped.cases


# -------------------------------------------------------------- statistics

def sign_test(diffs) -> float:
    """Two-sided exact sign test on the number of positive differences (zeros dropped)."""
    d = np.asarray(diffs, dtype=float)
    pos, neg = int((d > 1e-12).sum()), int((d < -1e-12).sum())
    n = pos + neg
    if n == 0:
        return 1.0
    k = min(pos, neg)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2.0 ** n
    return float(min(1.0, 2.0 * tail))
