"""TASK-048 phase B: three line-control variants on one shared CA case (ADR-064).

Written before the module. The variants are opt-in and leave every existing
environment unchanged; ``instant`` must reproduce the merged CA bridge exactly.
"""
import math
import unittest

try:
    import numpy as np
    import scipy  # noqa: F401
    import gymnasium  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional NumPy/SciPy/Gym required: %s" % exc)

import importlib.util
from pathlib import Path

from wildfire_rl import ca_phase_b as pb
from wildfire_rl.synthetic_ca import Landscape, SpreadParams, Weather
from wildfire_rl.synthetic_env import HAND_CREW, UNIT_TYPES

DIAGNOSTIC = Path(__file__).resolve().parents[1] / "scripts" / "diagnose_timed_idle_carryover.py"


def load_diagnostic():
    spec = importlib.util.spec_from_file_location("diagnose_timed_idle_carryover", DIAGNOSTIC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def flat_case(fuel_code=8, shape=(64, 64), hours=pb.TOTAL_HOURS, wind=1.0, seed=31):
    fuel = np.full(shape, fuel_code)
    front = np.zeros(shape, bool)
    front[shape[0] // 2, shape[1] // 2] = True
    weather = tuple(Weather(wind, 90.0, 0.08, float((13 + h) % 24)) for h in range(hours))
    return pb.LineCase(name="flat", landscape=Landscape(fuel, np.zeros(shape)),
                       scar=np.zeros(shape, bool), front=front, weather=weather,
                       seed=seed, params=SpreadParams(spot_rate=0.0))


class CaseAndNoopTests(unittest.TestCase):
    def test_synthetic_case_is_reproducible_and_grows(self):
        a = pb.make_synthetic_case(70001, shape=(64, 64))
        b = pb.make_synthetic_case(70001, shape=(64, 64))
        self.assertEqual(a.name, b.name)
        np.testing.assert_array_equal(a.front, b.front)
        self.assertEqual(len(a.weather), pb.TOTAL_HOURS)
        noop = pb.noop_final(a)
        grown = int((noop.ever_burned & ~(a.scar | a.front)).sum())
        self.assertGreaterEqual(grown, pb.MIN_NOOP_GROWTH_CELLS)

    def test_aligned_wind_adjustment_scales_synthetic_wind(self):
        low = pb.make_synthetic_case(70001, shape=(64, 64), wind_adjustment=0.1)
        self.assertEqual(pb.ALIGNED_WIND_ADJUSTMENT, 0.1)
        self.assertTrue(all(w.wind_midflame_m_s < 15 * 0.1 + 1e-9 for w in low.weather))

    def test_budget_zero_is_the_noop_in_every_mode(self):
        case = flat_case()
        for mode in pb.MODES:
            out = pb.run_episode(case, mode, pb.make_policy("downwind"), budget=0)
            self.assertEqual(out["charged_damage_cells"], out["noop_new_cells"], mode)
            self.assertEqual(out["lines_dispatched"], 0)
            self.assertEqual(out["line_cells"], 0)

    def test_dispatch_noop_uses_the_same_common_random_numbers(self):
        case = pb.make_synthetic_case(70002, shape=(64, 64))
        ours = pb.noop_final(case).ever_burned
        native = pb.native_noop_final(case).ever_burned
        np.testing.assert_array_equal(ours, native)


class InstantReproducesBridgeTests(unittest.TestCase):
    def test_instant_without_tail_matches_the_merged_bridge(self):
        from wildfire_rl.paired_simulators import CABridgeEnv
        fuel = np.full((256, 256), 8, dtype=np.int16)
        front = np.zeros(fuel.shape, bool)
        front[128, 128] = True
        hourly = [Weather(1.0, 90.0, 0.08, float((13 + h) % 24)) for h in range(48)]
        observed = [{"wind_direction_degrees_clockwise_north_to": 90.0,
                     "wind_speed_midflame_ft_per_min_proxy": 200.0,
                     "fuel_moisture_fraction_proxy": 0.08}] * 4
        bridge = CABridgeEnv({"scenario_id": "x", "split": "train", "fuel": fuel,
                              "elevation": np.zeros(fuel.shape),
                              "scar": np.zeros(fuel.shape, bool), "front": front},
                             hourly, observed, seed=17)
        bridge.reset()
        for action in (3, 0, 0, 0):
            bridge.step(action)
        case = pb.LineCase(name="x", landscape=Landscape(fuel, np.zeros(fuel.shape)),
                           scar=np.zeros(fuel.shape, bool), front=front,
                           weather=tuple(hourly) + tuple(hourly[-1:]) * 12, seed=17,
                           params=SpreadParams())
        out = pb.run_episode(case, "instant", pb.make_policy("sector2"), budget=1,
                             tail_hours=0, keep_masks=True)
        np.testing.assert_array_equal(out["line_mask"], bridge.fire.line)
        np.testing.assert_array_equal(out["burned_mask"], bridge.fire.ever_burned)


class TimedBuildTests(unittest.TestCase):
    def test_timed_line_grows_at_one_crew_rate(self):
        case = flat_case(fuel_code=8, wind=0.0)
        instant = pb.run_episode(case, "instant", pb.make_policy("sector0"), budget=1)
        timed = pb.run_episode(case, "timed", pb.make_policy("sector0"), budget=1)
        minutes = pb.CELL_SIZE_M / UNIT_TYPES[HAND_CREW].line_m_per_min(8, 0.0)
        self.assertEqual(instant["line_cells"], 7)
        self.assertLessEqual(timed["line_cells"], math.floor(pb.SHIFT_HOURS * 60 / minutes))
        self.assertGreaterEqual(timed["line_cells"], 1)
        self.assertEqual(timed["lines_dispatched"], 1)

    def test_timed_never_marks_burning_or_burned_cells(self):
        case = flat_case(fuel_code=1, wind=3.0)
        out = pb.run_episode(case, "timed", pb.make_policy("sector2"), budget=4,
                             keep_masks=True)
        initial = case.scar | case.front
        self.assertFalse((out["line_mask"] & initial).any())

    def test_budget_counts_shifts(self):
        case = flat_case(fuel_code=1, wind=1.0)
        for budget in (1, 2, 4):
            out = pb.run_episode(case, "timed", pb.make_policy("sector2"), budget=budget)
            self.assertLessEqual(out["lines_dispatched"], budget)

    def test_every_shift_is_used_while_a_sector_stays_legal(self):
        # Fuel 9 on 128x128 keeps the fire burning for 48 h; downwind falls back to the
        # next legal sector, so each budget unit becomes exactly one dispatched shift.
        case = flat_case(fuel_code=9, wind=0.5, shape=(128, 128))
        for budget in (1, 2, 4):
            out = pb.run_episode(case, "timed", pb.make_policy("downwind"), budget=budget)
            self.assertEqual(out["lines_dispatched"], budget)

    def test_work_per_shift_never_exceeds_twelve_crew_hours(self):
        for case in (flat_case(fuel_code=9, wind=0.5, shape=(128, 128)),
                     pb.make_synthetic_case(70001, shape=(64, 64)),
                     pb.make_synthetic_case(70005, shape=(64, 64))):
            for budget in (1, 4):
                out = pb.run_episode(case, "timed", pb.make_policy("downwind"), budget,
                                     keep_masks=True)
                minutes = sum(pb.crew_minutes_per_cell(case.landscape, r, c)
                              for r, c in zip(*np.nonzero(out["line_mask"])))
                self.assertLessEqual(minutes, pb.SHIFT_HOURS * 60 * out["lines_dispatched"] + 1e-6)

    def test_a_built_line_cell_never_burns(self):
        # A cell is lined only while unburned, and a lined cell does not ignite.
        for case in (flat_case(fuel_code=1, wind=3.0),
                     pb.make_synthetic_case(70001, shape=(64, 64))):
            out = pb.run_episode(case, "timed", pb.make_policy("downwind"), budget=4,
                                 keep_masks=True)
            self.assertGreater(out["line_cells"], 0)
            self.assertFalse((out["line_mask"] & out["burned_mask"]).any())


class TimedIdleTimeTests(unittest.TestCase):
    """Review 2026-12-07: the frozen timed clock banks idle crew minutes (documented)."""

    @classmethod
    def setUpClass(cls):
        cls.diag = load_diagnostic()

    def test_diagnostic_copy_reproduces_the_frozen_timed_runner(self):
        for case in (flat_case(fuel_code=2, wind=0.0), pb.make_synthetic_case(70001, shape=(64, 64))):
            noop = pb.noop_final(case)
            for name, budget in (("downwind", 4), ("sector2", 2), ("sector5", 1)):
                frozen = pb.run_episode(case, "timed", pb.make_policy(name), budget, noop=noop,
                                        keep_masks=True)
                copy = self.diag.episode(case, name, budget, noop, bank_idle=True)
                np.testing.assert_array_equal(copy["line_mask"], frozen["line_mask"])
                np.testing.assert_array_equal(copy["burned_mask"], frozen["burned_mask"])
                self.assertEqual(copy["charged_saved_fraction"], frozen["charged_saved_fraction"])

    def test_frozen_runner_banks_idle_minutes_until_the_reanchor(self):
        case = pb.make_synthetic_case(70001, shape=(64, 64))
        noop = pb.noop_final(case)
        banked = self.diag.episode(case, "downwind", 4, noop, bank_idle=True)
        lost = self.diag.episode(case, "downwind", 4, noop, bank_idle=False)
        self.assertGreater(banked["idle_minutes"], 0)
        self.assertGreaterEqual(banked["line_cells"], lost["line_cells"])


class DispatchTests(unittest.TestCase):
    def test_dispatched_crew_travels_builds_and_ends_its_shift(self):
        case = flat_case(fuel_code=1, wind=0.0, shape=(64, 64))
        out = pb.run_episode(case, "dispatch", pb.make_policy("sector0"), budget=1,
                             keep_masks=True)
        self.assertEqual(out["lines_dispatched"], 1)
        self.assertGreaterEqual(out["line_cells"], 1)
        self.assertEqual(out["units_lost"], 0)
        # This small grass fire dies out within the first shift; the native episode then
        # ends early (credits the rest of the no-op) without withdrawing the crew.
        self.assertLess(out["hours_run"], pb.SHIFT_HOURS)

    def test_shift_ends_after_twelve_hours_on_a_long_fire(self):
        case = flat_case(fuel_code=8, wind=0.5, shape=(64, 64))
        out = pb.run_episode(case, "dispatch", pb.make_policy("sector0"), budget=1)
        self.assertGreater(out["hours_run"], pb.SHIFT_HOURS)
        self.assertEqual(out["units_active_at_end"], 0)
        self.assertGreaterEqual(out["line_cells"], 1)

    def test_dispatch_budget_never_exceeds_four_units(self):
        with self.assertRaises(ValueError):
            pb.run_episode(flat_case(), "dispatch", pb.make_policy("sector0"), budget=5)


class PolicyTests(unittest.TestCase):
    def test_downwind_picks_the_sector_closest_to_the_wind_and_falls_back(self):
        # SECTOR_DIRECTIONS: 0=(+x) east, 2=(+y) south, 4=west, 6=north.
        legal = [True] * 8
        self.assertEqual(pb.downwind_sector(90.0, legal), 0)
        self.assertEqual(pb.downwind_sector(180.0, legal), 2)
        self.assertEqual(pb.downwind_sector(0.0, legal), 6)
        legal[0] = False
        self.assertIn(pb.downwind_sector(90.0, legal), (1, 7))
        self.assertIsNone(pb.downwind_sector(90.0, [False] * 8))

    def test_fixed_sector_policy_waits_when_illegal(self):
        policy = pb.make_policy("sector3")
        view = pb.PolicyView(legal=[True, True, True, False] + [True] * 4,
                             wind_to_deg=0.0, decision=0)
        self.assertIsNone(policy(view))
        view = pb.PolicyView(legal=[True] * 8, wind_to_deg=0.0, decision=0)
        self.assertEqual(policy(view), 3)


class AnalysisTests(unittest.TestCase):
    def test_bootstrap_is_deterministic_and_brackets_the_mean(self):
        values = [0.1, 0.2, 0.3, 0.4]
        a = pb.bootstrap_mean_ci(values)
        self.assertEqual(a, pb.bootstrap_mean_ci(values))
        self.assertLessEqual(a[0], 0.25)
        self.assertGreaterEqual(a[1], 0.25)

    def test_headroom_is_per_case_best_minus_best_global(self):
        # Two cases, two actions: each case prefers a different action.
        matrix = np.array([[0.4, 0.0], [0.0, 0.2]])
        self.assertAlmostEqual(pb.headroom(matrix), 0.3 - 0.2)

    def test_decision_rule_prefers_dispatch_when_eligible_and_close(self):
        metrics = {
            "instant": dict(eligible=True, headroom_b1=0.04, seconds=1.0),
            "timed": dict(eligible=True, headroom_b1=0.03, seconds=1.0),
            "dispatch": dict(eligible=True, headroom_b1=0.025, seconds=10.0),
        }
        self.assertEqual(pb.choose_platform(metrics)["choice"], "dispatch")
        metrics["dispatch"]["headroom_b1"] = 0.01
        self.assertEqual(pb.choose_platform(metrics)["choice"], "timed")
        metrics["dispatch"]["eligible"] = metrics["timed"]["eligible"] = False
        self.assertEqual(pb.choose_platform(metrics)["choice"], "instant")
        metrics["instant"]["eligible"] = False
        self.assertEqual(pb.choose_platform(metrics)["choice"], "none")

    def test_dispatch_too_slow_is_not_preferred(self):
        metrics = {
            "instant": dict(eligible=True, headroom_b1=0.02, seconds=1.0),
            "timed": dict(eligible=True, headroom_b1=0.02, seconds=1.0),
            "dispatch": dict(eligible=True, headroom_b1=0.02, seconds=21.0),
        }
        self.assertEqual(pb.choose_platform(metrics)["choice"], "timed")

    def test_alignment_rule_uses_median_relative_change(self):
        self.assertTrue(pb.alignment_required([100, 100, 100], [80, 120, 90]))
        self.assertFalse(pb.alignment_required([100, 100, 100], [99, 101, 100]))
        self.assertFalse(pb.alignment_required([0, 0], [5, 5]))  # no growing base case

    def test_bootstrap_of_no_values_is_undefined(self):
        self.assertEqual(pb.bootstrap_mean_ci([]), (None, None))

    def test_phase_b_choice_turned_on_dispatch_eligibility(self):
        # ADR-065 metrics (report ca-phase-b-comparison-v1.json): dispatch missed
        # eligibility by a lower bound of -0.04 pp. Had it been eligible, the same rule
        # would have chosen it (headroom 63% of timed, cost 2.9x instant).
        metrics = {
            "instant": dict(eligible=True, headroom_b1=0.2348, seconds=0.524),
            "timed": dict(eligible=True, headroom_b1=0.1281, seconds=0.522),
            "dispatch": dict(eligible=False, headroom_b1=0.0808, seconds=1.502),
        }
        self.assertEqual(pb.choose_platform(metrics)["choice"], "timed")
        metrics["dispatch"]["eligible"] = True
        self.assertEqual(pb.choose_platform(metrics)["choice"], "dispatch")

    def test_summarize_computes_the_registered_metrics(self):
        cases = ("a", "b", "c")
        # Case a: sector0 best; case b: sector1 best; case c: only downwind helps a little.
        base = {"a": [0.30, 0.10], "b": [0.05, 0.20], "c": [0.0, 0.0]}
        records = []
        for c in cases:
            for budget in (1, 2, 4):
                for i, policy in enumerate(pb.POLICIES):
                    if policy == "downwind":
                        value = 0.10 * budget if c != "c" else 0.05 * budget
                    else:
                        value = base[c][i] if i < 2 else 0.0
                    records.append(dict(mode="timed", budget=budget, policy=policy, case=c,
                                        charged_saved_fraction=value, seconds=1.0 + i,
                                        line_cells=6 if value else 0,
                                        lines_dispatched=1 if value else 0,
                                        units_lost=0, close_calls=0))
        m = pb.summarize(records, cases, modes=("timed",))["timed"]
        self.assertAlmostEqual(m["best_fixed_mean"]["1"], (0.30 + 0.05) / 3)
        # Oracle per case (sectors and downwind): a 0.30, b 0.20, c 0.05 at B=1; downwind
        # wins everywhere at B=4 (0.40, 0.40, 0.20).
        self.assertAlmostEqual(m["oracle_mean"]["1"], 0.55 / 3)
        self.assertAlmostEqual(m["oracle_mean"]["4"], 1.00 / 3)
        self.assertAlmostEqual(m["downwind_b4_minus_b1"], 0.75 / 3)
        self.assertGreater(m["downwind_b4_minus_b1_ci95"][0], 0)
        self.assertAlmostEqual(m["headroom_b1"], 0.50 / 3 - 0.35 / 3)
        self.assertAlmostEqual(m["line_cells_per_shift_b1"], 6.0)
        self.assertEqual(m["seconds"], 4.5)  # median over the 8 fixed sectors
        self.assertTrue(m["eligible"])

    def test_summarize_requires_a_one_point_effect_for_eligibility(self):
        cases = ("a", "b")
        records = [dict(mode="timed", budget=b, policy=p, case=c,
                        charged_saved_fraction=(0.001 * b if p == "downwind" else 0.0),
                        seconds=1.0, line_cells=1, lines_dispatched=1, units_lost=0, close_calls=0)
                   for c in cases for b in (1, 2, 4) for p in pb.POLICIES]
        m = pb.summarize(records, cases, modes=("timed",))["timed"]
        self.assertGreater(m["downwind_b4_minus_b1_ci95"][0], 0)
        self.assertLess(m["oracle_mean"]["1"], 0.01)
        self.assertFalse(m["eligible"])


class SensitivityTests(unittest.TestCase):
    def test_variants_change_only_their_own_row(self):
        case = flat_case(fuel_code=8)
        case.landscape.fuel[0, 0] = 91
        urban = pb.with_urban_nonfuel(case)
        self.assertFalse(urban.landscape.burnable[0, 0])
        self.assertTrue(case.landscape.burnable[0, 0])
        windy = pb.with_wind_scale(case, 3.0)
        self.assertAlmostEqual(windy.weather[0].wind_midflame_m_s,
                               3.0 * case.weather[0].wind_midflame_m_s)
        self.assertEqual(windy.weather[0].wind_to_deg, case.weather[0].wind_to_deg)
        self.assertNotEqual(pb.with_other_seed(case).seed, case.seed)


if __name__ == "__main__":
    unittest.main()
