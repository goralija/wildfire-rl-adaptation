"""TASK-054: the ADR-064 ``dispatch`` variant as a Gymnasium environment (ADR-069).

One episode is one :class:`~wildfire_rl.ca_phase_b.LineCase` with a budget B in
{0, 1, 2, 4} crew shifts. Four decisions at 0, 12, 24 and 36 h choose no-op or one of
eight sectors. A chosen sector dispatches one native 20-person hand crew for a 12 h
shift: the crew spawns at the native staging distance, travels, builds line with native
per-cell progress and retreats by the native LCES rule, steered every 2-minute substep
by the scripted foreman of ``ca_phase_b._DispatchEnv`` (ADR-064). Physics are native.

Reward of decision k: (no-op new cells in window k - charged agent damage in window k)
divided by the episode's no-op new cells, so the episode return equals the charged
saved fraction of the frozen phase-B runner (``ca_phase_b.run_episode``, mode
``dispatch``); a test enforces that bit for bit, including units lost, close calls and
retreats, which are reported in ``info``. If the native fire goes out early, the
remaining decisions simulate nothing and only no-op is legal, exactly as the frozen
runner stops calling the policy. Invalid actions act as no-op and cost 0.01.

The module is standalone: it depends only on the frozen ``ca_phase_b`` module and does
not need the TASK-050 ``timed`` environment. The action space, budgets, decision hours,
reward definition and the observation layout match the ``timed-line`` contract, so a
policy trained for one can be scored on the other without code changes. The layout
matches; what the features mean for a dispatched crew does not (travel and staging are
not observed), so such a transfer is an experiment, not an equivalence.

Contract v2 (review 2026-12-07, ADR-069 note): the observation also shows what was already
done. A crew shift lasts exactly one 12 h decision window, so every new line cell belongs
to that window's shift. Per sector it adds the shifts sent there and the line cells those
shifts built; globally the line cells built so far. Dynamics and reward are unchanged, so
the parity with the frozen runner still holds bit for bit.

``min_noop_new_cells`` (default 0) refuses cases whose no-op growth is below a floor, so
the reward denominator cannot be a handful of cells (TASK-053 used 500).

Safety: close calls, retreats and lost crews are reported in ``info`` but are not part of
the reward; how training treats them is a TASK-051 pre-registration decision.
"""
from __future__ import annotations

import math
import numbers
from typing import Optional, Sequence

import gymnasium as gym
import numpy as np

from . import ca_phase_b as pb
from .feds_simfire_env import SECTOR_DIRECTIONS
from .line_damage import score_line_damage
from .synthetic_env import DOZER, HAND_CREW, MAX_UNITS, EpisodeSpec

CONTRACT_VERSION = "dispatch-line-v2"
STANDOFF = pb.STANDOFF["dispatch"]
MAX_BUDGET = len(pb.DECISION_HOURS)
GLOBAL_FEATURES = 10
SECTOR_FEATURES = 8
FEATURE_DIM = GLOBAL_FEATURES + 8 * SECTOR_FEATURES
INVALID_ACTION_COST = 0.01
OBS_BOUND = 3.0  # every feature is clipped or bounded inside [-3, 3]
WINDOW_END_HOURS = (12, 24, 36, pb.TOTAL_HOURS)
LINE_CELLS_SCALE = 200.0  # global line cells: log1p(n) / log1p(200)
SECTOR_CELLS_SCALE = 50.0  # per-sector line cells: log1p(n) / log1p(50), clipped at 3
TREND_CONTRACT_VERSION = "dispatch-line-v3"
TREND_FEATURES = 8  # per sector: burned-area advance since the previous decision
TREND_SCALE = 10.0  # cells of advance per unit
CREWS = {"hand": HAND_CREW, "dozer": DOZER}


def _option_int(options, key):
    value = options[key]
    if isinstance(value, bool) or not isinstance(value, numbers.Integral):
        raise ValueError("%s must be an integer" % key)
    return int(value)


def _unit(sector):
    dx, dy = SECTOR_DIRECTIONS[sector]
    norm = math.hypot(dx, dy)
    return dx / norm, dy / norm


class DispatchLineEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, cases: Sequence[pb.LineCase], budgets=(0, 1, 2, 4),
                 min_noop_new_cells: int = 0, *, crew: str = "hand",
                 standoff: int = STANDOFF, trend_features: bool = False):
        """``crew``, ``standoff`` and ``trend_features`` are TASK-051 follow-up options
        (diagnosis 2026-12-09). The defaults are the frozen ``dispatch-line-v2`` contract:
        hand crews, line 4 cells from the front, 74 observation values."""
        if crew not in CREWS:
            raise ValueError("crew must be one of %s" % sorted(CREWS))
        if type(standoff) is not int or standoff < 1:
            raise ValueError("standoff must be a positive integer")
        if type(trend_features) is not bool:
            raise ValueError("trend_features must be a bool")
        self.crew, self.standoff, self.trend_features = crew, standoff, trend_features
        self.contract = TREND_CONTRACT_VERSION if trend_features else CONTRACT_VERSION
        if not cases:
            raise ValueError("at least one case required")
        budgets = tuple(int(b) for b in budgets)
        if not budgets or any(b < 0 or b > MAX_BUDGET for b in budgets):
            raise ValueError("budgets must lie in [0, 4]")
        if any(b > MAX_UNITS for b in budgets):
            raise ValueError("dispatch supports at most %d crews" % MAX_UNITS)
        if type(min_noop_new_cells) is not int or min_noop_new_cells < 0:
            raise ValueError("min_noop_new_cells must be a non-negative integer")
        self.cases = list(cases)
        self.budgets = budgets
        self.min_noop_new_cells = min_noop_new_cells
        self.action_space = gym.spaces.Discrete(9)
        dim = FEATURE_DIM + (TREND_FEATURES if trend_features else 0)
        self.observation_space = gym.spaces.Box(-OBS_BOUND, OBS_BOUND, (dim,), dtype=np.float32)
        self.native = None
        self.fire_out_early = False
        self._done = True
        self._noop_cache = {}
        if min_noop_new_cells:
            small = [c.name for i, c in enumerate(self.cases)
                     if self._noop_reference(i)[0][-1] < min_noop_new_cells]
            if small:
                raise ValueError("no-op growth below %d cells: %s" % (min_noop_new_cells, small))

    @property
    def fire(self):
        return self.native.fire

    # ----------------------------------------------------------------- episode
    def _noop_reference(self, index):
        """No-op burned cells per decision window (privileged reward bookkeeping)."""
        if index not in self._noop_cache:
            case = self.cases[index]
            fire = pb._start(case)
            prior = case.scar | case.front
            counts, hour = [], 0
            for end in WINDOW_END_HOURS:
                while hour < end:
                    pb._advance_hour(fire, case.weather[hour])
                    hour += 1
                counts.append(int((fire.ever_burned & ~prior).sum()))
            self._noop_cache[index] = (counts, fire.ever_burned.copy())
        return self._noop_cache[index]

    def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None):
        super().reset(seed=seed)
        options = dict(options or {})
        unknown = set(options) - {"case_index", "budget"}
        if unknown:
            raise ValueError("unsupported reset options: %s" % sorted(unknown))
        if "case_index" in options:
            index = _option_int(options, "case_index")
            if not 0 <= index < len(self.cases):
                raise ValueError("case_index outside the case list")
        else:
            index = int(self.np_random.integers(len(self.cases)))
        if "budget" in options:
            budget = _option_int(options, "budget")
            if budget not in self.budgets:
                raise ValueError("budget must be one of %s" % (self.budgets,))
        else:
            budget = int(self.np_random.choice(self.budgets))
        self.case_index, self.case = index, self.cases[index]
        self.initial_budget = self.remaining_budget = budget
        self.decision_index, self.hour = 0, 0
        self.native = pb._DispatchEnv(self.standoff, map_shape=self.case.landscape.shape)
        self.native.reset(options={"episode_spec": self._spec(budget)})
        self.prior = self.case.scar | self.case.front
        self.noop_counts, self.noop_final = self._noop_reference(index)
        self.noop_total = self.noop_counts[-1]
        self.slots = {}
        self.native_done = False
        self.fire_out_early = False
        self.charged = 0
        self.lines, self.sectors = 0, []
        self.sector_shifts = [0] * 8
        self.sector_line_cells = [0] * 8
        self._done = False
        self._extent_before = self._extents()
        return self._observation(), self._info()

    def _spec(self, budget):
        if self.crew == "hand":
            return pb._native_spec(self.case, budget)  # the frozen spec, unchanged
        case = self.case
        return EpisodeSpec(landscape=case.landscape, weather=pb.WeatherSeries(list(case.weather)),
                           scar=case.scar, front=case.front,
                           units=[(CREWS[self.crew], math.inf)] * int(budget),
                           horizon=pb.HORIZON_HOURS, seed=int(case.seed), params=case.params,
                           name=case.name)

    def _extents(self):
        """Farthest burned cell along each sector direction (cells), for the trend features."""
        burned = np.argwhere(self.fire.ever_burned)
        if not len(burned):
            return [0.0] * 8
        out = []
        for sector in range(8):
            ux, uy = _unit(sector)
            out.append(float((burned[:, 1] * ux + burned[:, 0] * uy).max()))
        return out

    def policy_view(self) -> pb.PolicyView:
        """The phase-B policy interface (legal sectors and lagged wind) for scripted rules."""
        if self._done:
            raise RuntimeError("episode is done; call reset")
        return pb._view(self.case, self.fire, self.hour, self.standoff)

    def legal_sectors(self):
        return pb.legal_sectors(self.fire, self.case.landscape, self.standoff)

    def action_masks(self) -> np.ndarray:
        mask = np.zeros(9, dtype=bool)
        mask[0] = True
        if not self._done and not self.native_done and self.remaining_budget > 0:
            mask[1:] = self.legal_sectors()
        return mask

    def _end_shifts(self, hour):
        for slot, job in self.slots.items():
            if job["active"] and hour >= job["end"]:
                unit = self.native.units[slot]
                unit.active = False
                unit.arrival_minute = math.inf
                unit.action = 0
                job["active"] = False

    def step(self, action):
        if self._done:
            raise RuntimeError("episode is done; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action outside Discrete(9)")
        requested = int(action)
        invalid = not bool(self.action_masks()[requested])
        effective = 0 if invalid else requested
        end = WINDOW_END_HOURS[self.decision_index]
        last = self.decision_index == len(WINDOW_END_HOURS) - 1
        stop = pb.HORIZON_HOURS if last else end  # the native env runs its own 12 h tail
        line_before = int(self.fire.line.sum())
        dispatched = None
        first = True
        while self.hour < stop and not self.native_done:
            self._end_shifts(self.hour)
            if first and effective:
                sector = effective - 1
                slot = self.lines
                unit = self.native.units[slot]
                unit.arrival_minute = self.hour * 60.0
                job = dict(sector=sector, cells=list(pb.sector_cells(self.fire, sector, self.standoff)),
                           end=self.hour + pb.SHIFT_HOURS, active=True, anchored=self.hour)
                self.slots[slot] = job
                self.native.jobs[id(unit)] = job
                self.remaining_budget -= 1
                self.lines += 1
                self.sectors.append(sector)
                self.sector_shifts[sector] += 1
                dispatched = sector
            first = False
            _, _, done, _, _ = self.native.step(np.zeros(MAX_UNITS, dtype=int))
            self.hour += 1
            if done:
                self.native_done = True
                self.fire_out_early = self.hour < pb.HORIZON_HOURS
        if last and not self.native_done:
            raise RuntimeError("native episode did not finish at the horizon")
        if last:
            self.hour = pb.TOTAL_HOURS
        # A shift lasts exactly this window (it ends when the next window starts and units
        # withdraw in the native tail), so every new line cell belongs to its sector.
        built = int(self.fire.line.sum()) - line_before
        if built < 0 or (built and dispatched is None):
            raise AssertionError("line cells must come from this window's shift")
        if dispatched is not None:
            self.sector_line_cells[dispatched] += built
        score = score_line_damage(self.prior, self.fire.ever_burned, self.noop_final, self.fire.line)
        previous_noop = self.noop_counts[self.decision_index - 1] if self.decision_index else 0
        noop_increment = self.noop_counts[self.decision_index] - previous_noop
        charged_increment = score["charged_damage_cells"] - self.charged
        if charged_increment < 0:
            raise AssertionError("charged damage cannot decrease")
        self.charged = score["charged_damage_cells"]
        reward = ((noop_increment - charged_increment) / self.noop_total) if self.noop_total else 0.0
        if invalid:
            reward -= INVALID_ACTION_COST
        self.decision_index += 1
        self._done = self.decision_index == len(WINDOW_END_HOURS)
        info = self._info()
        info.update(score, requested_action=requested, effective_action=effective,
                    invalid_action=invalid, noop_increment_cells=noop_increment,
                    charged_increment_cells=charged_increment)
        if self._done:
            info["saved_fraction"] = (score["charged_saved_cells"] / self.noop_total
                                      if self.noop_total else None)
        return self._observation(), float(reward), self._done, False, info

    def _info(self):
        units = self.native.units
        return dict(contract=self.contract, case=self.case.name, budget=self.initial_budget,
                    remaining_budget=self.remaining_budget, decision=self.decision_index,
                    hour=self.hour, lines=self.lines, sectors=list(self.sectors),
                    sector_shifts=list(self.sector_shifts),
                    sector_line_cells=list(self.sector_line_cells),
                    noop_new_cells=self.noop_total,
                    units_lost=int(sum(u.lost for u in units)),
                    close_calls=int(sum(u.close_calls for u in units)),
                    retreats=int(sum(u.retreats for u in units)),
                    units_active=int(sum(u.active for u in units)),
                    fire_out_early=bool(self.fire_out_early))

    # ------------------------------------------------------------- observation
    def _observation(self) -> np.ndarray:
        """74 values: 10 global features, then 8 per sector (the ``timed-line-v2`` layout).

        Crew position and travel are deliberately absent. A shift lasts as long as the gap
        between decisions: the previous crew's last substep is simulated before the decision
        and it is released at the start of the next ``step`` (``info["units_active"]`` can
        still read 1 at decision time), so it builds nothing after the decision. Its staging
        point for the next shift is drawn only when it is dispatched.
        """
        case, fire, land = self.case, self.fire, self.case.landscape
        weather = case.weather[max(self.hour - 1, 0)]
        theta = math.radians(weather.wind_to_deg)
        wind = (math.sin(theta), -math.cos(theta))  # (x east, y south)
        burning = np.argwhere(fire.burning)
        burned = np.argwhere(fire.ever_burned)
        new_burned = int((fire.ever_burned & ~self.prior).sum())
        values = [self.remaining_budget / MAX_BUDGET, self.initial_budget / MAX_BUDGET,
                  self.decision_index / len(WINDOW_END_HOURS),
                  min(weather.wind_midflame_m_s / 5.0, 2.0), math.sin(theta), math.cos(theta),
                  min(weather.moisture / 0.3, 2.0),
                  math.log1p(len(burning)) / math.log1p(2000.0),
                  math.log1p(new_burned) / math.log1p(5000.0),
                  math.log1p(int(fire.line.sum())) / math.log1p(LINE_CELLS_SCALE)]
        rows, cols = land.shape
        ros = np.clip(np.log1p(land.base_ros) / np.log1p(60.0), 0.0, 1.0)
        legal = self.legal_sectors() if not self._done else [False] * 8
        for sector in range(8):
            ux, uy = _unit(sector)
            cells = pb.sector_cells(fire, sector, self.standoff)
            fuel_cells = [rc for rc in cells if land.burnable[rc]]
            minutes = [pb.crew_minutes_per_cell(land, *rc) for rc in fuel_cells]
            minutes = [m for m in minutes if m is not None]
            if len(burning):
                proj_front = burning[:, 1] * ux + burning[:, 0] * uy
                proj_burned = burned[:, 1] * ux + burned[:, 0] * uy
                extent = float(np.clip((proj_front.max() - proj_burned.mean()) / 20.0, -3.0, 3.0))
            else:
                extent = 0.0
            if cells:
                cr, cc = np.mean(cells, axis=0)
                ahead = []
                for t in range(1, 7):
                    r = int(round(cr + t * uy))
                    c = int(round(cc + t * ux))
                    if 0 <= r < rows and 0 <= c < cols:
                        ahead.append(float(ros[r, c]))
                ahead_ros = float(np.mean(ahead)) if ahead else 0.0
            else:
                ahead_ros = 0.0
            values += [float(legal[sector]),
                       len(fuel_cells) / len(cells) if cells else 0.0,
                       min(float(np.mean(minutes)) / 200.0, 3.0) if minutes else 0.0,
                       ux * wind[0] + uy * wind[1], extent, ahead_ros,
                       self.sector_shifts[sector] / MAX_BUDGET,
                       min(math.log1p(self.sector_line_cells[sector]) / math.log1p(SECTOR_CELLS_SCALE),
                           OBS_BOUND)]
        if self.trend_features:
            now = self._extents()
            values += [float(np.clip((a - b) / TREND_SCALE, -OBS_BOUND, OBS_BOUND))
                       for a, b in zip(now, self._extent_before)]
            self._extent_before = now  # the next decision sees the advance since this one
        result = np.asarray(values, dtype=np.float32)
        if result.shape != self.observation_space.shape or not np.isfinite(result).all():
            raise AssertionError("invalid dispatch-line observation")
        return result
