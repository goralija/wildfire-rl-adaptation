"""ADR-074 signal check: the gate functions on synthetic tables with known structure."""
import unittest

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest("NumPy required: %s" % exc)

from wildfire_rl import signal_check as sc


def table(context_matters, n_fires=30, variants=3, seed=0, features=20):
    """Two options; with context, option 1 is better exactly when feature 0 is positive.
    The other features are irrelevant, as most of the real observation would be."""
    rng = np.random.default_rng(seed)
    X, V, F = [], [], []
    for f in range(n_fires):
        x = rng.normal(size=features)
        for _ in range(variants):
            good = 1 if x[0] > 0 else 0
            v = rng.normal(0.02, 0.002, size=2)
            if context_matters:
                v[good] += 0.05
            X.append(x)
            V.append(v)
            F.append("f%d" % f)
    return np.array(X), np.array(V), F


class SignalCheckTests(unittest.TestCase):
    def test_context_dependent_choice_is_found(self):
        X, V, F = table(True)
        out = sc.learnability(X, V, F)
        self.assertTrue(out["passes"])
        self.assertTrue(out["ridge"]["passes"])  # ridge copes with irrelevant features
        self.assertGreater(out["ridge"]["gain"], 0.02)

    def test_pure_noise_does_not_pass(self):
        X, V, F = table(False)
        out = sc.learnability(X, V, F)
        self.assertFalse(out["passes"])
        for learner in ("knn", "ridge"):
            self.assertLess(abs(out[learner]["gain"]), 0.01)

    def test_leave_fire_out_never_sees_the_case_fire(self):
        # one fire where option 0 is hugely better; elsewhere option 1 is slightly better
        V = np.array([[1.0, 0.0]] * 3 + [[0.0, 0.01]] * 9)
        F = ["a"] * 3 + ["b"] * 3 + ["c"] * 3 + ["d"] * 3
        fixed = sc.loo_best_fixed(V, F)
        np.testing.assert_array_equal(fixed[:3], 0.0)  # fire a cannot pick its own winner

    def test_impact_thresholds(self):
        self.assertTrue(sc.impact([0.06] * 8 + [0.0] * 2)["passes"])
        self.assertFalse(sc.impact([0.04] * 10)["passes"])  # median below 5%
        self.assertFalse(sc.impact([0.2] * 7 + [0.0] * 3)["passes"])  # 30% below 1%

    def test_budget_dependence_sign(self):
        V2 = np.array([[0.05, 0.01]] * 12)
        V4 = np.array([[0.05, 0.09]] * 12)
        F = ["f%d" % (i // 3) for i in range(12)]
        out = sc.budget_dependence(V2, V4, F)
        self.assertAlmostEqual(out["gain_of_b4_specific_rule"], 0.04)


if __name__ == "__main__":
    unittest.main()
