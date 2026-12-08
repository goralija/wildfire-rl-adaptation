"""TASK-050: the ADR-065 ``timed`` platform as a Gymnasium environment.

One episode is one :class:`~wildfire_rl.ca_phase_b.LineCase` with a budget
B in {0, 1, 2, 4} crew shifts. Four decisions at 0, 12, 24 and 36 h choose no-op or one
of eight sectors. A chosen sector starts 12 h of one 20-person hand crew's work: the
bridge line geometry 4 cells ahead of the front, built cell by cell at NWCG rates and
re-anchored in the same sector at most once per hour (ADR-065). The last decision's
window includes the 12 h tail, so an episode covers 60 h.

Reward of decision k: (no-op new cells in window k - charged agent damage in window k)
divided by the episode's no-op new cells. The episode return therefore equals the
charged saved fraction of the frozen phase-B runner (``ca_phase_b.run_episode``,
mode ``timed``); a test enforces that bit for bit. The no-op footprint used for the
line charge is privileged reward bookkeeping and never appears in the observation.
Invalid actions act as no-op and cost 0.01, like ``CommonControlEnv``.

Contract v2 (review 2026-12-07, ADR-066 note): the observation also shows what was already
done, because a crew shift lasts exactly one 12 h decision window and the best TASK-053
plans switch sector between shifts. Per sector it adds the shifts sent there and the line
cells those shifts built; globally the line cells built so far. Dynamics and reward are
unchanged, so the parity with the frozen runner still holds bit for bit.

``min_noop_new_cells`` (default 0) refuses cases whose no-op growth is below a floor, so
the reward denominator cannot be a handful of cells (TASK-053 used 500).

The frozen ``ca_phase_b`` module is reused, not modified.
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
from .synthetic_ca import UNBURNED

CONTRACT_VERSION = "timed-line-v2"
STANDOFF = pb.STANDOFF["timed"]
MAX_BUDGET = len(pb.DECISION_HOURS)
GLOBAL_FEATURES = 10
SECTOR_FEATURES = 8
FEATURE_DIM = GLOBAL_FEATURES + 8 * SECTOR_FEATURES
INVALID_ACTION_COST = 0.01
OBS_BOUND = 3.0  # every feature is clipped or bounded inside [-3, 3]
WINDOW_END_HOURS = (12, 24, 36, pb.TOTAL_HOURS)
LINE_CELLS_SCALE = 200.0  # global line cells: log1p(n) / log1p(200)
SECTOR_CELLS_SCALE = 50.0  # per-sector line cells: log1p(n) / log1p(50), clipped at 3


def _option_int(options, key):
    value = options[key]
    if isinstance(value, bool) or not isinstance(value, numbers.Integral):
        raise ValueError("%s must be an integer" % key)
    return int(value)


def _build_substep(job, fire, land, hour):
    """Exact copy of the frozen ``ca_phase_b._run_line`` timed build step."""
    if job is None or job["left"] <= 0:
        return
    job["left"] -= 1
    job["progress"] += pb.SUBSTEP_MINUTES
    if job["index"] >= len(job["cells"]) and job["anchored"] < hour:
        job["cells"] = pb._centre_out(pb.sector_cells(fire, job["sector"], STANDOFF))
        job["index"] = 0
        job["anchored"] = hour
    while job["index"] < len(job["cells"]):
        r, c = job["cells"][job["index"]]
        if not land.burnable[r, c] or fire.state[r, c] != UNBURNED or fire.line[r, c]:
            job["index"] += 1
            continue
        cost = pb.crew_minutes_per_cell(land, r, c)
        if cost is None:
            job["index"] += 1
            continue
        if job["progress"] + 1e-9 < cost:
            return
        job["progress"] -= cost
        fire.line[r, c] = True
        job["index"] += 1


def _unit(sector):
    dx, dy = SECTOR_DIRECTIONS[sector]
    norm = math.hypot(dx, dy)
    return dx / norm, dy / norm


class TimedLineEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, cases: Sequence[pb.LineCase], budgets=(0, 1, 2, 4),
                 min_noop_new_cells: int = 0):
        if not cases:
            raise ValueError("at least one case required")
        budgets = tuple(int(b) for b in budgets)
        if not budgets or any(b < 0 or b > MAX_BUDGET for b in budgets):
            raise ValueError("budgets must lie in [0, 4]")
        if type(min_noop_new_cells) is not int or min_noop_new_cells < 0:
            raise ValueError("min_noop_new_cells must be a non-negative integer")
        self.cases = list(cases)
        self.budgets = budgets
        self.min_noop_new_cells = min_noop_new_cells
        self.action_space = gym.spaces.Discrete(9)
        self.observation_space = gym.spaces.Box(-OBS_BOUND, OBS_BOUND, (FEATURE_DIM,), dtype=np.float32)
        self._done = True
        self._noop_cache = {}
        if min_noop_new_cells:
            small = [c.name for i, c in enumerate(self.cases)
                     if self._noop_reference(i)[0][-1] < min_noop_new_cells]
            if small:
                raise ValueError("no-op growth below %d cells: %s" % (min_noop_new_cells, small))

    # ----------------------------------------------------------------- episode
    def _noop_reference(self, index):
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
        self.fire = pb._start(self.case)
        self.prior = self.case.scar | self.case.front
        self.noop_counts, self.noop_final = self._noop_reference(index)
        self.noop_total = self.noop_counts[-1]
        self.job = None
        self.charged = 0
        self.lines, self.sectors = 0, []
        self.sector_shifts = [0] * 8
        self.sector_line_cells = [0] * 8
        self._done = False
        return self._observation(), self._info()

    def policy_view(self) -> pb.PolicyView:
        """The phase-B policy interface (legal sectors and lagged wind) for scripted rules."""
        if self._done:
            raise RuntimeError("episode is done; call reset")
        return pb._view(self.case, self.fire, self.hour, STANDOFF)

    def legal_sectors(self):
        return pb.legal_sectors(self.fire, self.case.landscape, STANDOFF)

    def action_masks(self) -> np.ndarray:
        mask = np.zeros(9, dtype=bool)
        mask[0] = True
        if not self._done and self.remaining_budget > 0:
            mask[1:] = self.legal_sectors()
        return mask

    def step(self, action):
        if self._done:
            raise RuntimeError("episode is done; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action outside Discrete(9)")
        requested = int(action)
        invalid = not bool(self.action_masks()[requested])
        effective = 0 if invalid else requested
        line_before = int(self.fire.line.sum())
        if effective:
            sector = effective - 1
            cells = pb.sector_cells(self.fire, sector, STANDOFF)
            self.remaining_budget -= 1
            self.lines += 1
            self.sectors.append(sector)
            self.sector_shifts[sector] += 1
            self.job = dict(sector=sector, cells=pb._centre_out(cells), index=0, progress=0.0,
                            anchored=self.hour, left=pb.SHIFT_HOURS * pb.SUBSTEPS_PER_HOUR)
        end = WINDOW_END_HOURS[self.decision_index]
        land = self.case.landscape
        while self.hour < end:
            hour = self.hour
            pb._advance_hour(self.fire, self.case.weather[hour],
                             lambda _sub, job=self.job, hour=hour: _build_substep(job, self.fire, land, hour))
            self.hour += 1
        # A shift lasts exactly this window, so every new line cell belongs to its sector.
        built = int(self.fire.line.sum()) - line_before
        if built < 0 or (built and not effective):
            raise AssertionError("line cells must come from this window's shift")
        if effective:
            self.sector_line_cells[effective - 1] += built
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
        return dict(contract=CONTRACT_VERSION, case=self.case.name, budget=self.initial_budget,
                    remaining_budget=self.remaining_budget, decision=self.decision_index,
                    hour=self.hour, lines=self.lines, sectors=list(self.sectors),
                    sector_shifts=list(self.sector_shifts),
                    sector_line_cells=list(self.sector_line_cells),
                    noop_new_cells=self.noop_total)

    # ------------------------------------------------------------- observation
    def _observation(self) -> np.ndarray:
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
            cells = pb.sector_cells(fire, sector, STANDOFF)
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
        result = np.asarray(values, dtype=np.float32)
        if result.shape != (FEATURE_DIM,) or not np.isfinite(result).all():
            raise AssertionError("invalid timed-line observation")
        return result
