"""TASK-007 (ADR-081): a priority zone on the synthetic dispatch platform (RQ-002 / H2).

- The zone is a **value mask** on existing fuel: fuel and spread are unchanged, so the
  no-op fire is identical with or without a zone. It is drawn deterministically from the
  case and a salt, inside the no-op growth (30-70% of its reach from the initial fire), in a
  sector chosen uniformly among the sectors that have candidates, so it is not always
  downwind.
- ``PriorityLineEnv`` is ``DispatchLineEnv`` (unchanged, inherited) plus a weighted reward
  (weight ``w`` inside the zone, 1 elsewhere) and, optionally, 10 zone features
  (``dispatch-line-v3p``: 82 + 10 values). With ``w = 1`` and no zone features it is bit
  for bit the old environment (tested).
- ``widen_model`` copies a v3 model into the 92-input shape with zero weights on the new
  inputs, so the widened policy starts exactly as v3 (tested).
- ``toward_zone_actor``: the scripted comparison rule.

No torch at import; ``widen_model`` imports it lazily.
"""
from __future__ import annotations

import hashlib
import math
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import distance_transform_edt

from . import budget_learning as bl
from . import ca_phase_b as pb
from . import hybrid as hy
from .budget_response import USED_SALTS, make_large_case, spread_variant
from .dispatch_control import (INVALID_ACTION_COST, OBS_BOUND, WINDOW_END_HOURS,
                               DispatchLineEnv, _unit)

CONTRACT_VERSION = "dispatch-line-v3p"
ZONE_RADIUS = 8
MIN_ZONE_NOOP = 20
MAX_ZONE_TRIES = 16
ZONE_BAND = (0.3, 0.7)
PRIORITY_WEIGHT = 10
ZONE_FEATURES = 10
DISTANCE_SCALE = 256.0  # log1p(distance) / log1p(256)
TEST_ZONE_SALT = "TASK007-zone"
TRAIN_ZONE_SALT = "TASK007-zone-train"
TOWARD_ZONE = "toward_zone"


# ------------------------------------------------------------------ zone

def _rng(salt: str, name: str) -> np.random.Generator:
    digest = hashlib.sha256(("%s|%s" % (salt, name)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def _sector_of(dr: np.ndarray, dc: np.ndarray) -> np.ndarray:
    """Index of the sector direction with the largest projection (ties: lowest index)."""
    units = np.array([_unit(s) for s in range(8)])  # (ux east, uy south)
    proj = np.outer(dc, units[:, 0]) + np.outer(dr, units[:, 1])
    return np.argmax(proj, axis=1)


def build_zone(case: pb.LineCase, salt: str, *, radius: int = ZONE_RADIUS,
               min_zone_noop: int = MIN_ZONE_NOOP, tries: int = MAX_ZONE_TRIES
               ) -> Tuple[Optional[np.ndarray], dict]:
    """The priority zone of one case (ADR-081 point 1), or None with the reason."""
    prior = case.scar | case.front
    noop_new = pb.noop_final(case).ever_burned & ~prior
    meta = dict(case=case.name, salt=salt, tries=0)
    if not noop_new.any() or not prior.any():
        meta["excluded"] = "no no-op growth"
        return None, meta
    dist = distance_transform_edt(~prior)
    reach = float(dist[noop_new].max())
    lo, hi = ZONE_BAND
    cand = noop_new & (dist >= lo * reach) & (dist <= hi * reach)
    cells = np.argwhere(cand)
    if not len(cells):
        meta["excluded"] = "no candidate cells"
        return None, meta
    cr, cc = np.argwhere(prior).mean(axis=0)
    sectors = _sector_of(cells[:, 0] - cr, cells[:, 1] - cc)
    available = sorted(set(int(s) for s in sectors))
    rng = _rng(salt, case.name)
    rows, cols = np.indices(prior.shape)
    burnable = case.landscape.burnable
    for k in range(int(tries)):
        sector = available[int(rng.integers(len(available)))]
        pool = cells[sectors == sector]
        r, c = (int(v) for v in pool[int(rng.integers(len(pool)))])
        zone = (np.hypot(rows - r, cols - c) <= radius) & burnable & ~prior
        hit = int((zone & noop_new).sum())
        meta.update(tries=k + 1)
        if hit >= min_zone_noop:
            meta.update(centre=(r, c), sector=sector, zone_cells=int(zone.sum()),
                        zone_noop_cells=hit)
            return zone, meta
    meta["excluded"] = "zone below %d no-op cells after %d tries" % (min_zone_noop, tries)
    return None, meta


def _build_seed_with_zones(args):
    seed, salt, variants, shape, min_growth, max_attempts, zone_salt, zone = args
    case, _ = make_large_case(seed, shape=shape, min_growth_cells=min_growth,
                              max_attempts=max_attempts)
    if case is None:
        return seed, False, [], {}, [], {}
    kept, zones, dropped, metas = [], {}, [], {}
    for k in variants:
        v = spread_variant(case, salt, int(k))
        growth = bl.noop_growth(v)
        if growth < min_growth:
            dropped.append(dict(case=v.name, noop_new_cells=growth))
            continue
        z, meta = build_zone(v, zone_salt, **zone)
        bl.release_caches([v])
        if z is None:
            dropped.append(dict(case=v.name, noop_new_cells=growth, zone=meta["excluded"]))
            continue
        kept.append(v)
        zones[v.name] = z
        metas[v.name] = meta
    bl.release_caches([case])
    return seed, True, kept, zones, dropped, metas


def build_zone_test_set(start: int, stop: int, salt: str, n_fires: int, *, test_set: bool = True,
                        spec: Optional[hy.TestSetSpec] = None, variants=hy.TEST_VARIANTS,
                        shape=(256, 256), min_growth: int = bl.MIN_GROWTH_CELLS,
                        max_attempts: int = bl.MAX_ATTEMPTS, zone_salt: str = TEST_ZONE_SALT,
                        zone: Optional[dict] = None, pool=None, chunk: int = 24):
    """``hybrid.build_test_set`` with the zone rule added to the variant filter (ADR-081).

    A variant is kept if it reaches the growth floor **and** gets a zone; a fire is accepted
    if at least one variant is kept. The first ``n_fires`` accepted fires in seed order;
    independent of the number of workers. Returns (cases, zones by case name, log).
    """
    if salt in USED_SALTS or salt in hy.USED_TEST_SALTS or salt == hy.T2.salt or not salt:
        raise ValueError("salt %r was already used" % salt)
    seeds_all = range(int(start), int(stop))
    if test_set:
        hy.check_test_seeds(seeds_all, spec or hy._spec_for(start, stop, salt))
    else:
        for s in seeds_all:
            hy._refuse_used(s)
    zone = dict(zone or {})
    cases: List[pb.LineCase] = []
    zones: Dict[str, np.ndarray] = {}
    log = dict(start=int(start), salt=salt, zone_salt=zone_salt, zone=zone, variants=list(variants),
               min_growth=int(min_growth), max_attempts=int(max_attempts), shape=list(shape),
               accepted_seeds=[], excluded_seeds=[], fires_without_variant=[],
               excluded_variants=[], zones={})
    mapper = pool.map if pool is not None else map
    pos = int(start)
    while len(log["accepted_seeds"]) < n_fires:
        if pos >= stop:
            raise ValueError("only %d accepted fires in [%d, %d), %d needed"
                             % (len(log["accepted_seeds"]), start, stop, n_fires))
        block = range(pos, min(pos + int(chunk), int(stop)))
        pos = block.stop
        jobs = [(s, salt, tuple(variants), tuple(shape), int(min_growth), int(max_attempts),
                 zone_salt, zone) for s in block]
        for seed, found, kept, zs, dropped, metas in mapper(_build_seed_with_zones, jobs):
            if len(log["accepted_seeds"]) >= n_fires:
                continue
            log["excluded_variants"] += dropped
            if not found:
                log["excluded_seeds"].append(int(seed))
            elif not kept:
                log["fires_without_variant"].append(dict(seed=int(seed), variants=dropped))
            else:
                log["accepted_seeds"].append(int(seed))
                cases += kept
                zones.update(zs)
                log["zones"].update(metas)
    log["accepted_fires"] = len(log["accepted_seeds"])
    log["last_seed"] = log["accepted_seeds"][-1]
    log["cases"] = [c.name for c in cases]
    return cases, zones, log


def _train_zone(args):
    case, salt, zone = args
    z, meta = build_zone(case, salt, **zone)
    bl.release_caches([case])
    return case.name, z, meta


def build_train_zones(cases: Sequence[pb.LineCase], salt: str = TRAIN_ZONE_SALT, *,
                      zone: Optional[dict] = None, pool=None):
    """Zones for the frozen TRAIN sample; a case without a zone is excluded and logged."""
    zone = dict(zone or {})
    mapper = pool.map if pool is not None else map
    zones, log = {}, dict(salt=salt, zone=zone, zones={}, excluded={})
    for name, z, meta in mapper(_train_zone, [(c, salt, zone) for c in cases]):
        if z is None:
            log["excluded"][name] = meta["excluded"]
        else:
            zones[name] = z
            log["zones"][name] = meta
    return zones, log


def zone_digest(zones: Dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(zones):
        h.update(name.encode())
        h.update(np.packbits(np.asarray(zones[name], dtype=bool)).tobytes())
    return h.hexdigest()


# ------------------------------------------------------------------ environment

class PriorityLineEnv(DispatchLineEnv):
    """``DispatchLineEnv`` with a zone-weighted reward and optional zone features."""

    def __init__(self, cases, zones, weight: int = PRIORITY_WEIGHT, budgets=(0, 1, 2, 4),
                 min_noop_new_cells: int = 0, *, zone_features: bool = True, **options):
        if isinstance(weight, bool) or not isinstance(weight, (int, np.integer)) or weight < 1:
            raise ValueError("weight must be an integer >= 1")
        if len(zones) != len(cases):
            raise ValueError("one zone per case required")
        self.zones = [np.asarray(z, dtype=bool) for z in zones]
        for c, z in zip(cases, self.zones):
            if z.shape != c.landscape.shape:
                raise ValueError("zone shape differs from the map of %s" % c.name)
        self.weight = int(weight)
        self.zone_features = bool(zone_features)
        self._zone_noop = {}
        super().__init__(cases, budgets, min_noop_new_cells, **options)
        self._base_space = self.observation_space
        if self.zone_features:
            import gymnasium as gym
            dim = self._base_space.shape[0] + ZONE_FEATURES
            self.observation_space = gym.spaces.Box(-OBS_BOUND, OBS_BOUND, (dim,), dtype=np.float32)
            self.contract = CONTRACT_VERSION

    # no-op reference with zone counts per window (same simulation as the base class)
    def _noop_reference(self, index):
        if index not in self._noop_cache or index not in self._zone_noop:
            case, zone = self.cases[index], self.zones[index]
            fire = pb._start(case)
            prior = case.scar | case.front
            counts, zcounts, hour = [], [], 0
            for end in WINDOW_END_HOURS:
                while hour < end:
                    pb._advance_hour(fire, case.weather[hour])
                    hour += 1
                new = fire.ever_burned & ~prior
                counts.append(int(new.sum()))
                zcounts.append(int((new & zone).sum()))
            self._noop_cache[index] = (counts, fire.ever_burned.copy())
            self._zone_noop[index] = zcounts
        return self._noop_cache[index]

    def reset(self, *, seed=None, options=None):
        obs, info = super().reset(seed=seed, options=options)
        self.zone = self.zones[self.case_index]
        self.zone_noop_counts = self._zone_noop[self.case_index]
        self.weighted_charged = 0
        return obs, info

    def _zone_charged(self):
        noop_new = self.noop_final & ~self.prior
        charged = (self.fire.ever_burned & ~self.prior) | (self.fire.line & noop_new)
        return int((charged & self.zone).sum())

    def step(self, action):
        k = self.decision_index
        obs, _, done, truncated, info = super().step(action)
        w = self.weight
        zc = self._zone_charged()
        weighted = int(info["charged_damage_cells"]) + (w - 1) * zc
        z = self.zone_noop_counts
        prev = self.noop_counts[k - 1] if k else 0
        zprev = z[k - 1] if k else 0
        noop_increment = (self.noop_counts[k] - prev) + (w - 1) * (z[k] - zprev)
        total = self.noop_total + (w - 1) * z[-1]
        reward = ((noop_increment - (weighted - self.weighted_charged)) / total) if total else 0.0
        if info["invalid_action"]:
            reward -= INVALID_ACTION_COST
        self.weighted_charged = weighted
        info.update(zone_cells=int(self.zone.sum()), zone_noop_cells=int(z[-1]),
                    zone_charged_cells=zc, weight=w)
        if done:
            info["priority_loss"] = (zc / z[-1]) if z[-1] else None
            info["weighted_saved_fraction"] = ((total - weighted) / total) if total else None
        return obs, float(reward), done, truncated, info

    def _zone_vector(self):
        """(dr, dc, distance) from the burned centroid to the unburned zone centroid, or None."""
        left = self.zones[self.case_index] & ~self.fire.ever_burned
        burned = np.argwhere(self.fire.ever_burned)
        if not left.any() or not len(burned):
            return None
        zr, zc = np.argwhere(left).mean(axis=0)
        br, bc = burned.mean(axis=0)
        dr, dc = float(zr - br), float(zc - bc)
        return dr, dc, math.hypot(dr, dc)

    def _observation(self):
        space, self.observation_space = self.observation_space, self._base_space
        try:
            base = super()._observation()
        finally:
            self.observation_space = space
        if not self.zone_features:
            return base
        zone = self.zones[self.case_index]
        vec = self._zone_vector()
        if vec is None or vec[2] == 0.0:
            cos, dist = [0.0] * 8, 0.0
        else:
            dr, dc, d = vec
            cos = []
            for s in range(8):
                ux, uy = _unit(s)
                cos.append((ux * dc + uy * dr) / d)
            dist = min(math.log1p(d) / math.log1p(DISTANCE_SCALE), OBS_BOUND)
        burned = float((zone & self.fire.ever_burned).sum()) / float(zone.sum())
        result = np.concatenate([base, np.asarray(cos + [dist, burned], dtype=np.float32)])
        if result.shape != self.observation_space.shape or not np.isfinite(result).all():
            raise AssertionError("invalid dispatch-line-v3p observation")
        return result


def zone_sector(env: PriorityLineEnv) -> Optional[int]:
    """The sector closest to the zone direction (ties: lowest index), or None."""
    vec = env._zone_vector()
    if vec is None or vec[2] == 0.0:
        return None
    dr, dc, _ = vec
    return int(_sector_of(np.array([dr]), np.array([dc]))[0])


def make_priority_env(cases, zones: Dict[str, np.ndarray], budget: int, weight: int,
                      min_growth: int = bl.MIN_GROWTH_CELLS, zone_features: bool = True,
                      **options) -> PriorityLineEnv:
    """A one-budget ``PriorityLineEnv`` over the cases that have a zone (bounded caches)."""
    kept = [c for c in cases if c.name in zones]
    env = PriorityLineEnv(kept, [zones[c.name] for c in kept], weight=weight,
                          budgets=(int(budget),), zone_features=zone_features, **options)
    small = []
    for i, c in enumerate(env.cases):
        if min_growth and env._noop_reference(i)[0][-1] < int(min_growth):
            small.append(c.name)
        bl.release_caches([c])
    if small:
        raise ValueError("no-op growth below %d cells: %s" % (int(min_growth), small))
    bl._keep_one_fire_cached(env)
    return env


# ------------------------------------------------------------------ policies and rows

def toward_zone_actor() -> Callable:
    """The legal sector closest to the zone direction; ``downwind`` if there is no direction."""
    down = bl.rule_actor("downwind")

    def act(env, obs):
        if env.native_done or env.remaining_budget <= 0:
            return 0
        legal = env.legal_sectors()
        if not any(legal):
            return 0
        vec = env._zone_vector()
        if vec is None or vec[2] == 0.0:
            return down(env, obs)
        dr, dc, d = vec
        cos = [(_unit(s)[0] * dc + _unit(s)[1] * dr) / d for s in range(8)]
        best = max((s for s in range(8) if legal[s]), key=lambda s: (cos[s], -s))
        return best + 1
    return act


def actor(name: str) -> Callable:
    return toward_zone_actor() if name == TOWARD_ZONE else bl.rule_actor(name)


def run_priority(env: PriorityLineEnv, case_index: int, budget: int, act) -> dict:
    obs, _ = env.reset(options=dict(case_index=int(case_index), budget=int(budget)))
    done, total, info, invalid, actions = False, 0.0, {}, 0, []
    while not done:
        a = int(act(env, obs))
        actions.append(a)
        obs, reward, done, _, info = env.step(a)
        total += reward
        invalid += int(info["invalid_action"])
    return dict(case=info["case"], budget=int(budget), saved=float(info["saved_fraction"]),
                priority_loss=float(info["priority_loss"]),
                weighted_saved=float(info["weighted_saved_fraction"]), ret=float(total),
                zone_noop_cells=int(info["zone_noop_cells"]),
                zone_charged_cells=int(info["zone_charged_cells"]),
                lines=int(info["lines"]), units_lost=int(info["units_lost"]),
                close_calls=int(info["close_calls"]), retreats=int(info["retreats"]),
                invalid=invalid, fire_out_early=bool(env.fire_out_early), actions=actions)


def evaluate(env: PriorityLineEnv, act, budgets: Sequence[int], label: str) -> List[dict]:
    rows = []
    for b in budgets:
        for i in range(len(env.cases)):
            row = run_priority(env, i, b, act)
            row["policy"] = label
            rows.append(row)
    return rows


# ------------------------------------------------------------------ weight transfer

def widen_model(model, env, settings: Optional[dict] = None, seed: int = 0):
    """A new MaskablePPO for ``env`` whose weights equal ``model``'s, zero on new inputs.

    Every tensor of the same shape is copied; a first-layer weight that is wider by the
    extra inputs keeps the old columns and gets zero columns for the new ones. The
    optimizer is fresh (the same for every condition).
    """
    import torch
    from .common_control_rl import create_model
    new = create_model(env=env, seed=int(seed), settings=settings)
    old_sd, new_sd = model.policy.state_dict(), new.policy.state_dict()
    if set(old_sd) != set(new_sd):
        raise ValueError("policy layouts differ")
    out = {}
    for key, value in old_sd.items():
        target = new_sd[key]
        if value.shape == target.shape:
            out[key] = value.clone()
        elif (value.dim() == 2 and value.shape[0] == target.shape[0]
              and target.shape[1] > value.shape[1]):
            wide = torch.zeros_like(target)
            wide[:, :value.shape[1]] = value
            out[key] = wide
        else:
            raise ValueError("cannot widen %s from %s to %s" % (key, tuple(value.shape),
                                                                tuple(target.shape)))
    new.policy.load_state_dict(out)
    return new
