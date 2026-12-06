"""TASK-054: the ADR-064 ``dispatch`` variant as a Gymnasium environment (ADR-069).

Written before the module. The environment must reproduce the frozen phase-B runner
(``ca_phase_b.run_episode(mode="dispatch")``) exactly. It is standalone: it must not
need the TASK-050 ``timed`` environment, so the two can be reviewed as alternatives.
"""
import unittest

try:
    import gymnasium as gym
    import numpy as np
    import scipy  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional NumPy/SciPy/Gym required: %s" % exc)

from wildfire_rl import ca_phase_b as pb
from wildfire_rl.dispatch_control import CONTRACT_VERSION, DispatchLineEnv

_CASES = {}


def cases():
    if not _CASES:
        _CASES["a"] = pb.make_synthetic_case(70001, shape=(64, 64))
        _CASES["b"] = pb.make_synthetic_case(70002, shape=(64, 64))
    return [_CASES["a"], _CASES["b"]]


def play(env, case_index, budget, policy):
    obs, info = env.reset(options={"case_index": case_index, "budget": budget})
    total, done, steps = 0.0, False, 0
    while not done:
        sector = policy(env.policy_view()) if env.remaining_budget > 0 and env.action_masks()[1:].any() else None
        action = 0 if sector is None else sector + 1
        obs, reward, done, truncated, info = env.step(action)
        total += reward
        steps += 1
        assert not truncated
    return total, info, steps


class ReproductionTests(unittest.TestCase):
    def test_returns_lines_and_safety_match_the_frozen_runner(self):
        env = DispatchLineEnv(cases())
        for index, case in enumerate(cases()):
            for budget in (1, 2, 4):
                for name in ("sector0", "sector3", "downwind"):
                    total, info, steps = play(env, index, budget, pb.make_policy(name))
                    ref = pb.run_episode(case, "dispatch", pb.make_policy(name), budget,
                                         keep_masks=True)
                    self.assertEqual(steps, 4)
                    self.assertAlmostEqual(total, ref["charged_saved_fraction"], places=12)
                    np.testing.assert_array_equal(env.fire.line, ref["line_mask"])
                    np.testing.assert_array_equal(env.fire.ever_burned, ref["burned_mask"])
                    self.assertEqual(info["charged_damage_cells"], ref["charged_damage_cells"])
                    for key in ("units_lost", "close_calls", "retreats"):
                        self.assertEqual(info[key], ref[key], key)
                    self.assertEqual(info["lines"], ref["lines_dispatched"])

    def test_reproduces_a_committed_adr065_case(self):
        import json
        from pathlib import Path
        report = json.loads((Path(__file__).resolve().parents[1] / "reports" / "synthetic" /
                             "ca-phase-b-comparison-v1.json").read_text(encoding="utf-8"))
        case = pb.make_synthetic_case(70000)
        stored = report["per_case"][case.name]["saved_fraction"]["dispatch"]
        env = DispatchLineEnv([case])
        for budget in (1, 2, 4):
            total, _, _ = play(env, 0, budget, pb.make_policy("downwind"))
            self.assertAlmostEqual(round(total, 6), stored[str(budget)]["downwind"], places=6)

    def test_noop_return_is_zero(self):
        env = DispatchLineEnv(cases())
        total, info, steps = play(env, 0, 2, pb.make_policy("noop"))
        self.assertAlmostEqual(total, 0.0, places=12)
        self.assertEqual(info["saved_fraction"], 0.0)
        self.assertEqual(info["close_calls"], 0)


class ContractTests(unittest.TestCase):
    def test_spaces_and_observation_layout(self):
        env = DispatchLineEnv(cases())
        self.assertEqual(env.action_space, gym.spaces.Discrete(9))
        self.assertEqual(env.observation_space.shape, (57,))
        obs, info = env.reset(options={"case_index": 0, "budget": 2})
        self.assertEqual(info["contract"], CONTRACT_VERSION)
        self.assertEqual(obs.dtype, np.float32)
        self.assertTrue(env.observation_space.contains(obs))
        self.assertAlmostEqual(float(obs[0]), 0.5)  # remaining budget / 4
        self.assertAlmostEqual(float(obs[1]), 0.5)  # initial budget / 4
        self.assertEqual(float(obs[2]), 0.0)        # decision index / 4
        legal = obs[9::6].astype(bool)              # first feature of each sector block
        np.testing.assert_array_equal(legal, env.action_masks()[1:])
        other, _ = env.reset(options={"case_index": 0, "budget": 4})
        np.testing.assert_array_equal(obs[2:], other[2:])  # only the budget features differ

    def test_module_does_not_import_the_timed_environment(self):
        import os
        import subprocess
        import sys
        from pathlib import Path
        env = dict(os.environ, PYTHONPATH=str(Path(pb.__file__).resolve().parents[1]))
        code = ("import sys, wildfire_rl.dispatch_control; "
                "sys.exit(int('wildfire_rl.timed_control' in sys.modules))")
        self.assertEqual(subprocess.call([sys.executable, "-c", code], env=env), 0)

    def test_budget_masks_and_invalid_actions_fall_back_to_noop(self):
        env = DispatchLineEnv(cases())
        env.reset(options={"case_index": 0, "budget": 0})
        self.assertEqual(env.action_masks().tolist(), [True] + [False] * 8)
        _, reward, _, _, info = env.step(3)
        self.assertTrue(info["invalid_action"])
        self.assertEqual(info["effective_action"], 0)
        self.assertAlmostEqual(reward, -0.01, places=12)

    def test_budget_is_spent_once_per_crew(self):
        env = DispatchLineEnv(cases())
        env.reset(options={"case_index": 0, "budget": 1})
        legal = np.flatnonzero(env.action_masks()[1:])
        self.assertTrue(len(legal))
        _, _, _, _, info = env.step(int(legal[0]) + 1)
        self.assertEqual(info["remaining_budget"], 0)
        self.assertEqual(info["lines"], 1)
        self.assertFalse(env.action_masks()[1:].any())

    def test_reset_is_deterministic_and_validates_options(self):
        env = DispatchLineEnv(cases())
        a, _ = env.reset(options={"case_index": 1, "budget": 4})
        b, _ = env.reset(options={"case_index": 1, "budget": 4})
        np.testing.assert_array_equal(a, b)
        with self.assertRaises(ValueError):
            env.reset(options={"budget": 3})
        with self.assertRaises(ValueError):
            env.reset(options={"case_index": 5})

    def test_step_after_done_is_refused(self):
        env = DispatchLineEnv(cases())
        play(env, 0, 1, pb.make_policy("noop"))
        with self.assertRaises(RuntimeError):
            env.step(0)

    def test_gymnasium_checker_passes(self):
        from gymnasium.utils.env_checker import check_env
        check_env(DispatchLineEnv(cases()), skip_render_check=True)


if __name__ == "__main__":
    unittest.main()
