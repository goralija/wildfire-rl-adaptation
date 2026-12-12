"""TASK-057 (ADR-079): hybrid A, fine-tune B and the T2 test set, written before the code."""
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
from wildfire_rl import hybrid as hy
from wildfire_rl.budget_response import USED_SALTS

# Unit tests use the unit-test seed range (74000-74099) at 64x64; never a test-set seed.
SMALL = dict(shape=(64, 64), min_growth=30, max_attempts=16)
_CACHE = {}


def small_set():
    if "s" not in _CACHE:
        _CACHE["s"] = hy.build_test_set(74000, 74010, "TASK057-unit", 3, test_set=False, **SMALL)
    return _CACHE["s"]


def small_cases():
    return small_set()[0]


class FirstLegal:
    """A stand-in model: the first legal sector, or no-op."""

    def predict(self, obs, action_masks=None, deterministic=True):
        legal = np.flatnonzero(action_masks[1:])
        return (int(legal[0]) + 1 if len(legal) else 0), None


class Counter:
    """A stand-in model that records how often it is asked."""

    def __init__(self):
        self.calls = 0

    def predict(self, obs, action_masks=None, deterministic=True):
        self.calls += 1
        return 0, None


class SeedTests(unittest.TestCase):
    def test_t2_and_t3_are_fresh_and_disjoint(self):
        self.assertEqual(hy.T2.start, 76000)
        self.assertEqual(hy.T3.start, 77000)
        self.assertEqual(hy.T2.stop, hy.T3.start)
        self.assertEqual(hy.T2.salt, "TASK057-test2")
        self.assertEqual(hy.T3.salt, "TASK057-test3")
        self.assertEqual(hy.TEST_FIRES, 187)
        self.assertEqual(hy.TEST_VARIANTS, (0, 1))
        for s in (hy.T2.salt, hy.T3.salt):
            self.assertNotIn(s, USED_SALTS)
            self.assertNotIn(s, (bl.TRAIN_SALT, bl.EVAL_SALT, "TASK051-test"))
        hy.check_test_seeds(range(hy.T2.start, hy.T2.stop), hy.T2)
        hy.check_test_seeds(range(hy.T3.start, hy.T3.stop), hy.T3)

    def test_every_used_range_is_refused_for_a_test_set(self):
        used = [72000, 72199, 72990, 72992, 73000, 73099, 74000, 74001, 74500, 75999,
                0, 255, 70000, 71059, 1_000_000]
        for seed in used:
            with self.assertRaises(ValueError, msg=seed):
                hy.check_test_seeds([seed], hy.T2)
        with self.assertRaises(ValueError):  # T2 may not run into T3
            hy.check_test_seeds([77000], hy.T2)
        with self.assertRaises(ValueError):
            hy.check_test_seeds([75999], hy.T3)

    def test_the_used_seed_list_covers_task051(self):
        ranges = dict((name, (lo, hi)) for name, lo, hi in hy.USED_FIRE_SEEDS)
        self.assertEqual(ranges["TASK-051 train"], (72000, 72199))
        self.assertEqual(ranges["TASK-051 timing pilot"], (72990, 72992))
        self.assertEqual(ranges["TASK-051 eval (ADR-077 test)"], (73000, 73099))
        self.assertEqual(ranges["unit tests"], (74000, 74099))
        self.assertEqual(ranges["kept free (ADR-078 addendum)"], (74100, 75999))


class TestSetTests(unittest.TestCase):
    def test_first_n_accepted_in_seed_order_and_deterministic(self):
        cases, log = small_set()
        again, log2 = hy.build_test_set(74000, 74010, "TASK057-unit", 3, test_set=False, **SMALL)
        self.assertEqual([c.name for c in cases], [c.name for c in again])
        self.assertEqual(log, log2)
        self.assertEqual(log["accepted_fires"], 3)
        self.assertEqual(len(log["accepted_seeds"]), 3)
        self.assertEqual(log["accepted_seeds"], sorted(log["accepted_seeds"]))
        fires = {bl.fire_of(c.name) for c in cases}
        self.assertEqual(len(fires), 3)
        # every seed up to the last accepted one is accounted for, none after it
        last = log["accepted_seeds"][-1]
        self.assertEqual(log["last_seed"], last)
        seen = sorted(log["accepted_seeds"] + log["excluded_seeds"]
                      + [f["seed"] for f in log["fires_without_variant"]])
        self.assertEqual(seen, list(range(74000, last + 1)))
        for c in cases:
            self.assertIn("@TASK057-unit:", c.name)
            self.assertGreaterEqual(bl.noop_growth(c), SMALL["min_growth"])

    def test_parallel_build_equals_serial(self):
        from concurrent.futures import ThreadPoolExecutor
        cases, log = small_set()
        with ThreadPoolExecutor(3) as pool:
            par, plog = hy.build_test_set(74000, 74010, "TASK057-unit", 3, test_set=False,
                                          pool=pool, chunk=2, **SMALL)
        self.assertEqual([c.name for c in par], [c.name for c in cases])
        self.assertEqual(plog, log)

    def test_too_few_fires_in_the_range_is_an_error(self):
        with self.assertRaises(ValueError):
            hy.build_test_set(74000, 74002, "TASK057-unit", 50, test_set=False, **SMALL)

    def test_fingerprints_are_stable_and_distinct(self):
        cases, _ = small_set()
        prints = [hy.case_fingerprint(c) for c in cases]
        self.assertEqual(prints, [hy.case_fingerprint(c) for c in small_set()[0]])
        self.assertEqual(len(set(prints)), len(prints))
        self.assertEqual(len(hy.set_fingerprint(cases)), 64)

    def test_test_set_build_refuses_used_seeds(self):
        with self.assertRaises(ValueError):
            hy.build_test_set(74000, 74010, "TASK057-unit", 3, test_set=True, **SMALL)
        with self.assertRaises(ValueError):
            hy.build_test_set(73000, 73010, "TASK057-unit", 3, test_set=False, **SMALL)


class HybridActorTests(unittest.TestCase):
    def test_first_decision_is_the_rule_later_decisions_the_model(self):
        cases = small_cases()
        for budget in (2, 4):
            env = bl.make_env(cases, budget, min_growth=SMALL["min_growth"])
            for i in range(len(cases)):
                hyb = hy.run_logged(env, i, budget, hy.hybrid_actor(FirstLegal()))
                rule = hy.run_logged(env, i, budget, bl.rule_actor("downwind"))
                self.assertEqual(hyb["actions"][0], rule["actions"][0])
                self.assertEqual(len(hyb["actions"]), 4)
                # replaying the rule's first action and then the model gives the same episode
                env.reset(options=dict(case_index=i, budget=budget))
                obs, *_ = env.step(rule["actions"][0])
                replay = [rule["actions"][0]]
                for _ in range(3):
                    a = bl.model_actor(FirstLegal())(env, obs)
                    replay.append(a)
                    obs, *_ = env.step(a)
                self.assertEqual(hyb["actions"], replay)

    def test_model_is_not_asked_at_the_first_decision(self):
        cases = small_cases()
        env = bl.make_env(cases, 2, min_growth=SMALL["min_growth"])
        model = Counter()
        hy.run_logged(env, 0, 2, hy.hybrid_actor(model))
        self.assertEqual(model.calls, 3)

    def test_hybrid_equals_downwind_at_budget_one_when_the_rule_dispatches_at_once(self):
        cases = small_cases()
        env = bl.make_env(cases, 1, min_growth=SMALL["min_growth"])
        checked = 0
        for i in range(len(cases)):
            rule = hy.run_logged(env, i, 1, bl.rule_actor("downwind"))
            hyb = hy.run_logged(env, i, 1, hy.hybrid_actor(FirstLegal()))
            if rule["actions"][0] != 0:
                checked += 1
                self.assertEqual(hyb["saved"], rule["saved"])
                self.assertEqual(hyb["close_calls"], rule["close_calls"])
                self.assertEqual(hyb["actions"][1:], [0, 0, 0])
        self.assertGreater(checked, 0)

    def test_sanity_check_on_rows(self):
        rule = [dict(policy="downwind", budget=1, case="f@s:0", saved=0.2, close_calls=1,
                     units_lost=0, actions=[3, 0, 0, 0]),
                dict(policy="downwind", budget=1, case="g@s:0", saved=0.1, close_calls=0,
                     units_lost=0, actions=[0, 2, 0, 0])]
        agent = [dict(rule[0], policy="A", seed=0), dict(rule[1], policy="A", seed=0, saved=0.3,
                                                         actions=[0, 5, 0, 0])]
        out = hy.budget_one_check(agent, rule, "A")
        self.assertTrue(out["ok"])
        self.assertEqual(out["identical_cases_required"], 1)
        self.assertEqual(out["rule_no_dispatch_at_0h"], 1)
        agent[0]["saved"] = 0.25
        self.assertFalse(hy.budget_one_check(agent, rule, "A")["ok"])


class WrapperTests(unittest.TestCase):
    def test_reset_plays_the_rule_and_returns_the_12h_state(self):
        cases = small_cases()
        env = hy.FirstDecisionByRule(bl.make_env(cases, 2, min_growth=SMALL["min_growth"]))
        plain = bl.make_env(cases, 2, min_growth=SMALL["min_growth"])
        for i in range(len(cases)):
            obs, info = env.reset(options=dict(case_index=i, budget=2))
            ref, _ = plain.reset(options=dict(case_index=i, budget=2))
            ref, r0, done, _, _ = plain.step(bl.rule_actor("downwind")(plain, ref))
            self.assertFalse(done)
            np.testing.assert_array_equal(obs, ref)
            self.assertEqual(info["decision"], 1)
            np.testing.assert_array_equal(env.action_masks(), plain.action_masks())
            self.assertAlmostEqual(env.first_reward, r0, places=15)

    def test_wrapped_episode_equals_the_hybrid_in_the_plain_env(self):
        cases = small_cases()
        env = hy.FirstDecisionByRule(bl.make_env(cases, 2, min_growth=SMALL["min_growth"]))
        plain = bl.make_env(cases, 2, min_growth=SMALL["min_growth"])
        model = FirstLegal()
        for i in range(len(cases)):
            obs, _ = env.reset(options=dict(case_index=i, budget=2))
            done, total, steps, info = False, env.first_reward, 0, {}
            while not done:
                a, _ = model.predict(obs, action_masks=env.action_masks())
                obs, r, done, _, info = env.step(a)
                total += r
                steps += 1
            self.assertEqual(steps, 3)
            ref = hy.run_logged(plain, i, 2, hy.hybrid_actor(model))
            self.assertAlmostEqual(info["saved_fraction"], ref["saved"], places=12)
            self.assertAlmostEqual(total, ref["ret"], places=12)

    def test_random_reset_is_seeded(self):
        cases = small_cases()
        env = hy.FirstDecisionByRule(bl.make_env(cases, 2, min_growth=SMALL["min_growth"]))
        a = [env.reset(seed=7)[1]["case"]] + [env.reset()[1]["case"] for _ in range(4)]
        b = [env.reset(seed=7)[1]["case"]] + [env.reset()[1]["case"] for _ in range(4)]
        self.assertEqual(a, b)


class TrainingTests(unittest.TestCase):
    def test_continued_chunked_training_equals_one_finetune_and_resumes(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        from wildfire_rl.common_control_rl import policy_digest
        cases = small_cases()
        settings = dict(bl.TUNE_CANDIDATES["K1e"], n_steps=16, batch_size=16, n_epochs=2)
        base = bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 32, seed=1, settings=settings)

        def wrapped():
            return hy.FirstDecisionByRule(bl.make_env(cases, 2, SMALL["min_growth"]))
        with tempfile.TemporaryDirectory() as tmp:
            rec = bl.save_model(base, Path(tmp) / "base.zip")
            one = bl.train(wrapped(), 96, seed=4, model=bl.load_model(rec["path"], rec["sha256"]))
            part = Path(tmp) / "b.partial.zip"
            chunked = bl.train_chunked(wrapped(), 96, seed=4, partial=part, chunk=32,
                                       model=bl.load_model(rec["path"], rec["sha256"]))
            self.assertEqual(policy_digest(chunked), policy_digest(one))
            self.assertFalse(part.exists())
            stopped = bl.train_chunked(wrapped(), 96, seed=4, partial=part, chunk=32, stop_after=64,
                                       model=bl.load_model(rec["path"], rec["sha256"]))
            self.assertIsNone(stopped)
            self.assertEqual(json.loads(part.with_suffix(".json").read_text())["decisions"], 64)
            resumed = bl.train_chunked(wrapped(), 96, seed=4, partial=part, chunk=32,
                                       model=bl.load_model(rec["path"], rec["sha256"]))
            self.assertGreaterEqual(resumed.num_timesteps, 96)
            self.assertFalse(part.exists())
        # the continued model keeps the base settings (K1e here) and changes the policy
        self.assertAlmostEqual(one.ent_coef, settings["ent_coef"])
        self.assertNotEqual(policy_digest(one), policy_digest(base))

    def test_runner_phases_end_to_end(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        import pickle
        from concurrent.futures import ThreadPoolExecutor
        runner = _runner()
        cases = small_cases()
        settings = dict(bl.TUNE_CANDIDATES["K1e"], n_steps=16, batch_size=16, n_epochs=2)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            seeds, models = [0, 1], {}
            for s in seeds:
                m = bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 16, seed=s, settings=settings)
                models[str(s)] = bl.save_model(m, tmp / ("seed%d-base.zip" % s))
            cfg = _small_cfg(seeds, models)
            test_path, train_path = tmp / "t2.pkl", tmp / "train.pkl"
            for p in (test_path, train_path):
                with open(p, "wb") as fh:
                    pickle.dump(cases, fh)
            paths = dict(test=str(test_path), train=str(train_path))
            plan_a = runner.job_plan(cfg, "A", str(tmp / "ckpt"))
            self.assertEqual(len(plan_a), 9 * 3 + 2 * 3)
            with ThreadPoolExecutor(3) as pool:
                done_a = runner.run_jobs(pool, plan_a, paths, cfg, tmp / "jobs", 3, log=lambda m: None)
            out_a = runner.analyse(cfg, "A", runner.collect(done_a, cfg, "A"))
            self.assertTrue(out_a["budget_one_check"]["A"]["ok"])
            self.assertEqual(set(out_a["primary_tests"]), {"A_minus_downwind_B2", "A_minus_downwind_B4"})
            plan_b = runner.job_plan(cfg, "B", str(tmp / "ckpt"))
            self.assertEqual(len(plan_b), 2 + 2 * 3)
            with ThreadPoolExecutor(3) as pool:
                done_b = runner.run_jobs(pool, plan_b, paths, cfg, tmp / "jobs", 3, log=lambda m: None)
            done = dict(done_a, **done_b)
            out_b = runner.analyse(cfg, "B", runner.collect(done, cfg, "B"))
            self.assertEqual(len(out_b["primary_tests"]), 4)
            self.assertTrue(out_b["budget_one_check"]["B"]["ok"])
            self.assertIn("B_minus_A_B2", out_b["secondary_tests"])
            for s in seeds:
                ck = done_b["trainB-%d" % s]["checkpoint"]
                self.assertTrue(Path(ck["path"]).exists())


def _small_cfg(seeds, models):
    return dict(
        min_noop_growth_cells=SMALL["min_growth"], eval_budgets=[1, 2, 4], primary_budgets=[2, 4],
        rules=list(bl.RULES), first_rule="downwind", environment={},
        hybrid_A=dict(models=models),
        finetune_B=dict(budget=2, decisions=32, checkpoint_every=16, training_seeds=seeds),
        statistics=dict(sign_flip_resamples=200, bootstrap_resamples=100, seed=0, min_effect=0.01,
                        n_primary=4),
        safety=dict(close_call_margin=0.25), training_seeds=seeds)


def _runner():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_task057_hybrid.py"
    spec = importlib.util.spec_from_file_location("run_task057", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class AnalysisTests(unittest.TestCase):
    """The runner's analysis on synthetic rows with known effects (no environment, no torch)."""

    def setUp(self):
        self.seeds = [0, 1, 2]
        self.cfg = _small_cfg(self.seeds, {})
        self.cfg["statistics"].update(sign_flip_resamples=2000, bootstrap_resamples=500)
        fires = ["f%d" % i for i in range(40)]
        rng = np.random.default_rng(5)
        base = {f: 0.2 + 0.05 * rng.random() for f in fires}
        self.rules = [dict(policy=n, budget=b, case="%s@t:%d" % (f, v), saved=base[f],
                           close_calls=1, units_lost=0, lines=1, actions=[3, 0, 0, 0])
                      for n in bl.RULES for b in (1, 2, 4) for f in fires for v in (0, 1)]
        gain = {("A", 2): 0.0, ("A", 4): 0.0, ("B", 2): 0.04, ("B", 4): 0.0}
        self.agents = []
        for label in ("A", "B"):
            for s in self.seeds:
                for b in (1, 2, 4):
                    for f in fires:
                        for v in (0, 1):
                            noise = 0.0 if b == 1 else 0.001 * rng.standard_normal()
                            self.agents.append(dict(
                                policy=label, budget=b, seed=s, case="%s@t:%d" % (f, v),
                                saved=base[f] + gain.get((label, b), 0.0) + noise,
                                close_calls=1, units_lost=0, lines=1, actions=[3, 0, 0, 0]))

    def rows(self, phase):
        agents = [r for r in self.agents if phase == "B" or r["policy"] == "A"]
        return dict(agents=agents, rules=self.rules)

    def test_phase_a_reports_an_interim_bound_only(self):
        out = _runner().analyse(self.cfg, "A", self.rows("A"))
        p = out["primary_tests"]["A_minus_downwind_B2"]
        self.assertAlmostEqual(p["p_bonferroni_bound"], min(1.0, 4 * p["p"]))
        self.assertNotIn("p_holm", p)
        self.assertFalse(p["helps_interim"])
        for key in ("median", "positive", "negative", "zero", "sign_test_p", "win_share",
                    "mean_without_largest", "seed_min", "seed_max", "ci95"):
            self.assertIn(key, p)

    def test_phase_b_finds_the_known_effect_with_holm_over_four(self):
        out = _runner().analyse(self.cfg, "B", self.rows("B"))
        p, c = out["primary_tests"], out["conclusions"]
        self.assertEqual(len(p), 4)
        self.assertAlmostEqual(p["B_minus_downwind_B2"]["mean"], 0.04, places=2)
        self.assertTrue(p["B_minus_downwind_B2"]["helps"])
        self.assertFalse(p["A_minus_downwind_B2"]["helps"])
        self.assertFalse(p["B_minus_downwind_B4"]["helps"])
        self.assertTrue(c["B_beats_downwind_B2"])
        self.assertFalse(c["A_beats_downwind_B2"])
        ps = [p[k]["p"] for k in p]
        self.assertEqual(sorted(bl.holm({k: p[k]["p"] for k in p}).values()),
                         sorted(p[k]["p_holm"] for k in p))
        self.assertTrue(min(ps) <= min(p[k]["p_holm"] for k in p))
        self.assertTrue(out["budget_one_check"]["A"]["ok"])
        self.assertIn("B_minus_A_B2", out["secondary_tests"])
        self.assertIn("A_minus_downwind_B1", out["secondary_tests"])

    def test_safety_breach_blocks_helps(self):
        for r in self.agents:
            if r["policy"] == "B" and r["budget"] == 2:
                r["close_calls"] = 3
        out = _runner().analyse(self.cfg, "B", self.rows("B"))
        self.assertFalse(out["safety"]["B_B2"]["non_inferior"])
        self.assertFalse(out["conclusions"]["B_beats_downwind_B2"])

    def test_unpaired_rows_are_refused(self):
        rows = self.rows("A")
        rows["agents"] = rows["agents"][1:]
        with self.assertRaises(ValueError):
            _runner().analyse(self.cfg, "A", rows)

    def test_sign_test(self):
        self.assertAlmostEqual(hy.sign_test([1.0] * 10), 2 * 0.5 ** 10)
        self.assertEqual(hy.sign_test([0.0, 0.0]), 1.0)
        self.assertAlmostEqual(hy.sign_test([1, -1, 0]), 1.0)


class ConfigTests(unittest.TestCase):
    def test_frozen_config_matches_the_module(self):
        path = Path(__file__).resolve().parents[1] / "configs" / "frozen" / "task-057-hybrid-v1.json"
        cfg = json.loads(path.read_text(encoding="utf-8"))
        _runner().check_config(cfg)
        self.assertEqual(cfg["adr"], "ADR-079")
        self.assertEqual(cfg["primary_budgets"], [2, 4])
        self.assertEqual(len(cfg["hybrid_A"]["models"]), 10)
        self.assertEqual(cfg["finetune_B"]["settings_candidate"], "K1e")
        bad = dict(cfg, test_set=dict(cfg["test_set"], salt="TASK051-eval"))
        with self.assertRaises(SystemExit):
            _runner().check_config(bad)


if __name__ == "__main__":
    unittest.main()
