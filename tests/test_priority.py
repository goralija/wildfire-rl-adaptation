"""TASK-007 (ADR-081): priority zone, weighted reward, v3p observation, T3 with zones.

Written before the code. Unit tests use the unit-test seed range (74000-74099) at 64x64.
"""
import json
import tempfile
import unittest
from pathlib import Path

try:
    import gymnasium  # noqa: F401
    import numpy as np
    import scipy  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest("optional NumPy/SciPy/Gym required: %s" % exc)

from wildfire_rl import budget_learning as bl
from wildfire_rl import ca_phase_b as pb
from wildfire_rl import hybrid as hy
from wildfire_rl import priority as pr
from wildfire_rl.dispatch_control import FEATURE_DIM, OBS_BOUND, TREND_FEATURES, DispatchLineEnv

SMALL = dict(shape=(64, 64), min_growth=30, max_attempts=16)
ZONE = dict(radius=3, min_zone_noop=3, tries=16)
S2 = dict(crew="dozer", standoff=7, trend_features=True)
_CACHE = {}


def small_set():
    if "s" not in _CACHE:
        _CACHE["s"] = pr.build_zone_test_set(74000, 74030, "TASK007-unit", 3, test_set=False,
                                             zone_salt="TASK007-unit-zone", zone=ZONE, **SMALL)
    return _CACHE["s"]


def env_pair(weight, budget=2, zone_features=True):
    cases, zones, _ = small_set()
    base = DispatchLineEnv(cases, budgets=(budget,), **S2)
    prio = pr.PriorityLineEnv(cases, [zones[c.name] for c in cases], weight=weight,
                              budgets=(budget,), zone_features=zone_features, **S2)
    return base, prio


def play(env, case_index, budget, act):
    obs, _ = env.reset(options=dict(case_index=case_index, budget=budget))
    trace, done = [obs], False
    while not done:
        obs, reward, done, _, info = env.step(act(env, obs))
        trace.append((obs, reward, info))
    return trace


class ZoneTests(unittest.TestCase):
    def test_constants_match_adr081(self):
        self.assertEqual(pr.ZONE_RADIUS, 8)
        self.assertEqual(pr.MIN_ZONE_NOOP, 20)
        self.assertEqual(pr.MAX_ZONE_TRIES, 16)
        self.assertEqual(pr.ZONE_BAND, (0.3, 0.7))
        self.assertEqual(pr.PRIORITY_WEIGHT, 10)
        self.assertEqual(pr.ZONE_FEATURES, 10)
        self.assertEqual(pr.CONTRACT_VERSION, "dispatch-line-v3p")
        self.assertEqual(pr.TEST_ZONE_SALT, "TASK007-zone")
        self.assertEqual(pr.TRAIN_ZONE_SALT, "TASK007-zone-train")
        self.assertEqual(pr.TOWARD_ZONE, "toward_zone")

    def test_zone_is_deterministic_and_well_formed(self):
        cases, zones, _ = small_set()
        for c in cases:
            z1, m1 = pr.build_zone(c, "TASK007-unit-zone", **ZONE)
            z2, _ = pr.build_zone(c, "TASK007-unit-zone", **ZONE)
            self.assertTrue(np.array_equal(z1, z2))
            self.assertTrue(np.array_equal(z1, zones[c.name]))
            prior = c.scar | c.front
            self.assertFalse((z1 & prior).any())
            self.assertTrue(c.landscape.burnable[z1].all())
            r, cc = m1["centre"]
            rows, cols = np.nonzero(z1)
            self.assertTrue((np.hypot(rows - r, cols - cc) <= ZONE["radius"]).all())
            noop_new = pb.noop_final(c).ever_burned & ~prior
            self.assertGreaterEqual(int((z1 & noop_new).sum()), ZONE["min_zone_noop"])
            self.assertEqual(m1["zone_noop_cells"], int((z1 & noop_new).sum()))
            self.assertIn(m1["sector"], range(8))

    def test_zone_salt_changes_the_draw_and_impossible_zone_is_none(self):
        cases, _, _ = small_set()
        c = cases[0]
        zone, meta = pr.build_zone(c, "TASK007-unit-zone", radius=1, min_zone_noop=10_000, tries=4)
        self.assertIsNone(zone)
        self.assertEqual(meta["tries"], 4)
        draws = {pr.build_zone(c, "salt-%d" % k, **ZONE)[1]["centre"] for k in range(6)}
        self.assertGreater(len(draws), 1)


class EnvTests(unittest.TestCase):
    def test_weight_one_without_features_is_bit_identical_to_dispatch(self):
        base, prio = env_pair(weight=1, zone_features=False)
        self.assertEqual(prio.observation_space.shape, base.observation_space.shape)
        rule = bl.rule_actor("downwind")
        for i in range(len(base.cases)):
            a, b = play(base, i, 2, rule), play(prio, i, 2, rule)
            self.assertTrue(np.array_equal(a[0], b[0]))
            for (oa, ra, ia), (ob, rb, ib) in zip(a[1:], b[1:]):
                self.assertTrue(np.array_equal(oa, ob))
                self.assertEqual(ra, rb)
                for key in ("saved_fraction", "charged_damage_cells", "units_lost", "close_calls"):
                    self.assertEqual(ia.get(key), ib.get(key))

    def test_weight_one_with_features_keeps_rewards_and_the_first_82_values(self):
        base, prio = env_pair(weight=1)
        self.assertEqual(prio.observation_space.shape,
                         (FEATURE_DIM + TREND_FEATURES + pr.ZONE_FEATURES,))
        self.assertEqual(prio.contract, pr.CONTRACT_VERSION)
        rule = bl.rule_actor("downwind")
        a, b = play(base, 0, 2, rule), play(prio, 0, 2, rule)
        n = FEATURE_DIM + TREND_FEATURES
        self.assertTrue(np.array_equal(a[0], b[0][:n]))
        for (oa, ra, _), (ob, rb, _) in zip(a[1:], b[1:]):
            self.assertTrue(np.array_equal(oa, ob[:n]))
            self.assertEqual(ra, rb)

    def test_zone_features_are_bounded_and_point_at_the_zone(self):
        _, prio = env_pair(weight=10)
        cases = prio.cases
        for i in range(len(cases)):
            obs, _ = prio.reset(options=dict(case_index=i, budget=2))
            extra = obs[-pr.ZONE_FEATURES:]
            self.assertTrue(np.isfinite(extra).all())
            self.assertTrue((np.abs(extra) <= OBS_BOUND).all())
            cos = extra[:8]
            best = int(np.argmax(cos))
            self.assertEqual(best, pr.zone_sector(prio))
            self.assertGreaterEqual(extra[9], 0.0)
            self.assertLessEqual(extra[9], 1.0)

    def test_noop_policy_loses_the_whole_zone_and_weighted_return_is_zero(self):
        _, prio = env_pair(weight=10)
        trace = play(prio, 0, 2, lambda e, o: 0)
        info = trace[-1][2]
        self.assertEqual(info["priority_loss"], 1.0)
        self.assertEqual(info["zone_charged_cells"], info["zone_noop_cells"])
        self.assertAlmostEqual(sum(t[1] for t in trace[1:]), 0.0, places=12)
        self.assertAlmostEqual(info["weighted_saved_fraction"], 0.0, places=12)

    def test_weighted_return_equals_weighted_saved_fraction(self):
        for w in (1, 10):
            _, prio = env_pair(weight=w)
            for i in range(len(prio.cases)):
                trace = play(prio, i, 2, bl.rule_actor("downwind"))
                info = trace[-1][2]
                ret = sum(t[1] for t in trace[1:])
                self.assertAlmostEqual(ret, info["weighted_saved_fraction"], places=9)
                zn, zc = info["zone_noop_cells"], info["zone_charged_cells"]
                self.assertAlmostEqual(info["priority_loss"], zc / zn)
                total = info["noop_new_cells"] + (w - 1) * zn
                charged = info["charged_damage_cells"] + (w - 1) * zc
                self.assertAlmostEqual(info["weighted_saved_fraction"], (total - charged) / total)

    def test_bad_arguments_are_refused(self):
        cases, zones, _ = small_set()
        zl = [zones[c.name] for c in cases]
        with self.assertRaises(ValueError):
            pr.PriorityLineEnv(cases, zl[:-1], weight=10, budgets=(2,), **S2)
        with self.assertRaises(ValueError):
            pr.PriorityLineEnv(cases, zl, weight=0, budgets=(2,), **S2)
        with self.assertRaises(ValueError):
            pr.PriorityLineEnv(cases, zl, weight=2.5, budgets=(2,), **S2)


class RuleTests(unittest.TestCase):
    def test_toward_zone_picks_the_legal_sector_closest_to_the_zone(self):
        _, prio = env_pair(weight=10)
        act = pr.toward_zone_actor()
        down = bl.rule_actor("downwind")
        for i in range(len(prio.cases)):
            obs, _ = prio.reset(options=dict(case_index=i, budget=2))
            a = act(prio, obs)
            legal = prio.legal_sectors()
            if not any(legal):
                self.assertEqual(a, 0)
                continue
            cos = obs[-pr.ZONE_FEATURES:-2]
            if np.allclose(cos, 0.0):
                self.assertEqual(a, down(prio, obs))
            else:
                best = max((s for s in range(8) if legal[s]), key=lambda s: (cos[s], -s))
                self.assertEqual(a, best + 1)

    def test_evaluate_rows_carry_priority_measures(self):
        _, prio = env_pair(weight=10)
        rows = pr.evaluate(prio, pr.toward_zone_actor(), (2,), pr.TOWARD_ZONE)
        self.assertEqual(len(rows), len(prio.cases))
        for r in rows:
            for key in ("saved", "priority_loss", "weighted_saved", "zone_noop_cells",
                        "zone_charged_cells", "close_calls", "units_lost", "actions", "policy"):
                self.assertIn(key, r)
            self.assertEqual(len(r["actions"]), 4)


class TestSetTests(unittest.TestCase):
    def test_first_n_accepted_with_zones_in_seed_order(self):
        cases, zones, log = small_set()
        self.assertEqual(log["accepted_fires"], 3)
        self.assertEqual(sorted(zones), sorted(c.name for c in cases))
        self.assertEqual(log["accepted_seeds"], sorted(log["accepted_seeds"]))
        for name, meta in log["zones"].items():
            self.assertGreaterEqual(meta["zone_noop_cells"], ZONE["min_zone_noop"])
        again = pr.build_zone_test_set(74000, 74030, "TASK007-unit", 3, test_set=False,
                                       zone_salt="TASK007-unit-zone", zone=ZONE, chunk=2, **SMALL)
        self.assertEqual([c.name for c in again[0]], [c.name for c in cases])
        for c in cases:
            self.assertTrue(np.array_equal(again[1][c.name], zones[c.name]))

    def test_parallel_build_equals_serial(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as pool:
            par = pr.build_zone_test_set(74000, 74030, "TASK007-unit", 3, test_set=False,
                                         zone_salt="TASK007-unit-zone", zone=ZONE, pool=pool,
                                         chunk=4, **SMALL)
        self.assertEqual(par[2]["accepted_seeds"], small_set()[2]["accepted_seeds"])

    def test_t3_build_refuses_used_seeds_and_t2_salt(self):
        with self.assertRaises(ValueError):
            pr.build_zone_test_set(76000, 76010, hy.T3.salt, 1, spec=hy.T3, **SMALL)
        with self.assertRaises(ValueError):
            pr.build_zone_test_set(77000, 77010, hy.T2.salt, 1, spec=hy.T3, **SMALL)

    def test_train_zones(self):
        cases, _, _ = small_set()
        zones, log = pr.build_train_zones(cases, "TASK007-unit-train", zone=ZONE)
        self.assertEqual(sorted(zones) + sorted(log["excluded"]), sorted(c.name for c in cases))
        for name in zones:
            self.assertGreaterEqual(log["zones"][name]["zone_noop_cells"], ZONE["min_zone_noop"])


class WidenTests(unittest.TestCase):
    def test_widened_model_equals_the_original_at_start(self):
        try:
            import sb3_contrib  # noqa: F401
            import torch
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        from wildfire_rl.common_control_rl import create_model
        base, prio = env_pair(weight=10)
        settings = dict(bl.TUNE_CANDIDATES["K1e"], n_steps=16, batch_size=16, n_epochs=2)
        old = create_model(env=base, seed=3, settings=settings)
        new = pr.widen_model(old, prio, settings=settings, seed=3)
        self.assertEqual(new.observation_space.shape, prio.observation_space.shape)
        rng = np.random.default_rng(0)
        for _ in range(5):
            o = rng.uniform(-1, 1, base.observation_space.shape).astype(np.float32)
            extra = rng.uniform(-1, 1, (pr.ZONE_FEATURES,)).astype(np.float32)
            wide = np.concatenate([o, extra])
            with torch.no_grad():
                d_old = old.policy.get_distribution(old.policy.obs_to_tensor(o)[0]).distribution.probs
                d_new = new.policy.get_distribution(new.policy.obs_to_tensor(wide)[0]).distribution.probs
                v_old = old.policy.predict_values(old.policy.obs_to_tensor(o)[0])
                v_new = new.policy.predict_values(new.policy.obs_to_tensor(wide)[0])
            self.assertTrue(torch.allclose(d_old, d_new, atol=1e-6))
            self.assertTrue(torch.allclose(v_old, v_new, atol=1e-6))

    def test_runner_phases_end_to_end(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        import pickle
        from concurrent.futures import ThreadPoolExecutor
        runner = _runner()
        cases, zones, _ = small_set()
        settings = dict(bl.TUNE_CANDIDATES["K1e"], n_steps=16, batch_size=16, n_epochs=2)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            seeds, models = [0, 1], {}
            for s in seeds:
                m = bl.train(bl.make_env(cases, 2, SMALL["min_growth"], **S2), 16, seed=s,
                             settings=settings)
                models[str(s)] = bl.save_model(m, tmp / ("seed%d-base.zip" % s))
            cfg = _small_cfg(seeds, models, settings)
            test_path, train_path = tmp / "t3.pkl", tmp / "train-zones.pkl"
            with open(test_path, "wb") as fh:
                pickle.dump(dict(cases=cases, zones=zones), fh)
            with open(train_path, "wb") as fh:
                pickle.dump(dict(cases=cases, zones=zones), fh)
            paths = dict(test=str(test_path), train=str(train_path))
            plan_t = runner.job_plan(cfg, "train", str(tmp / "ckpt"))
            self.assertEqual(len(plan_t), 2 * len(seeds))
            with ThreadPoolExecutor(3) as pool:
                done_t = runner.run_jobs(pool, plan_t, paths, cfg, tmp / "jobs", 3, log=lambda m: None)
            plan_e = runner.job_plan(cfg, "eval", str(tmp / "ckpt"), done_t)
            self.assertEqual(len(plan_e), 3 * len(seeds) * 2 + 2 * 2)
            with ThreadPoolExecutor(3) as pool:
                done_e = runner.run_jobs(pool, plan_e, paths, cfg, tmp / "jobs", 3, log=lambda m: None)
            out = runner.analyse(cfg, runner.collect(done_e))
            self.assertEqual(set(out["primary_tests"]), {"K_minus_P_priority_loss_B2",
                                                         "K_minus_P_priority_loss_B4"})
            self.assertIn("P_minus_K_saved_B2", out["cost"])
            for s in seeds:
                for cond in ("P", "K"):
                    self.assertTrue(Path(done_t["train%s-%d" % (cond, s)]["checkpoint"]["path"]).exists())


def _small_cfg(seeds, models, settings=None):
    return dict(
        min_noop_growth_cells=SMALL["min_growth"], eval_budgets=[2, 4], primary_budgets=[2, 4],
        environment=S2, rules=["downwind", pr.TOWARD_ZONE],
        v3_models=models,
        finetune=dict(budget=2, decisions=32, checkpoint_every=16, training_seeds=seeds,
                      weights=dict(P=10, K=1), settings=settings or bl.TUNE_CANDIDATES["K1e"]),
        statistics=dict(sign_flip_resamples=200, bootstrap_resamples=100, seed=0,
                        min_effect=0.03, n_primary=2, cost_flag=0.02),
        safety=dict(close_call_margin=0.25), training_seeds=seeds)


def _runner():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_task007_priority.py"
    spec = importlib.util.spec_from_file_location("run_task007", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class AnalysisTests(unittest.TestCase):
    """The runner's analysis on synthetic rows with a known effect (no environment, no torch)."""

    def setUp(self):
        self.seeds = [0, 1, 2]
        self.cfg = _small_cfg(self.seeds, {})
        self.cfg["statistics"].update(sign_flip_resamples=2000, bootstrap_resamples=500)
        fires = ["f%d" % i for i in range(40)]
        rng = np.random.default_rng(5)
        loss = {f: 0.6 + 0.2 * rng.random() for f in fires}
        saved = {f: 0.2 + 0.05 * rng.random() for f in fires}

        def row(policy, b, f, v, dl, ds, seed=None):
            r = dict(policy=policy, budget=b, case="%s@t:%d" % (f, v), saved=saved[f] + ds,
                     priority_loss=loss[f] + dl, weighted_saved=0.0, close_calls=1, units_lost=0,
                     lines=1, actions=[3, 0, 0, 0], zone_noop_cells=50, zone_charged_cells=25)
            if seed is not None:
                r["seed"] = seed
            return r
        self.rules = [row(n, b, f, v, 0.0, 0.0) for n in ("downwind", pr.TOWARD_ZONE)
                      for b in (2, 4) for f in fires for v in (0, 1)]
        effect = {("P", 2): (-0.08, -0.01), ("P", 4): (0.0, 0.0)}
        self.agents = []
        for label in ("P", "K", "V"):
            for s in self.seeds:
                for b in (2, 4):
                    for f in fires:
                        for v in (0, 1):
                            dl, ds = effect.get((label, b), (0.0, 0.0))
                            noise = 0.002 * rng.standard_normal()
                            self.agents.append(row(label, b, f, v, dl + noise, ds, seed=s))

    def test_known_effect_is_found_with_holm_over_two(self):
        out = _runner().analyse(self.cfg, dict(agents=self.agents, rules=self.rules))
        p = out["primary_tests"]
        self.assertEqual(len(p), 2)
        self.assertAlmostEqual(p["K_minus_P_priority_loss_B2"]["mean"], 0.08, places=2)
        self.assertTrue(p["K_minus_P_priority_loss_B2"]["supports_h2"])
        self.assertFalse(p["K_minus_P_priority_loss_B4"]["supports_h2"])
        self.assertAlmostEqual(out["cost"]["P_minus_K_saved_B2"]["mean"], -0.01, places=3)
        self.assertFalse(out["cost"]["P_minus_K_saved_B2"]["flagged"])
        for key in ("median", "positive", "negative", "zero", "sign_test_p", "win_share",
                    "mean_without_largest", "seed_min", "seed_max", "ci95", "p_holm"):
            self.assertIn(key, p["K_minus_P_priority_loss_B2"])
        self.assertIn("P_vs_toward_zone_priority_loss_B2", out["secondary_tests"])
        self.assertIn("P_vs_downwind_saved_B2", out["secondary_tests"])
        self.assertIn("V_B2_priority_loss", out["secondary_means"])

    def test_effect_below_three_points_does_not_support_h2(self):
        for r in self.agents:
            if r["policy"] == "P" and r["budget"] == 2:
                r["priority_loss"] += 0.06  # leaves about -0.02
        out = _runner().analyse(self.cfg, dict(agents=self.agents, rules=self.rules))
        self.assertFalse(out["primary_tests"]["K_minus_P_priority_loss_B2"]["supports_h2"])

    def test_unpaired_rows_are_refused(self):
        with self.assertRaises(ValueError):
            _runner().analyse(self.cfg, dict(agents=self.agents[1:], rules=self.rules))


class ConfigTests(unittest.TestCase):
    def test_frozen_config_matches_the_module(self):
        path = Path(__file__).resolve().parents[1] / "configs" / "frozen" / "task-007-priority-v1.json"
        cfg = json.loads(path.read_text(encoding="utf-8"))
        _runner().check_config(cfg)
        self.assertEqual(cfg["adr"], "ADR-081")
        self.assertEqual(cfg["primary_budgets"], [2, 4])
        self.assertEqual(cfg["finetune"]["weights"], dict(P=10, K=1))
        self.assertEqual(cfg["statistics"]["min_effect"], 0.03)
        self.assertEqual(len(cfg["v3_models"]), 10)
        bad = dict(cfg, test_set=dict(cfg["test_set"], salt="TASK057-test2"))
        with self.assertRaises(SystemExit):
            _runner().check_config(bad)


if __name__ == "__main__":
    unittest.main()
