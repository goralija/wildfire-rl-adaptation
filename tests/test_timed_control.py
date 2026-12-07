"""TASK-050: the ADR-065 ``timed`` platform as a Gymnasium environment.

Written before the module. The environment must reproduce the frozen phase-B runner
(``ca_phase_b.run_episode(mode="timed")``) exactly: same line masks, and episode
returns equal to the charged saved fraction.
"""
import unittest

try:
    import gymnasium as gym
    import numpy as np
    import scipy  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional NumPy/SciPy/Gym required: %s" % exc)

from wildfire_rl import ca_phase_b as pb
from wildfire_rl.timed_control import (
    CONTRACT_VERSION, FEATURE_DIM, GLOBAL_FEATURES, SECTOR_FEATURES, TimedLineEnv,
)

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
        sector = policy(env.policy_view()) if env.remaining_budget > 0 else None
        action = 0 if sector is None else sector + 1
        obs, reward, done, truncated, info = env.step(action)
        total += reward
        steps += 1
        assert not truncated
    return total, info, steps


class ReproductionTests(unittest.TestCase):
    def test_returns_and_lines_match_the_frozen_phase_b_runner(self):
        env = TimedLineEnv(cases())
        for index, case in enumerate(cases()):
            for budget in (1, 2, 4):
                for name in ("sector0", "sector3", "downwind"):
                    total, info, steps = play(env, index, budget, pb.make_policy(name))
                    ref = pb.run_episode(case, "timed", pb.make_policy(name), budget,
                                         keep_masks=True)
                    self.assertEqual(steps, 4)
                    self.assertAlmostEqual(total, ref["charged_saved_fraction"], places=12)
                    np.testing.assert_array_equal(env.fire.line, ref["line_mask"])
                    np.testing.assert_array_equal(env.fire.ever_burned, ref["burned_mask"])
                    self.assertEqual(info["charged_damage_cells"], ref["charged_damage_cells"])

    def test_reproduces_a_committed_adr065_case(self):
        import json
        from pathlib import Path
        report = json.loads((Path(__file__).resolve().parents[1] / "reports" / "synthetic" /
                             "ca-phase-b-comparison-v1.json").read_text(encoding="utf-8"))
        case = pb.make_synthetic_case(70000)  # 256 x 256, the frozen phase-B setting
        stored = report["per_case"][case.name]["saved_fraction"]["timed"]
        env = TimedLineEnv([case])
        for budget in (1, 2, 4):
            total, _, _ = play(env, 0, budget, pb.make_policy("downwind"))
            self.assertAlmostEqual(round(total, 6), stored[str(budget)]["downwind"], places=6)

    def test_noop_return_is_zero_and_the_tail_is_simulated(self):
        env = TimedLineEnv(cases())
        total, info, steps = play(env, 0, 2, pb.make_policy("noop"))
        self.assertAlmostEqual(total, 0.0, places=12)
        self.assertEqual(env.fire.substep, pb.TOTAL_HOURS * pb.SUBSTEPS_PER_HOUR)
        self.assertEqual(info["saved_fraction"], 0.0)


class ContractTests(unittest.TestCase):
    def test_spaces_and_observation(self):
        env = TimedLineEnv(cases())
        obs, info = env.reset(options={"case_index": 0, "budget": 2})
        self.assertEqual(env.action_space, gym.spaces.Discrete(9))
        self.assertEqual(obs.shape, (FEATURE_DIM,))
        self.assertTrue(env.observation_space.contains(obs))
        self.assertTrue(np.isfinite(obs).all())
        self.assertEqual(info["contract"], CONTRACT_VERSION)
        self.assertEqual(info["budget"], 2)

    def test_budget_masks_and_invalid_actions_fall_back_to_noop(self):
        env = TimedLineEnv(cases())
        env.reset(options={"case_index": 0, "budget": 0})
        self.assertEqual(env.action_masks().tolist(), [True] + [False] * 8)
        _, reward, _, _, info = env.step(3)
        self.assertTrue(info["invalid_action"])
        self.assertEqual(info["effective_action"], 0)
        self.assertAlmostEqual(reward, -0.01, places=12)

    def test_budget_is_spent_once_per_line(self):
        env = TimedLineEnv(cases())
        env.reset(options={"case_index": 0, "budget": 1})
        legal = np.flatnonzero(env.action_masks()[1:])
        self.assertTrue(len(legal))
        _, _, _, _, info = env.step(int(legal[0]) + 1)
        self.assertEqual(info["remaining_budget"], 0)
        self.assertFalse(env.action_masks()[1:].any())

    def test_reset_is_deterministic_and_validates_options(self):
        env = TimedLineEnv(cases())
        a, _ = env.reset(options={"case_index": 1, "budget": 4})
        b, _ = env.reset(options={"case_index": 1, "budget": 4})
        np.testing.assert_array_equal(a, b)
        with self.assertRaises(ValueError):
            env.reset(options={"budget": 3})
        with self.assertRaises(ValueError):
            env.reset(options={"case_index": 5})
        with self.assertRaises(ValueError):
            env.reset(options={"colour": "red"})

    def test_random_reset_samples_cases_and_budgets(self):
        env = TimedLineEnv(cases(), budgets=(1, 4))
        seen = set()
        env.reset(seed=3)
        for _ in range(20):
            _, info = env.reset()
            seen.add((info["case"], info["budget"]))
        self.assertGreater(len(seen), 1)
        self.assertTrue(all(b in (1, 4) for _, b in seen))

    def test_step_after_done_is_refused(self):
        env = TimedLineEnv(cases())
        play(env, 0, 1, pb.make_policy("noop"))
        with self.assertRaises(RuntimeError):
            env.step(0)

    def test_gymnasium_checker_passes(self):
        from gymnasium.utils.env_checker import check_env
        check_env(TimedLineEnv(cases()), skip_render_check=True)

    def test_numpy_integer_options_are_accepted_and_bools_refused(self):
        env = TimedLineEnv(cases())
        a, _ = env.reset(options={"case_index": np.int64(1), "budget": np.int32(4)})
        b, _ = env.reset(options={"case_index": 1, "budget": 4})
        np.testing.assert_array_equal(a, b)
        with self.assertRaises(ValueError):
            env.reset(options={"case_index": True, "budget": 4})
        with self.assertRaises(ValueError):
            env.reset(options={"case_index": 0, "budget": 1.0})

    def test_policy_view_after_the_episode_is_refused(self):
        env = TimedLineEnv(cases())
        play(env, 0, 1, pb.make_policy("noop"))
        with self.assertRaises(RuntimeError):
            env.policy_view()


class ObservationHistoryTests(unittest.TestCase):
    """Contract v2 (review 2026-12-07): the observation shows what was already done."""

    def sector_block(self, obs, sector):
        start = GLOBAL_FEATURES + sector * SECTOR_FEATURES
        return obs[start:start + SECTOR_FEATURES]

    def test_layout_is_ten_global_and_eight_per_sector(self):
        self.assertEqual(CONTRACT_VERSION, "timed-line-v2")
        self.assertEqual((GLOBAL_FEATURES, SECTOR_FEATURES, FEATURE_DIM), (10, 8, 74))

    def test_history_starts_empty_and_records_shifts_and_cells_per_sector(self):
        env = TimedLineEnv(cases())
        obs, _ = env.reset(options={"case_index": 0, "budget": 4})
        self.assertEqual(obs[9], 0.0)
        for sector in range(8):
            self.assertEqual(self.sector_block(obs, sector)[6:].tolist(), [0.0, 0.0])
        sector = int(np.flatnonzero(env.action_masks()[1:])[0])
        obs, _, _, _, info = env.step(sector + 1)
        built = int(env.fire.line.sum())
        self.assertGreater(built, 0)
        self.assertEqual(env.sector_line_cells[sector], built)
        self.assertAlmostEqual(float(obs[9]), np.log1p(built) / np.log1p(200.0), places=6)
        shifts, cells = self.sector_block(obs, sector)[6:]
        self.assertAlmostEqual(float(shifts), 0.25, places=6)
        self.assertAlmostEqual(float(cells), min(np.log1p(built) / np.log1p(50.0), 3.0), places=6)
        for other in set(range(8)) - {sector}:
            self.assertEqual(self.sector_block(obs, other)[6:].tolist(), [0.0, 0.0])
        self.assertEqual(info["sector_shifts"][sector], 1)
        obs, _, _, _, _ = env.step(0)  # a no-op window builds nothing new
        self.assertEqual(int(env.fire.line.sum()), built)
        self.assertEqual(sum(env.sector_line_cells), built)

    def test_history_attributes_every_line_cell_to_its_shift(self):
        env = TimedLineEnv(cases())
        for index in range(len(cases())):
            env.reset(options={"case_index": index, "budget": 4})
            done = False
            while not done:
                legal = np.flatnonzero(env.action_masks()[1:])
                action = int(legal[-1]) + 1 if len(legal) else 0
                _, _, done, _, info = env.step(action)
            self.assertEqual(sum(env.sector_line_cells), int(env.fire.line.sum()))
            self.assertEqual(sum(env.sector_shifts), info["lines"])

    def test_observation_does_not_depend_on_the_noop_reference(self):
        env = TimedLineEnv(cases())
        first = []
        env.reset(options={"case_index": 0, "budget": 2})
        for action in (0, 0, 0, 0):
            obs, _, _, _, _ = env.step(action)
            first.append(obs)
        counts, final = env._noop_cache[0]
        env._noop_cache[0] = ([c + 7 for c in counts], ~final)  # a different privileged reference
        env.reset(options={"case_index": 0, "budget": 2})
        for action, expected in zip((0, 0, 0, 0), first):
            obs, _, _, _, _ = env.step(action)
            np.testing.assert_array_equal(obs, expected)


class CaseFilterTests(unittest.TestCase):
    def test_minimum_noop_growth_is_checked_at_construction(self):
        env = TimedLineEnv(cases(), min_noop_new_cells=1)
        self.assertEqual(len(env.cases), 2)
        with self.assertRaisesRegex(ValueError, "no-op growth"):
            TimedLineEnv(cases(), min_noop_new_cells=10 ** 6)
        with self.assertRaises(ValueError):
            TimedLineEnv(cases(), min_noop_new_cells=-1)


class TrainingReadinessTests(unittest.TestCase):
    def test_vectorized_rollout_with_random_actions(self):
        from gymnasium.vector import SyncVectorEnv
        vec = SyncVectorEnv([lambda: TimedLineEnv(cases()) for _ in range(2)])
        obs, _ = vec.reset(seed=5)
        self.assertEqual(obs.shape, (2, FEATURE_DIM))
        rng = np.random.default_rng(0)
        for _ in range(10):
            obs, reward, done, truncated, _ = vec.step(rng.integers(0, 9, size=2))
            self.assertEqual(obs.shape, (2, FEATURE_DIM))
            self.assertTrue(np.isfinite(reward).all())
            self.assertFalse(truncated.any())
        vec.close()

    def test_maskable_ppo_smoke(self):
        try:
            from sb3_contrib import MaskablePPO
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        env = TimedLineEnv(cases(), budgets=(1, 2))
        model = MaskablePPO("MlpPolicy", env, n_steps=8, batch_size=8, n_epochs=1, seed=0,
                            device="cpu", verbose=0)
        model.learn(total_timesteps=16)
        obs, _ = env.reset(options={"case_index": 0, "budget": 1})
        action, _ = model.predict(obs, action_masks=env.action_masks(), deterministic=True)
        self.assertTrue(env.action_masks()[int(action)])


if __name__ == "__main__":
    unittest.main()
