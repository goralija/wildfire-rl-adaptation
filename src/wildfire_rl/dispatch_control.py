"""TASK-054: the ADR-064 ``dispatch`` variant as a Gymnasium environment (ADR-069).

Same decisions, actions, budget, observation and reward contract as
:class:`~wildfire_rl.timed_control.TimedLineEnv` (``timed-line-v1``), so one policy can be
scored on both platforms without changes. Only the execution of an order differs: a
chosen sector dispatches one native 20-person hand crew for a 12 h shift. The crew
spawns at the native staging distance, travels, builds line with native per-cell
progress and retreats by the native LCES rule, steered every 2-minute substep by the
scripted foreman of ``ca_phase_b._DispatchEnv`` (ADR-064). Physics are native.

The episode return equals the charged saved fraction of the frozen phase-B runner
(``ca_phase_b.run_episode``, mode ``dispatch``); a test enforces that bit for bit,
including units lost, close calls and retreats, which are reported in ``info``.
If the native fire goes out early, the remaining decisions simulate nothing and only
no-op is legal, exactly as the frozen runner stops calling the policy.

The frozen ``ca_phase_b`` and ``timed_control`` modules are reused, not modified.
"""
from __future__ import annotations

import math
from typing import Optional

import numpy as np

from . import ca_phase_b as pb
from .line_damage import score_line_damage
from .synthetic_env import MAX_UNITS
from .timed_control import CONTRACT_VERSION as OBSERVATION_CONTRACT
from .timed_control import INVALID_ACTION_COST, WINDOW_END_HOURS, TimedLineEnv

CONTRACT_VERSION = "dispatch-line-v1"
STANDOFF = pb.STANDOFF["dispatch"]
if STANDOFF != pb.STANDOFF["timed"]:  # the shared observation geometry relies on it
    raise ImportError("dispatch and timed standoffs differ; the shared observation is invalid")


class DispatchLineEnv(TimedLineEnv):
    def __init__(self, cases, budgets=(0, 1, 2, 4)):
        super().__init__(cases, budgets)
        if any(b > MAX_UNITS for b in self.budgets):
            raise ValueError("dispatch supports at most %d crews" % MAX_UNITS)
        self.native = None

    @property
    def fire(self):
        return self.native.fire

    # ----------------------------------------------------------------- episode
    def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None):
        options = dict(options or {})
        unknown = set(options) - {"case_index", "budget"}
        if unknown:
            raise ValueError("unsupported reset options: %s" % sorted(unknown))
        # Validate and sample exactly like TimedLineEnv, then build the native episode.
        super(TimedLineEnv, self).reset(seed=seed)
        if "case_index" in options:
            index = options["case_index"]
            if type(index) is not int or not 0 <= index < len(self.cases):
                raise ValueError("case_index outside the case list")
        else:
            index = int(self.np_random.integers(len(self.cases)))
        if "budget" in options:
            budget = options["budget"]
            if type(budget) is not int or budget not in self.budgets:
                raise ValueError("budget must be one of %s" % (self.budgets,))
        else:
            budget = int(self.np_random.choice(self.budgets))
        self.case_index, self.case = index, self.cases[index]
        self.initial_budget = self.remaining_budget = budget
        self.decision_index, self.hour = 0, 0
        self.native = pb._DispatchEnv(STANDOFF, map_shape=self.case.landscape.shape)
        self.native.reset(options={"episode_spec": pb._native_spec(self.case, budget)})
        self.prior = self.case.scar | self.case.front
        self.noop_counts, self.noop_final = self._noop_reference(index)
        self.noop_total = self.noop_counts[-1]
        self.slots = {}
        self.native_done = False
        self.fire_out_early = False
        self.charged = 0
        self.lines, self.sectors = 0, []
        self._done = False
        return self._observation(), self._info()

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
        first = True
        while self.hour < stop and not self.native_done:
            self._end_shifts(self.hour)
            if first and effective:
                sector = effective - 1
                slot = self.lines
                unit = self.native.units[slot]
                unit.arrival_minute = self.hour * 60.0
                job = dict(sector=sector, cells=list(pb.sector_cells(self.fire, sector, STANDOFF)),
                           end=self.hour + pb.SHIFT_HOURS, active=True, anchored=self.hour)
                self.slots[slot] = job
                self.native.jobs[id(unit)] = job
                self.remaining_budget -= 1
                self.lines += 1
                self.sectors.append(sector)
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
        info = super()._info()
        units = self.native.units
        info.update(contract=CONTRACT_VERSION, observation_contract=OBSERVATION_CONTRACT,
                    units_lost=int(sum(u.lost for u in units)),
                    close_calls=int(sum(u.close_calls for u in units)),
                    retreats=int(sum(u.retreats for u in units)),
                    units_active=int(sum(u.active for u in units)),
                    fire_out_early=bool(getattr(self, "fire_out_early", False)))
        return info
