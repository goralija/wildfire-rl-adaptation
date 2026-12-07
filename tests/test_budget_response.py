"""TASK-053: budget-response check on the ADR-065 platform (ADR-067).

Written before the module. The check reuses the frozen phase-B runner
(``ca_phase_b.run_episode``) and adds only sequence policies, oracles over
sequences and a cross-seed evaluation of the chosen plan.
"""
import unittest

try:
    import numpy as np
    import scipy  # noqa: F401
    import gymnasium  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional NumPy/SciPy/Gym required: %s" % exc)

import importlib.util
import json
from pathlib import Path

from wildfire_rl import budget_response as br
from wildfire_rl import ca_phase_b as pb

ROOT = Path(__file__).resolve().parents[1]


def load_runner():
    path = ROOT / "scripts" / "run_budget_response_check.py"
    spec = importlib.util.spec_from_file_location("run_budget_response_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

_CASE = {}


def small_case():
    if "a" not in _CASE:
        _CASE["a"] = pb.make_synthetic_case(70001, shape=(64, 64))
    return _CASE["a"]


def frac(out):
    return out["charged_saved_fraction"]


class SequencePolicyTests(unittest.TestCase):
    def test_constant_sequence_equals_the_fixed_sector_policy(self):
        case = small_case()
        noop = pb.noop_final(case)
        for budget in (1, 2, 4):
            for k in (0, 5):
                seq = pb.run_episode(case, "timed", br.sequence_policy((k,) * budget), budget,
                                     noop=noop, keep_masks=True)
                fixed = pb.run_episode(case, "timed", pb.make_policy("sector%d" % k), budget,
                                       noop=noop, keep_masks=True)
                np.testing.assert_array_equal(seq["line_mask"], fixed["line_mask"])
                self.assertEqual(seq["charged_damage_cells"], fixed["charged_damage_cells"])

    def test_sequence_plays_its_sectors_in_order_and_skips_illegal_ones(self):
        legal = [True] * 8
        policy = br.sequence_policy((2, 6))
        self.assertEqual(policy(pb.PolicyView(legal, 0.0, 0)), 2)
        blocked = list(legal)
        blocked[6] = False
        self.assertIsNone(policy(pb.PolicyView(blocked, 0.0, 1)))  # waits, keeps its place
        self.assertEqual(policy(pb.PolicyView(legal, 0.0, 2)), 6)
        self.assertIsNone(policy(pb.PolicyView(legal, 0.0, 3)))  # sequence exhausted

    def test_each_call_returns_a_fresh_policy(self):
        a = br.sequence_policy((1,))
        self.assertEqual(a(pb.PolicyView([True] * 8, 0.0, 0)), 1)
        b = br.sequence_policy((1,))
        self.assertEqual(b(pb.PolicyView([True] * 8, 0.0, 0)), 1)

    def test_unused_budget_equals_the_shorter_budget(self):
        case = small_case()
        noop = pb.noop_final(case)
        short = pb.run_episode(case, "timed", br.sequence_policy((3, 1)), 2, noop=noop)
        long = pb.run_episode(case, "timed", br.sequence_policy((3, 1)), 4, noop=noop)
        self.assertEqual(short["charged_damage_cells"], long["charged_damage_cells"])

    def test_unused_budget_equals_the_shorter_budget_in_dispatch(self):
        # The descriptive dispatch stage (ADR-068) relies on the same invariant.
        case = small_case()
        noop = pb.noop_final(case)
        short = pb.run_episode(case, "dispatch", br.sequence_policy((3, 1)), 2, noop=noop,
                               keep_masks=True)
        long = pb.run_episode(case, "dispatch", br.sequence_policy((3, 1)), 4, noop=noop,
                              keep_masks=True)
        self.assertEqual(short["charged_damage_cells"], long["charged_damage_cells"])
        np.testing.assert_array_equal(short["line_mask"], long["line_mask"])
        np.testing.assert_array_equal(short["burned_mask"], long["burned_mask"])
        self.assertEqual(short["close_calls"], long["close_calls"])


    def test_capped_policy_plan_keeps_its_number_of_shifts(self):
        case = small_case()
        plan = {"type": "policy", "name": "downwind", "shifts": 1}
        out = pb.run_episode(case, "timed", br.plan_policy(plan), 4)
        self.assertEqual(out["lines_dispatched"], 1)


class OracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = small_case()
        cls.result = br.evaluate_case(cls.case, "timed")

    def test_record_layout(self):
        r = self.result
        self.assertEqual(len(r["b1"]), 9)            # 8 sectors + downwind
        self.assertEqual(len(r["b2"]), 64 + 1)       # every ordered pair + downwind
        self.assertIn("downwind", r["b4"])
        for k in range(8):
            self.assertIn("sector%d" % k, r["b4"])
        self.assertTrue(2 <= len(r["greedy_b4_plan"]) <= 4)  # stop is allowed

    def test_oracles_are_monotone_in_budget(self):
        o = self.result["oracle"]
        self.assertGreaterEqual(o["2"], o["1"] - 1e-12)
        self.assertGreaterEqual(o["4"], o["2"] - 1e-12)

    def test_exhaustive_b2_covers_the_fixed_sectors(self):
        r = self.result
        best_fixed_b2 = max(r["b2"]["%d,%d" % (k, k)] for k in range(8))
        self.assertGreaterEqual(r["oracle"]["2"], best_fixed_b2 - 1e-12)

    def test_greedy_b4_is_no_worse_than_fixed_b4(self):
        r = self.result
        best_fixed_b4 = max(r["b4"]["sector%d" % k] for k in range(8))
        self.assertGreaterEqual(r["oracle"]["4"], best_fixed_b4 - 1e-12)

    def test_cross_seed_scores_the_chosen_plans_on_another_seed(self):
        r = self.result
        alt = pb.with_other_seed(self.case)
        self.assertNotEqual(alt.seed, self.case.seed)
        for b in ("1", "2", "4"):
            plan = r["chosen_plan"][b]
            out = pb.run_episode(alt, "timed", br.plan_policy(plan), int(b))
            self.assertAlmostEqual(r["cross_seed"][b], frac(out), places=12)

    def test_evaluation_is_deterministic(self):
        again = br.evaluate_case(self.case, "timed")
        self.assertEqual(again["oracle"], self.result["oracle"])
        self.assertEqual(again["cross_seed"], self.result["cross_seed"])


class CaseSelectionTests(unittest.TestCase):
    def test_large_case_filter_depends_only_on_noop_growth(self):
        case, info = br.make_large_case(70001, shape=(64, 64), min_growth_cells=30, max_attempts=16)
        self.assertGreaterEqual(info["noop_new_cells"], 30)
        grown = int((pb.noop_final(case).ever_burned & ~(case.scar | case.front)).sum())
        self.assertEqual(grown, info["noop_new_cells"])

    def test_impossible_threshold_is_reported_not_replaced(self):
        case, info = br.make_large_case(70001, shape=(64, 64), min_growth_cells=10 ** 6, max_attempts=2)
        self.assertIsNone(case)
        self.assertIn("no growing synthetic fire", info["excluded"])


class SpreadVariantTests(unittest.TestCase):
    """Fresh spread seeds for TASK-051 (review 2026-12-07)."""

    def test_variant_keeps_the_fire_and_changes_only_seed_and_name(self):
        case = small_case()
        v = br.spread_variant(case, "TASK051-train", 0)
        self.assertNotEqual(v.seed, case.seed)
        self.assertEqual(v.name, case.name + "@TASK051-train:0")
        np.testing.assert_array_equal(v.landscape.fuel, case.landscape.fuel)
        np.testing.assert_array_equal(v.front, case.front)
        np.testing.assert_array_equal(v.scar, case.scar)
        self.assertEqual(v.weather, case.weather)
        self.assertEqual(v.params, case.params)

    def test_variants_are_deterministic_and_distinct(self):
        case = small_case()
        seeds = [br.spread_variant(case, "TASK051-train", k).seed for k in range(5)]
        self.assertEqual(seeds, [br.spread_variant(case, "TASK051-train", k).seed for k in range(5)])
        self.assertEqual(len(set(seeds)), 5)
        other = br.spread_variant(case, "TASK051-eval", 0).seed
        self.assertNotIn(other, seeds)
        self.assertNotIn(pb.with_other_seed(case).seed, seeds + [other])
        self.assertTrue(all(0 <= s < 2 ** 31 for s in seeds))

    def test_salts_already_used_are_refused(self):
        case = small_case()
        for salt in ("TASK048-alt", "TASK040", "", "a:b"):
            with self.assertRaises(ValueError):
                br.spread_variant(case, salt, 0)
        with self.assertRaises(ValueError):
            br.spread_variant(case, "TASK051-train", -1)


class ReportTests(unittest.TestCase):
    def test_growth_summary_uses_the_true_median(self):
        runner = load_runner()
        self.assertEqual(runner.growth_summary([4, 1, 3, 2]), dict(median=2.5, min=1, max=4))
        self.assertEqual(runner.growth_summary([5, 1, 3]), dict(median=3.0, min=1, max=5))

    def test_committed_report_median_is_corrected_in_the_text(self):
        # The committed report (run before the fix) stores the upper middle element of
        # 36 values; the true median of its own per-case values is 1366 (ADR-068 note).
        report = json.loads((ROOT / "reports" / "synthetic" / "budget-response-check-v1.json")
                            .read_text(encoding="utf-8"))
        timed = report["stages"]["timed"]
        values = [c["noop_new_cells"] for c in timed["per_case"].values()]
        self.assertEqual(len(values), 36)
        self.assertEqual(load_runner().growth_summary(values)["median"], 1366.0)
        self.assertEqual(timed["noop_new_cells"]["median"], 1465.0)


class SummaryTests(unittest.TestCase):
    def test_rule_needs_positive_lower_bound_and_minimum_effect(self):
        rule = dict(min_effect=0.02)
        self.assertTrue(br.responds_to_budget([0.03] * 20 + [0.02] * 20, **rule)["responds"])
        self.assertFalse(br.responds_to_budget([0.01] * 40, **rule)["responds"])
        mixed = br.responds_to_budget([0.2, -0.2] * 10, **rule)
        self.assertFalse(mixed["responds"])

    def test_decision_order_timed_then_dispatch(self):
        yes, no = dict(responds=True), dict(responds=False)
        self.assertEqual(br.decide({"timed": yes})["choice"], "timed")
        self.assertEqual(br.decide({"timed": no, "dispatch": yes})["choice"], "propose dispatch")
        self.assertEqual(br.decide({"timed": no, "dispatch": no})["choice"], "none")
        self.assertEqual(br.decide({"timed": no})["choice"], "run dispatch")


if __name__ == "__main__":
    unittest.main()
