"""TASK-048 phase A: characterization of native CA control versus the common-line bridge.

These tests pin the *current* contracts of both backends, as recorded in
docs/research/CA_CONTROL_PARITY.md. They change no behaviour. A failing test here means
a contract moved: update the parity matrix (and a decision record) before the test.
Each test names the parity row (P-xx) it documents.
"""
import unittest

try:
    import gymnasium as gym
    import numpy as np
    import scipy  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional Gym/NumPy/SciPy required: %s" % exc)

from wildfire_rl.ca_controlled import CAObservationV2
from wildfire_rl.common_control import CommonControlEnv
from wildfire_rl.feds_observation_v2 import SimFireObservationV2
from wildfire_rl.paired_simulators import CABridgeEnv
from wildfire_rl.synthetic_ca import (
    CELL_SIZE_M, SUBSTEP_MINUTES, Landscape, SpreadParams, Weather, WeatherSeries,
    damage_weights,
)
from wildfire_rl.synthetic_env import (
    ACTIONS_PER_UNIT, DECISION_MINUTES, HAND_CREW, MAX_UNITS, SUBSTEPS_PER_DECISION,
    TAIL_DECISIONS, UNIT_TYPES, URBAN_WEIGHT, EpisodeSpec, SyntheticSuppressionEnv,
)
from wildfire_rl.synthetic_real_cases import (
    CROP, HORIZON, REAL_WIND_ADJUSTMENT, stable_case_seed,
)

BRIDGE_DECISIONS = 4
BRIDGE_HOURS_PER_DECISION = 12


def bridge_inputs(fuel=None):
    if fuel is None:
        fuel = np.full((256, 256), 8, dtype=np.int16)
    front = np.zeros(fuel.shape, bool)
    front[fuel.shape[0] // 2, fuel.shape[1] // 2] = True
    return {"scenario_id": "parity-fixture", "split": "train", "fuel": fuel,
            "elevation": np.zeros(fuel.shape), "scar": np.zeros(fuel.shape, bool),
            "front": front}


# Simulated (hourly) forcing deliberately differs from the observed (lagged) record.
HOURLY = [Weather(1.0, 90.0, 0.10, 13.0)] * 48
OBSERVED = [{"wind_direction_degrees_clockwise_north_to": 270.0,
             "wind_speed_midflame_ft_per_min_proxy": 600.0,
             "fuel_moisture_fraction_proxy": 0.2}] * 4


def bridge(fuel=None):
    return SimFireObservationV2(CABridgeEnv(bridge_inputs(fuel), HOURLY, OBSERVED, seed=17))


def native_spec(fuel=None, horizon=3, units=((HAND_CREW, 0.0),)):
    if fuel is None:
        fuel = np.full((32, 32), 8)
    front = np.zeros(fuel.shape, bool)
    front[16, 16] = True
    weather = WeatherSeries([Weather(0.5 + i, (40.0 * i) % 360, 0.1, float(i % 24))
                             for i in range(horizon + TAIL_DECISIONS)])
    return EpisodeSpec(landscape=Landscape(np.asarray(fuel), np.zeros(fuel.shape)),
                       weather=weather, scar=np.zeros_like(front), front=front,
                       units=list(units), horizon=horizon, seed=4242,
                       params=SpreadParams(spot_rate=0))


def native(spec=None):
    env = CAObservationV2(SyntheticSuppressionEnv(map_shape=(32, 32)))
    env.reset(options={"episode_spec": spec or native_spec()})
    return env


class DecisionClockParity(unittest.TestCase):
    """P-01 decision interval, P-02 horizon/tail, P-03 early termination."""

    def test_native_decides_hourly_on_two_minute_substeps(self):
        self.assertEqual(DECISION_MINUTES, 60.0)
        self.assertEqual(SUBSTEP_MINUTES, 2.0)
        self.assertEqual(SUBSTEPS_PER_DECISION, 30)
        env = native()
        before = env.unwrapped.fire.substep
        env.step(np.zeros(MAX_UNITS, int))
        self.assertEqual(env.unwrapped.fire.substep - before, 30)

    def test_bridge_decides_every_twelve_hours_on_the_same_substeps(self):
        env = bridge()
        env.reset()
        base = env.unwrapped
        before = base.fire.substep
        env.step(0)
        self.assertEqual(base.fire.substep - before, BRIDGE_HOURS_PER_DECISION * 30)

    def test_native_adds_a_twelve_hour_no_action_tail_after_the_horizon(self):
        self.assertEqual(TAIL_DECISIONS, 12)
        spec = native_spec(horizon=2)
        env = native(spec)
        for _ in range(2):
            _, _, done, _, info = env.step(np.zeros(MAX_UNITS, int))
        self.assertTrue(done)
        self.assertEqual(env.unwrapped.fire.substep, (2 + TAIL_DECISIONS) * 30)
        self.assertEqual(len(env.unwrapped.noop_damage), 2 + TAIL_DECISIONS)
        self.assertIn("episode_summary", info)

    def test_bridge_has_exactly_four_decisions_and_no_tail(self):
        # Fuel 9 keeps the fixture fire burning past 48 h. The bridge stops substepping
        # once a fire is out, so only a fire that is still burning at the end turns the
        # substep counter into a clock and lets the test pin "exactly 48 h, no tail".
        env = bridge(np.full((256, 256), 9, dtype=np.int16))
        env.reset()
        for k in range(1, BRIDGE_DECISIONS + 1):
            _, _, done, _, _ = env.step(0)
            self.assertEqual(done, k == BRIDGE_DECISIONS)
        base = env.unwrapped
        self.assertEqual(base.decision_index, BRIDGE_DECISIONS)
        self.assertGreater(int(base.fire.burning.sum()), 0)
        self.assertEqual(base.fire.substep, BRIDGE_DECISIONS * BRIDGE_HOURS_PER_DECISION * 30)

    def test_native_terminates_when_the_fire_dies_but_the_bridge_does_not(self):
        fuel = np.full((32, 32), 99)
        fuel[16, 16] = 1  # isolated grass cell: burns out after about 144 minutes
        env = native(native_spec(fuel=fuel, horizon=48))
        steps = 0
        done = False
        while not done:
            _, _, done, _, info = env.step(np.zeros(MAX_UNITS, int))
            steps += 1
        self.assertEqual(steps, 3)  # 3 of 48 hourly decisions; the rest is credited
        self.assertIn("episode_summary", info)

        big = np.full((256, 256), 99, dtype=np.int16)
        big[128, 128] = 1
        env = bridge(big)
        env.reset()
        dones = [env.step(0)[2] for _ in range(BRIDGE_DECISIONS)]
        self.assertEqual(dones, [False, False, False, True])
        self.assertFalse(env.unwrapped.fire.active)


class ActionAndBudgetParity(unittest.TestCase):
    """P-04 action space, P-05 budget semantics, P-06 line production, P-07 no-op."""

    def test_native_controls_up_to_four_units_with_seventeen_moves_each(self):
        env = native()
        self.assertEqual(env.action_space, gym.spaces.MultiDiscrete([ACTIONS_PER_UNIT] * MAX_UNITS))
        self.assertEqual(env.action_masks().shape, (MAX_UNITS * ACTIONS_PER_UNIT,))

    def test_bridge_controls_one_instant_line_in_one_of_eight_sectors(self):
        env = bridge()
        env.reset()
        self.assertEqual(env.action_space, gym.spaces.Discrete(9))
        _, _, _, _, info = env.step(1)
        self.assertGreater(info["line_cells_applied"], 0)
        self.assertEqual(int(env.unwrapped.fire.line.sum()), info["line_cells_applied"])
        self.assertEqual(env.unwrapped.remaining_budget, 0)

    def test_noop_stays_legal_in_both_backends(self):
        mask = native().action_masks().reshape(MAX_UNITS, ACTIONS_PER_UNIT)
        self.assertTrue(mask[:, 0].all())
        env = bridge()
        env.reset()
        env.step(1)
        self.assertEqual(env.action_masks().tolist(), [True] + [False] * 8)

    def test_native_budget_is_a_roster_without_a_line_counter(self):
        env = native()
        env.step(np.zeros(MAX_UNITS, int))  # the crew arrives at minute 0
        base = env.unwrapped
        self.assertFalse(hasattr(base, "remaining_budget"))
        unit = base.units[0]
        self.assertTrue(unit.active)
        before = base.action_masks().copy()
        # Lines elsewhere on the map do not consume any build allowance.
        base.fire.line[0, :] = True
        np.testing.assert_array_equal(before[9:17], base.action_masks()[9:17])

    def test_one_crew_needs_about_twelve_hours_for_a_bridge_sized_line(self):
        minutes_per_cell = CELL_SIZE_M / UNIT_TYPES[HAND_CREW].line_m_per_min(8, 0.0)
        self.assertAlmostEqual(minutes_per_cell, 107.36, places=1)
        # A straight bridge line is 7 cells, placed at once; one native crew in fuel 8
        # builds the same 7 cells in about 12.5 hours of uninterrupted work.
        self.assertAlmostEqual(7 * minutes_per_cell / 60.0, 12.5, places=1)


class InformationParity(unittest.TestCase):
    """P-08 forcing timing, P-09 observation content."""

    def test_native_observes_the_forcing_that_drives_the_current_hour(self):
        env = CAObservationV2(SyntheticSuppressionEnv(map_shape=(32, 32)))
        spec = native_spec()
        obs, info = env.reset(options={"episode_spec": spec})
        self.assertEqual(info["weather_contract"], "perfect-current-forcing")
        now = spec.weather.at(0)
        np.testing.assert_allclose(obs["forcing"], [now.wind_midflame_m_s, now.wind_to_deg,
                                                    now.moisture, now.local_hour])
        obs, _, _, _, _ = env.step(np.zeros(MAX_UNITS, int))
        self.assertAlmostEqual(float(obs["forcing"][1]), spec.weather.at(1).wind_to_deg)

    def test_bridge_observes_a_lagged_record_not_the_simulated_forcing(self):
        env = bridge()
        obs, _ = env.reset()
        np.testing.assert_allclose(obs["weather"][0], 600.0 / 3000.0)
        np.testing.assert_allclose(obs["weather"][1:3], [np.sin(np.deg2rad(270.0)),
                                                         np.cos(np.deg2rad(270.0))], atol=1e-6)
        self.assertNotEqual(OBSERVED[0]["wind_direction_degrees_clockwise_north_to"],
                            HOURLY[0].wind_to_deg)

    def test_native_sees_units_and_native_cells_the_bridge_sees_pooled_maps(self):
        obs = native().observation_space
        self.assertIn("unit_state", obs.spaces)
        self.assertEqual(obs["native"].shape, (21, 32, 32))
        env = bridge()
        bridge_obs, _ = env.reset()
        self.assertEqual(bridge_obs["grid"].shape, (4, 16, 16))
        self.assertEqual(bridge_obs["global_grid"].shape, (20, 64, 64))
        self.assertNotIn("unit_state", bridge_obs)


class LandscapeAndSeedParity(unittest.TestCase):
    """P-10 map extent, P-11 urban/nonfuel, P-12 wind adjustment, P-13 spread seed."""

    def test_native_real_cases_use_a_128_crop_and_the_bridge_the_256_tile(self):
        self.assertEqual(CROP, 128)
        self.assertEqual(HORIZON, 48)
        small = bridge_inputs(np.full((128, 128), 8, dtype=np.int16))
        with self.assertRaises(ValueError):
            CABridgeEnv(small, HOURLY, OBSERVED)

    def test_urban_burns_with_weight_fifty_natively_but_is_nonfuel_in_the_bridge(self):
        fuel = np.full((32, 32), 8)
        fuel[3, 3] = 91
        land = Landscape(fuel, np.zeros(fuel.shape))
        self.assertTrue(land.burnable[3, 3])
        self.assertEqual(damage_weights(land, URBAN_WEIGHT)[3, 3], 50.0)

        big = np.full((256, 256), 8, dtype=np.int16)
        big[3, 3] = 91
        base = bridge(big).unwrapped
        self.assertFalse(base.land.burnable[3, 3])
        self.assertEqual(int(base.land.fuel[3, 3]), 99)

    def test_real_case_wind_adjustment_differs_between_backends(self):
        self.assertEqual(REAL_WIND_ADJUSTMENT, 0.3)
        try:
            from wildfire_rl import control_factory
        except ImportError as exc:  # geo stack absent
            self.skipTest(str(exc))
        # The bridge builds its hourly series in control_factory.ca_bridge. Capture the
        # wind_adjustment it passes, without FEDS inputs, by stopping at that call.
        captured = {}

        class Captured(Exception):
            pass

        def fake_weather(*args, **kwargs):
            captured.update(kwargs)
            raise Captured

        saved = (control_factory.crop_centre_lonlat, control_factory.episode_start_utc,
                 control_factory.weather_from_segments)
        control_factory.crop_centre_lonlat = lambda *a, **k: (0.0, 0.0)
        control_factory.episode_start_utc = lambda *a, **k: None
        control_factory.weather_from_segments = fake_weather
        try:
            with self.assertRaises(Captured):
                control_factory.ca_bridge({"receipt": {"grid": None},
                                           "weather": {"segments": []}})
        finally:
            (control_factory.crop_centre_lonlat, control_factory.episode_start_utc,
             control_factory.weather_from_segments) = saved
        self.assertEqual(captured["wind_adjustment"], 0.1)
        self.assertNotEqual(captured["wind_adjustment"], REAL_WIND_ADJUSTMENT)

    def test_the_same_case_gets_different_spread_seeds_in_each_backend(self):
        try:
            from wildfire_rl.control_factory import spread_seed
        except ImportError as exc:  # geo stack absent
            self.skipTest(str(exc))
        sid = "fpa-fod-400303584-goldstone"
        self.assertNotEqual(spread_seed(sid, 0), stable_case_seed(sid))
        self.assertEqual(spread_seed(sid, 0), spread_seed(sid, 0))
        self.assertNotEqual(spread_seed(sid, 0), spread_seed(sid, 1))


class RewardParity(unittest.TestCase):
    """P-14 reward scale and weighting, P-15 safety terms, P-16 line charge."""

    def test_native_return_is_weighted_saved_fraction_minus_safety_penalties(self):
        env = native(native_spec(horizon=2))
        total = 0.0
        for _ in range(2):
            _, reward, done, _, info = env.step(np.zeros(MAX_UNITS, int))
            total += reward
        summary = info["episode_summary"]
        penalties = summary["units_lost"] * 1.0 + summary["close_calls"] * 0.1
        self.assertAlmostEqual(total, summary["saved_fraction"] - penalties, places=9)

    def test_bridge_reward_is_unweighted_charged_cells_over_one_hundred(self):
        raw = bridge()
        raw.reset()
        for _ in range(BRIDGE_DECISIONS):
            raw.step(0)
        reference = raw.unwrapped.cumulative_burned.copy()
        env = CommonControlEnv(bridge(), reference)
        env.reset()
        total = 0.0
        for _ in range(BRIDGE_DECISIONS):
            _, reward, _, _, info = env.step(0)
            total += reward
        self.assertAlmostEqual(total, -info["charged_damage_cells"] / 100.0, places=9)
        self.assertNotIn("close_calls", info)
        self.assertNotIn("units_lost", info)


if __name__ == "__main__":
    unittest.main()
