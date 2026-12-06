"""TASK-048 phase B: three line-control variants on one shared CA case (ADR-064).

Opt-in research module. It never changes ``CABridgeEnv``, ``SyntheticSuppressionEnv``
or any locked result. Every variant runs on the same landscape, start, hourly
forcing, spread seed (common random numbers) and 48 h + 12 h horizon, so outcomes
are paired by construction (the alignment that option (c) of ADR-063 proposes).

Modes
-----
``instant``   current bridge geometry: a ~1.26 km line appears at once, 2 cells ahead
              of the leading front cell (reference; reproduces ``CABridgeEnv``).
``timed``     option (b): the same line geometry, built cell by cell at one 20-person
              hand crew's NWCG rate for one 12 h shift; no travel; standoff 4 cells.
``timed_s2``  secondary: ``timed`` at the bridge standoff of 2 cells.
``dispatch``  option (a): one budget unit dispatches one native hand crew for a 12 h
              shift. It spawns at the native staging distance, travels, builds with
              native rates and retreats by the native LCES rule; standoff 4 cells. A
              scripted foreman steers the crew every 2-minute substep; physics are native.

In ``timed`` and ``dispatch`` one budget unit is 12 h of one crew's work in the chosen
sector: when the current line target is exhausted (built or burnt), the line is
re-anchored on the current front in the same sector, at most once per hour.

One budget unit is one crew shift in every mode (ADR-025). Decisions are at 0, 12,
24 and 36 h. Damage is unweighted new cells with the line-footprint charge
(``score_line_damage``), against the same-seed no-op at 60 h.
"""
from __future__ import annotations

import hashlib
import math
import time
from dataclasses import dataclass, replace
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .feds_simfire_env import SECTOR_DIRECTIONS, front_edge_line_points
from .line_damage import score_line_damage
from .synthetic_ca import (
    CELL_SIZE_M, UNBURNED, FireState, Landscape, SpreadParams, Weather,
    WeatherSeries, initial_state_from_masks,
)
from .synthetic_env import (
    HAND_CREW, MAX_UNITS, UNIT_TYPES, Curriculum, EpisodeSpec,
    SyntheticSuppressionEnv, sample_synthetic_episode,
)
from .synthetic_heuristics import _direction_toward
from .synthetic_real_cases import crop_window

VERSION = "ca-phase-b-v1"
MODES = ("instant", "timed", "timed_s2", "dispatch")
PRIMARY_MODES = ("instant", "timed", "dispatch")
STANDOFF = {"instant": 2, "timed": 4, "timed_s2": 2, "dispatch": 4}
DECISION_HOURS = (0, 12, 24, 36)
HORIZON_HOURS = 48
TAIL_HOURS = 12
TOTAL_HOURS = HORIZON_HOURS + TAIL_HOURS
SHIFT_HOURS = 12
SUBSTEPS_PER_HOUR = 30
SUBSTEP_MINUTES = 60.0 / SUBSTEPS_PER_HOUR
ALIGNED_WIND_ADJUSTMENT = 0.1
MIN_NOOP_GROWTH_CELLS = 30
POLICIES = tuple("sector%d" % k for k in range(8)) + ("downwind",)


@dataclass
class LineCase:
    name: str
    landscape: Landscape
    scar: np.ndarray
    front: np.ndarray
    weather: Tuple[Weather, ...]
    seed: int
    params: SpreadParams


@dataclass
class PolicyView:
    legal: Sequence[bool]
    wind_to_deg: float
    decision: int


# ---------------------------------------------------------------------- cases

def _start(case: LineCase) -> FireState:
    return initial_state_from_masks(case.landscape, case.seed, case.params, case.scar, case.front)


def _advance_hour(fire: FireState, weather: Weather, before_substep=None) -> None:
    """One hour exactly as ``SyntheticSuppressionEnv._advance`` (no skip when out)."""
    fire.set_weather(weather)
    for sub in range(SUBSTEPS_PER_HOUR):
        if before_substep is not None:
            before_substep(sub)
        fire.step_substep()


def noop_final(case: LineCase, hours: int = TOTAL_HOURS) -> FireState:
    fire = _start(case)
    for hour in range(hours):
        _advance_hour(fire, case.weather[hour])
    return fire


def make_synthetic_case(seed: int, shape=(256, 256), wind_adjustment=ALIGNED_WIND_ADJUSTMENT,
                        min_growth_cells=MIN_NOOP_GROWTH_CELLS, max_attempts=16) -> LineCase:
    """Procedural fire with the native generator; resample attempts that do not grow."""
    curriculum = Curriculum(shape=tuple(shape), horizons=(HORIZON_HOURS,),
                            wind_adjustment=(wind_adjustment, wind_adjustment))
    for attempt in range(max_attempts):
        spec = sample_synthetic_episode(int(seed), curriculum, attempt)
        case = LineCase(name="phaseb-%d-%d" % (int(seed), attempt), landscape=spec.landscape,
                        scar=spec.scar.copy(), front=spec.front.copy(),
                        weather=tuple(spec.weather.steps[:TOTAL_HOURS]), seed=int(spec.seed),
                        params=spec.params)
        if len(case.weather) != TOTAL_HOURS:
            raise ValueError("synthetic weather shorter than the horizon")
        prior = case.scar | case.front
        if int((noop_final(case).ever_burned & ~prior).sum()) >= min_growth_cells:
            return case
    raise ValueError("no growing synthetic fire for seed %d" % seed)


# ---------------------------------------------------------------- geometry/legal

def _fire_map(fire: FireState) -> np.ndarray:
    state = fire.state.astype(np.int16).copy()
    state[fire.line] = 3
    return state


def sector_cells(fire: FireState, sector: int, standoff: int) -> Tuple[Tuple[int, int], ...]:
    """Bridge line geometry (``front_edge_line_points``) as (row, col) cells."""
    points = front_edge_line_points(_fire_map(fire), fire.burning, int(sector), standoff=int(standoff))
    return tuple((int(y), int(x)) for x, y in points)


def legal_sectors(fire: FireState, land: Landscape, standoff: int) -> List[bool]:
    """A sector is legal when its line has a cell and at least one fuel cell (v2 mask)."""
    legal = []
    for sector in range(len(SECTOR_DIRECTIONS)):
        cells = sector_cells(fire, sector, standoff)
        legal.append(bool(cells) and any(land.burnable[r, c] for r, c in cells))
    return legal


# ---------------------------------------------------------------------- policies

def downwind_sector(wind_to_deg: float, legal: Sequence[bool]) -> Optional[int]:
    """Sector closest to where the wind blows; next closest legal one as fallback."""
    theta = math.radians(float(wind_to_deg))
    wind = np.array((math.sin(theta), -math.cos(theta)))  # (x east, y south)
    scores = []
    for k, (dx, dy) in enumerate(SECTOR_DIRECTIONS):
        vector = np.array((dx, dy)) / math.hypot(dx, dy)
        scores.append((-float(vector @ wind), k))
    for _, k in sorted(scores):
        if legal[k]:
            return k
    return None


def make_policy(name: str) -> Callable[[PolicyView], Optional[int]]:
    if name == "noop":
        return lambda view: None
    if name == "downwind":
        return lambda view: downwind_sector(view.wind_to_deg, view.legal)
    if name.startswith("sector") and name[6:].isdigit() and 0 <= int(name[6:]) < 8:
        k = int(name[6:])
        return lambda view: k if view.legal[k] else None
    raise ValueError("unknown policy %r" % name)


def _view(case: LineCase, fire: FireState, hour: int, standoff: int) -> PolicyView:
    lagged = case.weather[max(hour - 1, 0)]
    return PolicyView(legal=legal_sectors(fire, case.landscape, standoff),
                      wind_to_deg=lagged.wind_to_deg, decision=DECISION_HOURS.index(hour))


# ------------------------------------------------------------------- outcomes

def _outcome(case, fire, noop, *, mode, policy, budget, lines, sectors, seconds,
             keep_masks, extra=None):
    prior = case.scar | case.front
    score = score_line_damage(prior, fire.ever_burned, noop.ever_burned, fire.line)
    noop_new = score["noop_damage_cells"]
    urban = case.landscape.urban
    out = dict(case=case.name, mode=mode, policy=policy, budget=int(budget),
               lines_dispatched=int(lines), sectors=list(sectors),
               line_cells=int(fire.line.sum()), seconds=float(seconds),
               noop_new_cells=noop_new, charged_damage_cells=score["charged_damage_cells"],
               raw_damage_cells=score["raw_damage_cells"],
               charged_saved_cells=score["charged_saved_cells"],
               charged_saved_fraction=(score["charged_saved_cells"] / noop_new) if noop_new else None,
               noop_urban_cells=int((noop.ever_burned & ~prior & urban).sum()),
               agent_urban_cells=int((fire.ever_burned & ~prior & urban).sum()),
               units_lost=0, close_calls=0, retreats=0, units_active_at_end=0)
    if extra:
        out.update(extra)
    if keep_masks:
        out["line_mask"] = fire.line.copy()
        out["burned_mask"] = fire.ever_burned.copy()
    return out


def _check_budget(mode: str, budget: int) -> None:
    if mode not in MODES:
        raise ValueError("unknown mode %r" % mode)
    if type(budget) is not int or budget < 0 or budget > len(DECISION_HOURS):
        raise ValueError("budget must be an integer in [0, 4]")
    if mode == "dispatch" and budget > MAX_UNITS:
        raise ValueError("dispatch supports at most %d crews" % MAX_UNITS)


def run_episode(case: LineCase, mode: str, policy: Callable, budget: int, *,
                policy_name: str = "", tail_hours: int = TAIL_HOURS, noop=None,
                keep_masks: bool = False) -> dict:
    _check_budget(mode, budget)
    hours = HORIZON_HOURS + int(tail_hours)
    if len(case.weather) < hours:
        raise ValueError("case weather is shorter than the horizon")
    started = time.perf_counter()
    if noop is None:
        noop = noop_final(case, hours)
    if mode == "dispatch":
        if tail_hours != TAIL_HOURS:
            raise ValueError("dispatch uses the native 12 h tail")
        fire, lines, sectors, extra = _run_dispatch(case, policy, budget)
    else:
        fire, lines, sectors = _run_line(case, mode, policy, budget, hours)
        extra = None
    return _outcome(case, fire, noop, mode=mode, policy=policy_name, budget=budget,
                    lines=lines, sectors=sectors, seconds=time.perf_counter() - started,
                    keep_masks=keep_masks, extra=extra)


def _centre_out(cells):
    if not cells:
        return []
    centre = np.mean(cells, axis=0)
    return sorted(cells, key=lambda rc: (np.hypot(rc[0] - centre[0], rc[1] - centre[1]), rc))


def crew_minutes_per_cell(land: Landscape, row: int, col: int) -> Optional[float]:
    rate = UNIT_TYPES[HAND_CREW].line_m_per_min(int(land.fuel[row, col]),
                                                float(land.slope_percent[row, col]))
    return CELL_SIZE_M / rate if rate > 0 else None


def _run_line(case: LineCase, mode: str, policy: Callable, budget: int, hours: int):
    fire = _start(case)
    land = case.landscape
    standoff = STANDOFF[mode]
    remaining, lines, sectors = budget, 0, []
    job = None  # timed: dict(cells, index, progress, end_substep)

    for hour in range(hours):
        if hour in DECISION_HOURS and hour < HORIZON_HOURS and remaining > 0:
            sector = policy(_view(case, fire, hour, standoff))
            if sector is not None:
                cells = sector_cells(fire, sector, standoff)
                if cells and any(land.burnable[r, c] for r, c in cells):
                    remaining -= 1
                    lines += 1
                    sectors.append(int(sector))
                    if mode == "instant":
                        for r, c in cells:
                            fire.line[r, c] = True
                    else:
                        job = dict(sector=int(sector), cells=_centre_out(cells), index=0,
                                   progress=0.0, anchored=hour,
                                   left=SHIFT_HOURS * SUBSTEPS_PER_HOUR)

        def build(_sub, job=job, hour=hour):
            if job is None or job["left"] <= 0:
                return
            job["left"] -= 1
            job["progress"] += SUBSTEP_MINUTES
            if job["index"] >= len(job["cells"]) and job["anchored"] < hour:
                job["cells"] = _centre_out(sector_cells(fire, job["sector"], standoff))
                job["index"] = 0
                job["anchored"] = hour
            while job["index"] < len(job["cells"]):
                r, c = job["cells"][job["index"]]
                if (not land.burnable[r, c] or fire.state[r, c] != UNBURNED or fire.line[r, c]):
                    job["index"] += 1  # nonfuel needs no line; a burnt cell is lost
                    continue
                cost = crew_minutes_per_cell(land, r, c)
                if cost is None:
                    job["index"] += 1
                    continue
                if job["progress"] + 1e-9 < cost:
                    return
                job["progress"] -= cost
                fire.line[r, c] = True
                job["index"] += 1

        _advance_hour(fire, case.weather[hour], build if mode != "instant" else None)
    return fire, lines, sectors


# ------------------------------------------------------------------- dispatch

def _native_spec(case: LineCase, budget: int) -> EpisodeSpec:
    return EpisodeSpec(landscape=case.landscape, weather=WeatherSeries(list(case.weather)),
                       scar=case.scar, front=case.front,
                       units=[(HAND_CREW, math.inf)] * int(budget), horizon=HORIZON_HOURS,
                       seed=int(case.seed), params=case.params, name=case.name)


def native_noop_final(case: LineCase) -> FireState:
    env = SyntheticSuppressionEnv(map_shape=case.landscape.shape)
    env.reset(options={"episode_spec": _native_spec(case, 0)})
    return env.noop_final


class _DispatchEnv(SyntheticSuppressionEnv):
    """Native env; only the controller cadence differs: a foreman re-steers every substep."""

    def __init__(self, standoff: int, **kwargs):
        super().__init__(**kwargs)
        self.standoff = int(standoff)
        self.jobs: Dict[int, dict] = {}

    def _unit_substep(self, unit):
        job = self.jobs.get(id(unit))
        if job is not None and job["active"] and unit.active:
            unit.action = self._steer(unit, job)
        super()._unit_substep(unit)

    def _todo(self, cells):
        fire, land = self.fire, self.land
        return [rc for rc in cells if land.burnable[rc] and fire.state[rc] == UNBURNED
                and not fire.line[rc]]

    def _steer(self, unit, job) -> int:
        todo = self._todo(job["cells"])
        if not todo and job["anchored"] < self.decision:
            job["cells"] = list(sector_cells(self.fire, job["sector"], self.standoff))
            job["anchored"] = self.decision
            todo = self._todo(job["cells"])
        if not todo:
            return 0
        mask = self._unit_mask(unit)
        here = (unit.row, unit.col)
        if here in todo:
            others = [rc for rc in todo if rc != here]
            if not others:
                return 9
            target = min(others, key=lambda rc: (np.hypot(rc[0] - here[0], rc[1] - here[1]), rc))
            return _direction_toward(mask, unit, target, build=True) or 9
        target = min(todo, key=lambda rc: (np.hypot(rc[0] - here[0], rc[1] - here[1]), rc))
        return _direction_toward(mask, unit, target, build=False)


def _run_dispatch(case: LineCase, policy: Callable, budget: int):
    standoff = STANDOFF["dispatch"]
    env = _DispatchEnv(standoff, map_shape=case.landscape.shape)
    env.reset(options={"episode_spec": _native_spec(case, budget)})
    used, sectors, slots = 0, [], {}
    done = False
    for hour in range(HORIZON_HOURS):
        for slot, job in slots.items():
            if job["active"] and hour >= job["end"]:
                unit = env.units[slot]
                unit.active = False
                unit.arrival_minute = math.inf
                unit.action = 0
                job["active"] = False
        if hour in DECISION_HOURS and used < budget:
            sector = policy(_view(case, env.fire, hour, standoff))
            if sector is not None:
                cells = sector_cells(env.fire, sector, standoff)
                if cells and any(env.land.burnable[rc] for rc in cells):
                    unit = env.units[used]
                    unit.arrival_minute = hour * 60.0
                    job = dict(sector=int(sector), cells=list(cells), end=hour + SHIFT_HOURS,
                               active=True, anchored=hour)
                    slots[used] = job
                    env.jobs[id(unit)] = job
                    sectors.append(int(sector))
                    used += 1
        _, _, done, _, info = env.step(np.zeros(MAX_UNITS, dtype=int))
        if done:
            break
    if not done:
        raise RuntimeError("native episode did not finish at the horizon")
    units = env.units
    extra = dict(units_lost=int(sum(u.lost for u in units)),
                 close_calls=int(sum(u.close_calls for u in units)),
                 retreats=int(sum(u.retreats for u in units)),
                 units_active_at_end=int(sum(u.active for u in units)),
                 hours_run=int(env.decision))
    return env.fire, used, sectors, extra


# ------------------------------------------------------------------ sensitivity

def _landscape_like(land: Landscape, fuel: np.ndarray, elevation=None, noise=None) -> Landscape:
    return Landscape(np.asarray(fuel).copy(),
                     (land.elevation if elevation is None else elevation).copy(),
                     None if (land.ros_noise is None and noise is None)
                     else (land.ros_noise if noise is None else noise).copy())


def with_urban_nonfuel(case: LineCase) -> LineCase:
    """Bridge rule (P-11): FBFM 91 becomes barren 99."""
    fuel = np.where(case.landscape.fuel == 91, 99, case.landscape.fuel)
    return replace(case, landscape=_landscape_like(case.landscape, fuel))


def with_wind_scale(case: LineCase, factor: float) -> LineCase:
    """P-12: same forcing with midflame wind scaled (0.3/0.1 = 3)."""
    weather = tuple(Weather(w.wind_midflame_m_s * factor, w.wind_to_deg, w.moisture, w.local_hour)
                    for w in case.weather)
    return replace(case, weather=weather)


def with_other_seed(case: LineCase) -> LineCase:
    """P-13: a different but deterministic spread seed for the same case."""
    digest = hashlib.sha256(("TASK048-alt:" + case.name).encode()).digest()
    return replace(case, seed=int.from_bytes(digest[:8], "big") % (2 ** 31))


def with_crop(case: LineCase, size: int = 128) -> LineCase:
    """P-10: the native real-case crop around the initial burn."""
    r0, c0 = crop_window(case.scar | case.front, size)
    window = (slice(r0, r0 + size), slice(c0, c0 + size))
    land = case.landscape
    cropped = Landscape(land.fuel[window].copy(), land.elevation[window].copy(),
                        None if land.ros_noise is None else land.ros_noise[window].copy())
    return replace(case, landscape=cropped, scar=case.scar[window].copy(),
                   front=case.front[window].copy())


def _touches_edge(mask: np.ndarray) -> bool:
    return bool(mask[0].any() or mask[-1].any() or mask[:, 0].any() or mask[:, -1].any())


def sensitivity(case: LineCase) -> dict:
    def growth(c):
        fire = noop_final(c)
        prior = c.scar | c.front
        return int((fire.ever_burned & ~prior).sum()), _touches_edge(fire.ever_burned)

    base, base_edge = growth(case)
    rows = {"base": (base, base_edge)}
    rows["urban_nonfuel"] = growth(with_urban_nonfuel(case))
    rows["wind_x3"] = growth(with_wind_scale(case, 3.0))
    rows["other_seed"] = growth(with_other_seed(case))
    rows["crop128"] = growth(with_crop(case)) if min(case.landscape.shape) >= 128 else (None, None)
    urban_cells = int(case.landscape.urban.sum())
    return {"case": case.name, "urban_cells": urban_cells,
            **{k + "_new_cells": v[0] for k, v in rows.items()},
            **{k + "_edge": v[1] for k, v in rows.items()}}


# --------------------------------------------------------------------- analysis

def bootstrap_mean_ci(values, n: int = 10_000, seed: int = 0, alpha: float = 0.05):
    values = np.asarray(values, dtype=float)
    if not len(values):
        return (None, None)
    rng = np.random.default_rng(seed)
    means = values[rng.integers(len(values), size=(n, len(values)))].mean(axis=1)
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return (float(lo), float(hi))


def headroom(matrix) -> float:
    """Mean per-case best action minus the best single action for all cases."""
    m = np.asarray(matrix, dtype=float)
    return float(m.max(axis=1).mean() - m.mean(axis=0).max())


def alignment_required(base, variant, threshold: float = 0.10) -> bool:
    base = np.asarray(base, dtype=float)
    variant = np.asarray(variant, dtype=float)
    ok = base > 0
    if not ok.any():
        return False
    return bool(np.median(np.abs(variant[ok] - base[ok]) / base[ok]) >= threshold)


def choose_platform(metrics: Dict[str, dict], headroom_ratio: float = 0.5,
                    max_cost_ratio: float = 20.0) -> dict:
    """Pre-registered rule (ADR-064) over the primary modes."""
    new = [m for m in ("timed", "dispatch") if metrics[m]["eligible"]]
    if new:
        best = max(metrics[m]["headroom_b1"] for m in new)
        d = metrics["dispatch"]
        cost_ok = d["seconds"] <= max_cost_ratio * metrics["instant"]["seconds"]
        if "dispatch" in new and d["headroom_b1"] >= headroom_ratio * best and cost_ok:
            return {"choice": "dispatch", "reason": "eligible, headroom within %.0f%% of best, cost ok"
                    % (100 * headroom_ratio)}
        candidates = [m for m in new if m != "dispatch" or cost_ok]
        if candidates:
            choice = max(candidates, key=lambda m: metrics[m]["headroom_b1"])
            return {"choice": choice, "reason": "largest headroom among eligible new modes"}
    if metrics["instant"]["eligible"]:
        return {"choice": "instant", "reason": "no new mode eligible; keep the current bridge"}
    return {"choice": "none", "reason": "no mode shows a budget response and an action effect"}


def summarize(records: List[dict], cases: Sequence[str], modes=MODES, budgets=(1, 2, 4)) -> dict:
    """Pre-registered metrics per mode from per-episode records."""
    table = {(r["mode"], r["budget"], r["policy"], r["case"]): r for r in records}
    fixed = POLICIES[:8]
    out = {}
    for mode in modes:
        s = {b: np.array([[table[(mode, b, p, c)]["charged_saved_fraction"] for p in POLICIES]
                          for c in cases], dtype=float) for b in budgets}
        oracle = {b: s[b].max(axis=1) for b in budgets}
        down = {b: s[b][:, POLICIES.index("downwind")] for b in budgets}
        diff = down[4] - down[1]
        ci = bootstrap_mean_ci(diff)
        oracle_diff = oracle[4] - oracle[1]
        b1 = s[1][:, :8]
        within = float(b1.std(axis=1).mean())
        between = float(b1.mean(axis=1).std())
        rows = [table[(mode, 1, p, c)] for p in fixed for c in cases]
        out[mode] = dict(
            downwind_mean={str(b): float(down[b].mean()) for b in budgets},
            oracle_mean={str(b): float(oracle[b].mean()) for b in budgets},
            best_fixed_mean={str(b): float(s[b][:, :8].mean(axis=0).max()) for b in budgets},
            downwind_b4_minus_b1=float(diff.mean()), downwind_b4_minus_b1_ci95=list(ci),
            oracle_b4_minus_b1=float(oracle_diff.mean()),
            oracle_b4_minus_b1_ci95=list(bootstrap_mean_ci(oracle_diff)),
            headroom_b1=headroom(b1), headroom_b2=headroom(s[2][:, :8]),
            within_case_sd_b1=within, between_case_sd_b1=between,
            signal_to_noise_b1=(within / between) if between > 0 else None,
            seconds=float(np.median([r["seconds"] for r in rows])),
            line_cells_per_shift_b1=float(np.mean([r["line_cells"] / r["lines_dispatched"]
                                                   for r in rows if r["lines_dispatched"]] or [0.0])),
            units_lost=int(sum(r["units_lost"] for r in records if r["mode"] == mode)),
            close_calls=int(sum(r["close_calls"] for r in records if r["mode"] == mode)),
        )
        out[mode]["eligible"] = bool(ci[0] is not None and ci[0] > 0
                                     and out[mode]["oracle_mean"]["1"] >= 0.01)
    return out
