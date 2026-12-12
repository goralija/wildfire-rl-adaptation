"""TASK-051 (ADR-071): sample, policy evaluation and pre-registered statistics, before the runner."""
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
from wildfire_rl.budget_response import USED_SALTS

SMALL = dict(shape=(64, 64), min_growth=30, max_attempts=16)
_CACHE = {}


def small_cases():
    if "c" not in _CACHE:
        _CACHE["c"] = bl.build_cases((74000, 74001), "TASK051-test", (0, 1), **SMALL)
    return _CACHE["c"]


class SeedAndSaltTests(unittest.TestCase):
    def test_registered_ranges_are_fresh_and_disjoint(self):
        bl.check_seeds(bl.TRAIN_SEEDS)
        bl.check_seeds(bl.EVAL_SEEDS)
        bl.check_seeds(bl.PILOT_SEEDS)
        self.assertFalse(set(bl.TRAIN_SEEDS) & set(bl.EVAL_SEEDS))
        self.assertFalse(set(bl.PILOT_SEEDS) & (set(bl.TRAIN_SEEDS) | set(bl.EVAL_SEEDS)))
        self.assertNotIn(bl.TRAIN_SALT, USED_SALTS)
        self.assertNotIn(bl.EVAL_SALT, USED_SALTS)
        self.assertNotEqual(bl.TRAIN_SALT, bl.EVAL_SALT)

    def test_used_seeds_and_salts_are_refused(self):
        for seed in (0, 255, 69991, 70000, 70059, 70990, 71000, 71059, 1_000_000):
            with self.assertRaises(ValueError):
                bl.check_seeds([seed])
        for salt in USED_SALTS:
            with self.assertRaises(ValueError):
                bl.build_cases((74000,), salt, (0,), **SMALL)


class SampleTests(unittest.TestCase):
    def test_sample_is_deterministic_and_named_by_salt(self):
        cases, log = small_cases()
        again, log2 = bl.build_cases((74000, 74001), "TASK051-test", (0, 1), **SMALL)
        self.assertEqual([c.name for c in cases], [c.name for c in again])
        self.assertEqual([c.seed for c in cases], [c.seed for c in again])
        self.assertEqual(log, log2)
        self.assertTrue(cases)
        for c in cases:
            self.assertIn("@TASK051-test:", c.name)
            self.assertGreaterEqual(bl.noop_growth(c), SMALL["min_growth"])

    def test_every_variant_must_pass_the_growth_floor(self):
        cases, log = small_cases()
        growth = [bl.noop_growth(c) for c in cases]
        floor = min(growth) + 1
        kept, strict = bl.build_cases((74000, 74001), "TASK051-test", (0, 1), shape=(64, 64),
                                      min_growth=floor, max_attempts=16)
        self.assertTrue(all(bl.noop_growth(c) >= floor for c in kept))
        self.assertTrue(strict["excluded_variants"] or strict["excluded_seeds"])
        self.assertEqual(len(kept) + len(strict["excluded_variants"]),
                         2 * strict["fires"])

    def test_fire_of_groups_variants(self):
        self.assertEqual(bl.fire_of("phaseb-72000-3@TASK051-eval:1"), "phaseb-72000-3")


def _cached(cases):
    lands = {id(c.landscape): c.landscape for c in cases}
    return [land for land in lands.values() if land.log_q_cache]


class MemoryTests(unittest.TestCase):
    """The spread cache (~250 MB per 256x256 fire) must not pile up across fires."""

    def test_built_cases_carry_no_spread_cache(self):
        cases, _ = bl.build_cases((74000,), "TASK051-test", (0, 1), **SMALL)
        self.assertTrue(cases)
        self.assertEqual(_cached(cases), [])

    def test_env_keeps_at_most_the_current_fire_cached(self):
        cases, _ = small_cases()
        env = bl.make_env(cases, 2, SMALL["min_growth"])
        self.assertEqual(_cached(cases), [])
        act = bl.rule_actor("downwind")
        for i in range(len(cases)):
            bl.run_policy(env, i, 2, act)
            self.assertLessEqual(len(_cached(cases)), 1)

    def test_slimmed_cases_give_identical_episodes(self):
        import pickle
        cases, _ = small_cases()
        slim = pickle.loads(pickle.dumps(cases))
        bl.slim_cases(slim)
        self.assertTrue(all(c.landscape.slope_into is None for c in slim))
        act = bl.rule_actor("downwind")
        for b in (1, 4):
            full_env, slim_env = bl.make_env(cases, b, SMALL["min_growth"]), bl.make_env(slim, b, SMALL["min_growth"])
            for i in range(len(cases)):
                self.assertEqual(bl.run_policy(full_env, i, b, act), bl.run_policy(slim_env, i, b, act))

    def test_released_cache_gives_identical_episodes(self):
        cases, _ = small_cases()
        env = bl.make_env(cases, 4, SMALL["min_growth"])
        act = bl.rule_actor("downwind")
        warm = [bl.run_policy(env, i, 4, act) for i in (0, 0)]
        bl.release_caches(cases)
        cold = bl.run_policy(env, 0, 4, act)
        self.assertEqual(warm[0], warm[1])
        self.assertEqual(warm[0], cold)


class LearnerTuningTests(unittest.TestCase):
    """ADR-073: three candidates for learning from scratch and a selection rule fixed first."""

    def test_candidates_differ_only_in_optimizer_settings(self):
        fixed = dict(gamma=1.0, gae_lambda=1.0, vf_coef=0.5, max_grad_norm=0.5)
        self.assertEqual(bl.ADR073_CANDIDATES, ("K1", "K2", "K3"))
        self.assertEqual(sorted(bl.TUNE_CANDIDATES), ["K1", "K1e", "K2", "K3"])
        self.assertEqual({k: v for k, v in bl.TUNE_CANDIDATES["K1e"].items() if k != "ent_coef"},
                         {k: v for k, v in bl.TUNE_CANDIDATES["K1"].items() if k != "ent_coef"})
        for name, s in bl.TUNE_CANDIDATES.items():
            for k, v in fixed.items():
                self.assertEqual(s[k], v, (name, k))
            self.assertEqual(s["n_steps"] % s["batch_size"], 0, name)
        self.assertNotIn(bl.TUNE_SEED, range(10))
        self.assertEqual(bl.TUNE_CASES, (60, 120))

    def test_selection_needs_both_conditions_and_takes_the_best_saved(self):
        rows = {"K1": dict(entropy=0.80, saved=0.040), "K2": dict(entropy=0.60, saved=0.045),
                "K3": dict(entropy=0.90, saved=0.060)}
        self.assertEqual(bl.choose_learner(rows, random_saved=0.030), "K2")
        rows["K2"]["saved"] = 0.040
        self.assertEqual(bl.choose_learner(rows, random_saved=0.030), "K2")  # tie: lower entropy
        self.assertIsNone(bl.choose_learner(rows, random_saved=0.050))  # nobody beats random
        rows = {k: dict(entropy=0.95, saved=0.09) for k in ("K1", "K2", "K3")}
        self.assertIsNone(bl.choose_learner(rows, random_saved=0.01))  # nobody left uniform


class PolicyTests(unittest.TestCase):
    def test_rule_in_the_env_matches_the_frozen_dispatch_runner(self):
        cases, _ = small_cases()
        early = 0
        for budget in (1, 2, 4):
            env = bl.make_env(cases, budget, min_growth=SMALL["min_growth"])
            for i, case in enumerate(cases):
                for name in ("downwind", "sector3"):
                    row = bl.run_policy(env, i, budget, bl.rule_actor(name))
                    ref = pb.run_episode(case, "dispatch", pb.make_policy(name), budget)
                    self.assertAlmostEqual(row["saved"], ref["charged_saved_fraction"], places=12)
                    self.assertEqual(row["close_calls"], ref["close_calls"])
                    self.assertEqual(row["units_lost"], ref["units_lost"])
                    self.assertEqual(row["lines"], ref["lines_dispatched"])
                    self.assertEqual(row["invalid"], 0)
                    early += row["fire_out_early"]
        # The small sample includes a fire that goes out before the last decision.
        self.assertGreater(early, 0)

    def test_noop_model_saves_nothing(self):
        class Noop:
            def predict(self, obs, action_masks=None, deterministic=True):
                return 0, None
        cases, _ = small_cases()
        env = bl.make_env(cases, 4, min_growth=SMALL["min_growth"])
        rows = bl.evaluate(env, bl.model_actor(Noop()), (4,), "noop")
        self.assertEqual(len(rows), len(cases))
        self.assertTrue(all(abs(r["saved"]) < 1e-12 and r["lines"] == 0 for r in rows))

    def test_shared_noop_cache_matches_a_fresh_environment(self):
        from wildfire_rl.dispatch_control import DispatchLineEnv
        cases, _ = small_cases()
        a = bl.make_env(cases, 2, min_growth=SMALL["min_growth"])
        b = bl.make_env(cases, 4, min_growth=SMALL["min_growth"])
        self.assertIs(a._noop_cache, b._noop_cache)
        fresh = DispatchLineEnv(cases, budgets=(4,), min_noop_new_cells=SMALL["min_growth"])
        for i in range(len(cases)):
            self.assertEqual(b._noop_reference(i)[0], fresh._noop_reference(i)[0])
            self.assertTrue((b._noop_reference(i)[1] == fresh._noop_reference(i)[1]).all())
            act = bl.rule_actor("downwind")
            self.assertEqual(bl.run_policy(b, i, 4, act), bl.run_policy(fresh, i, 4, act))
        top = max(bl.noop_growth(c) for c in cases)
        with self.assertRaises(ValueError):
            bl.make_env(cases, 2, min_growth=top + 1)

    def test_best_fixed_rule_is_the_argmax_of_train_means(self):
        rows = [dict(policy=n, budget=2, saved=0.1 * k, case="f%d@s:0" % k)
                for k, n in enumerate(bl.RULES)]
        rows += [dict(policy="sector0", budget=4, saved=9.0, case="x@s:0")]
        best, means = bl.choose_best_fixed(rows, 2)
        self.assertEqual(best, "downwind")
        self.assertAlmostEqual(means["sector0"], 0.0)
        with self.assertRaises(ValueError):
            bl.choose_best_fixed(rows, 1)


class StatisticsTests(unittest.TestCase):
    def test_sign_flip(self):
        self.assertEqual(bl.sign_flip_test(np.zeros(10)), 1.0)
        self.assertLess(bl.sign_flip_test(np.full(12, 0.05)), 0.001)
        p = bl.sign_flip_test(np.array([0.1, -0.1, 0.05, -0.05]))
        self.assertGreater(p, 0.5)

    def test_holm(self):
        adj = bl.holm(dict(a=0.01, b=0.04, c=0.03))
        self.assertAlmostEqual(adj["a"], 0.03)
        self.assertAlmostEqual(adj["c"], 0.06)
        self.assertAlmostEqual(adj["b"], 0.06)

    def test_two_level_bootstrap(self):
        lo, hi = bl.two_level_bootstrap(np.full((3, 5), 0.2), n=200)
        self.assertAlmostEqual(lo, 0.2)
        self.assertAlmostEqual(hi, 0.2)
        m = np.random.default_rng(1).normal(0.05, 0.01, size=(10, 40))
        lo, hi = bl.two_level_bootstrap(m, n=500)
        self.assertLess(lo, m.mean())
        self.assertGreater(hi, m.mean())

    def test_describe_and_threshold(self):
        d = bl.describe([0.0, 0.02, -0.01, 0.5])
        self.assertEqual((d["positive"], d["negative"], d["zero"]), (2, 1, 1))
        self.assertAlmostEqual(d["median"], 0.01)
        self.assertAlmostEqual(d["mean_without_largest"], 0.01 / 3)
        self.assertTrue(bl.helps(0.01, 0.02, 0.001))
        self.assertFalse(bl.helps(0.01, 0.009, 0.001))
        self.assertFalse(bl.helps(0.06, 0.02, 0.001))
        self.assertFalse(bl.helps(0.01, 0.02, -0.001))

    def test_per_fire_means_over_variants(self):
        rows = [dict(case="f1@s:0", saved=0.2), dict(case="f1@s:1", saved=0.4),
                dict(case="f2@s:0", saved=0.1)]
        self.assertEqual(bl.per_fire(rows), {"f1": 0.30000000000000004, "f2": 0.1})


class TrainingTests(unittest.TestCase):
    def test_train_finetune_save_and_load(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        cases, _ = small_cases()
        model = bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 16, seed=0)
        model = bl.train(bl.make_env(cases, 4, SMALL["min_growth"]), 16, seed=0, model=model)
        with tempfile.TemporaryDirectory() as tmp:
            rec = bl.save_model(model, Path(tmp) / "m.zip")
            with self.assertRaises(FileExistsError):
                bl.save_model(model, Path(tmp) / "m.zip")
            loaded = bl.load_model(rec["path"], rec["sha256"])
            with self.assertRaises(ValueError):
                bl.load_model(rec["path"], "0" * 64)
        env = bl.make_env(cases, 1, SMALL["min_growth"])
        row = bl.run_policy(env, 0, 1, bl.model_actor(loaded))
        self.assertLessEqual(row["lines"], 1)

    def test_finetune_from_a_checkpoint_is_reproducible(self):
        # ADR-072 addendum: a loaded model has no env, so the fine-tune env must be seeded
        # after set_env; otherwise case sampling uses OS entropy and a resumed job differs.
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        from wildfire_rl.common_control_rl import policy_digest
        cases, _ = small_cases()
        base = bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 16, seed=0)
        with tempfile.TemporaryDirectory() as tmp:
            rec = bl.save_model(base, Path(tmp) / "base.zip")
            digests = []
            for _ in range(2):
                model = bl.load_model(rec["path"], rec["sha256"])
                model = bl.train(bl.make_env(cases, 4, SMALL["min_growth"]), 32, seed=3, model=model)
                digests.append(policy_digest(model))
        self.assertEqual(digests[0], digests[1])

    def test_chunked_training_equals_one_long_run_and_resumes(self):
        # ADR-076: periodic checkpoints. Uninterrupted chunks are the same as one learn() call;
        # after a lost process the run continues from the last checkpoint to the same length.
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        from wildfire_rl.common_control_rl import policy_digest
        cases, _ = small_cases()
        settings = dict(bl.TUNE_CANDIDATES["K1"], n_steps=16, batch_size=16, n_epochs=2)
        one = bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 96, seed=5, settings=settings)
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp) / "m.partial.zip"
            chunked = bl.train_chunked(bl.make_env(cases, 2, SMALL["min_growth"]), 96, seed=5,
                                       settings=settings, partial=part, chunk=32)
            self.assertEqual(policy_digest(chunked), policy_digest(one))
            self.assertFalse(part.exists())  # partial files are removed at the end
            # a run that stopped after 64 of 96 decisions leaves a partial checkpoint ...
            stopped = bl.train_chunked(bl.make_env(cases, 2, SMALL["min_growth"]), 96, seed=5,
                                       settings=settings, partial=part, chunk=32, stop_after=64)
            self.assertIsNone(stopped)
            state = json.loads(part.with_suffix(".json").read_text())
            self.assertEqual(state["decisions"], 64)
            # ... and the next call continues from it to the full length
            resumed = bl.train_chunked(bl.make_env(cases, 2, SMALL["min_growth"]), 96, seed=5,
                                       settings=settings, partial=part, chunk=32)
            self.assertGreaterEqual(resumed.num_timesteps, 96)
            self.assertFalse(part.exists())

    def test_training_writes_learning_diagnostics(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        cases, _ = small_cases()
        with tempfile.TemporaryDirectory() as tmp:
            bl.train(bl.make_env(cases, 2, SMALL["min_growth"]), 32, seed=0, log_dir=Path(tmp) / "log")
            text = (Path(tmp) / "log" / "progress.csv").read_text(encoding="utf-8")
        header = text.splitlines()[0].split(",")
        for key in ("train/entropy_loss", "train/approx_kl", "train/clip_fraction",
                    "train/explained_variance", "time/total_timesteps"):
            self.assertIn(key, header)

    def test_runner_jobs_end_to_end_and_resume(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        import json
        import pickle
        from concurrent.futures import ThreadPoolExecutor
        runner = _runner()
        cases, _ = small_cases()
        cfg = dict(min_noop_growth_cells=SMALL["min_growth"], base_budget=2, target_budgets=[1, 4],
                   eval_budgets=[1, 2, 4],
                   learner=dict(settings=None, base_decisions=16, finetune_decisions=16,
                                training_seeds=[0, 1]),
                   statistics=dict(sign_flip_resamples=200, bootstrap_resamples=100, seed=0,
                                   min_effect=0.01),
                   safety=dict(close_call_margin=0.25))
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = tmp / "sample.pkl"
            with open(path, "wb") as fh:
                pickle.dump(dict(train=cases, eval=cases), fh)
            plan = runner.job_plan(cfg, 1, str(tmp / "ckpt"))
            self.assertEqual(len(plan), 2 + 6 + 14 + 54 + 1)
            log = []
            with ThreadPoolExecutor(3) as pool:
                done = runner.run_jobs(pool, plan, str(path), cfg, tmp / "jobs", 3, log=log.append)
            self.assertEqual(len(log), len(plan))
            for job in ("base-0", "ft4-1", "control-0"):
                self.assertTrue((tmp / "logs" / job / "progress.csv").exists(), job)
            agents = [r for n, d in done.items() if n.startswith("eval-") for r in d["rows"]]
            self.assertEqual(len(agents), 2 * 7 * len(cases))
            rules = [r for n, d in done.items() if n.startswith("rules-eval-") for r in d["rows"]]
            best = {str(b): bl.choose_best_fixed(
                [r for n, d in done.items() if n.startswith("rules-train-") for r in d["rows"]], b)[0]
                for b in (1, 2, 4)}
            out = runner.analyse(cfg, agents, rules, best, [done["oracle-0"]])
            self.assertEqual(len(out["primary_tests"]), 6)
            # Resume: nothing finished runs again; a lost result reruns over its stale checkpoint.
            (tmp / "jobs" / "ft1-0.json").unlink()
            log = []
            with ThreadPoolExecutor(3) as pool:
                again = runner.run_jobs(pool, plan, str(path), cfg, tmp / "jobs", 3, log=log.append)
            self.assertEqual(len(log), 1)
            self.assertIn("ft1-0", log[0])
            self.assertTrue(Path(again["ft1-0"]["checkpoint"]["path"]).exists())
            self.assertEqual(json.loads((tmp / "jobs" / "base-0.json").read_text())["checkpoint"],
                             done["base-0"]["checkpoint"])


def _runner():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_task051_budget_learning.py"
    spec = importlib.util.spec_from_file_location("run_task051", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class RunnerAnalysisTests(unittest.TestCase):
    """The runner's analysis on synthetic rows with known effects (no environment)."""

    def setUp(self):
        self.cfg = dict(base_budget=2, target_budgets=[1, 4], eval_budgets=[1, 2, 4],
                        learner=dict(training_seeds=[1, 2, 3]),
                        statistics=dict(sign_flip_resamples=2000, bootstrap_resamples=500,
                                        seed=0, min_effect=0.01),
                        safety=dict(close_call_margin=0.25))
        fires = ["f%d" % i for i in range(30)]
        rng = np.random.default_rng(3)
        base = {f: 0.2 + 0.01 * rng.random() for f in fires}
        self.rules = [dict(policy=n, budget=b, case="%s@e:%d" % (f, v), saved=base[f] - 0.05,
                           close_calls=1, units_lost=0)
                      for n in bl.RULES for b in (1, 2, 4) for f in fires for v in (0, 1)]
        gain = dict(base=0.0, control=0.0, ft1=0.05, ft4=0.0)
        self.agents = []
        for s in (1, 2, 3):
            for label, budgets in (("base", (1, 2, 4)), ("ft1", (1,)), ("ft4", (4,)),
                                   ("control", (1, 4))):
                for b in budgets:
                    for f in fires:
                        for v in (0, 1):
                            self.agents.append(dict(
                                policy=label, budget=b, seed=s, case="%s@e:%d" % (f, v),
                                saved=base[f] + gain[label] + 0.001 * rng.standard_normal(),
                                close_calls=1, units_lost=0))

    def test_known_effects_are_found_and_absent_effects_are_not(self):
        best = {"1": "downwind", "2": "downwind", "4": "downwind"}
        out = _runner().analyse(self.cfg, self.agents, self.rules, best)
        p, c = out["primary_tests"], out["conclusions"]
        self.assertAlmostEqual(p["C1_base_minus_downwind_B2"]["mean"], 0.05, places=2)
        self.assertTrue(c["C1_base_beats_rules"])
        self.assertTrue(c["finetuning_helps_B1"])
        self.assertFalse(c["finetuning_helps_B4"])
        self.assertFalse(p["C2_ft_minus_base_B4"]["helps"])
        self.assertTrue(p["C2_ft_minus_base_B1"]["helps"])
        self.assertEqual(len(p), 6)
        self.assertTrue(all(v["non_inferior"] for v in out["safety"].values()))

    def test_lost_units_break_non_inferiority(self):
        for r in self.agents:
            if r["policy"] == "ft1":
                r["units_lost"] = 1
        out = _runner().analyse(self.cfg, self.agents, self.rules, {"2": "downwind"})
        self.assertFalse(out["safety"]["ft1_B1"]["non_inferior"])
        self.assertFalse(out["conclusions"]["finetuning_helps_B1"])

    def test_workers_load_one_split_at_a_time(self):
        import pickle
        from types import SimpleNamespace
        runner = _runner()

        def case(name):
            return SimpleNamespace(name=name, landscape=SimpleNamespace(slope_into=1))

        def names(cases):
            return [c.name for c in cases]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.pkl"
            with open(path, "wb") as fh:
                pickle.dump(dict(train=[case("t")], eval=[case("e")]), fh)
            runner._SAMPLE.clear()
            loaded = runner._load(str(path), "train")  # whole-file fallback
            self.assertEqual(names(loaded), ["t"])
            self.assertIsNone(loaded[0].landscape.slope_into)  # slimmed on load
            runner.write_splits(path, dict(train=[case("t2")], eval=[case("e2")]))
            runner._SAMPLE.clear()
            self.assertEqual(names(runner._load(str(path), "eval")), ["e2"])
            self.assertEqual(names(runner._load(str(path), "train")), ["t2"])
            self.assertEqual(len(runner._SAMPLE), 1)
            runner._SAMPLE.clear()

    def test_environment_options_reach_the_jobs_and_drop_the_frozen_oracle(self):
        import pickle
        runner = _runner()
        cfg = dict(base_budget=2, target_budgets=[1, 4], eval_budgets=[1, 2, 4],
                   learner=dict(training_seeds=[0, 1]), min_noop_growth_cells=SMALL["min_growth"])
        with tempfile.TemporaryDirectory() as tmp:
            plan = runner.job_plan(cfg, 3, str(Path(tmp) / "ckpt"))
            self.assertEqual(sum(p[1] == "oracle" for p in plan), 3)
            cfg["environment"] = dict(crew="dozer", standoff=7, trend_features=True)
            plan = runner.job_plan(cfg, 3, str(Path(tmp) / "ckpt"))
            self.assertEqual(sum(p[1] == "oracle" for p in plan), 0)
            cases, _ = small_cases()
            path = Path(tmp) / "sample.pkl"
            with open(path, "wb") as fh:
                pickle.dump(dict(train=cases, eval=cases), fh)
            runner._SAMPLE.clear()
            rows = runner._rules_job(str(path), cfg, "eval", "downwind", 2)["rows"]
            runner._SAMPLE.clear()
            self.assertEqual(len(rows), len(cases))
            env = bl.make_env(cases, 2, SMALL["min_growth"], **runner.env_options(cfg))
            self.assertEqual((env.crew, env.standoff, env.trend_features), ("dozer", 7, True))
        with self.assertRaises(SystemExit):
            runner.env_options(dict(environment=dict(wind=2)))

    def test_only_selects_frozen_jobs_whose_dependencies_are_met(self):
        runner = _runner()
        cfg = dict(base_budget=2, target_budgets=[1, 4], eval_budgets=[1, 2, 4],
                   learner=dict(training_seeds=list(range(10))))
        with tempfile.TemporaryDirectory() as tmp:
            plan = runner.job_plan(cfg, 3, str(Path(tmp) / "ckpt"))
            got = runner.select_jobs(plan, "base-0,base-1,base-2", Path(tmp) / "jobs")
            self.assertEqual([p[0] for p in got], ["base-0", "base-1", "base-2"])
            with self.assertRaises(SystemExit):
                runner.select_jobs(plan, "base-0,nonsense", Path(tmp) / "jobs")
            with self.assertRaises(SystemExit):
                runner.select_jobs(plan, "ft1-0", Path(tmp) / "jobs")
            (Path(tmp) / "jobs").mkdir()
            (Path(tmp) / "jobs" / "base-0.json").write_text("{}")
            self.assertEqual(len(runner.select_jobs(plan, "ft1-0", Path(tmp) / "jobs")), 1)

    def test_config_must_match_the_tested_constants(self):
        with self.assertRaises(SystemExit):
            _runner().check_config(dict(task="TASK-051", seeds=dict(train=[1], eval=[2])))

    def test_v2_config_accepts_only_an_unchanged_tuning_candidate(self):
        import json
        runner = _runner()
        root = Path(__file__).resolve().parents[1]
        cfg = json.loads((root / "configs" / "frozen" / "task-051-budget-learning-v1.json")
                         .read_text(encoding="utf-8"))
        cfg["adr"] = "ADR-073"
        cfg["learner"]["tuned_candidate"] = "K2"
        cfg["learner"]["settings"] = dict(bl.TUNE_CANDIDATES["K2"])
        runner.check_config(cfg)  # accepted
        cfg["learner"]["settings"]["learning_rate"] = 5e-4
        with self.assertRaises(SystemExit):
            runner.check_config(cfg)
        cfg["learner"]["settings"] = dict(bl.TUNE_CANDIDATES["K2"])
        cfg["learner"]["tuned_candidate"] = "K9"
        with self.assertRaises(SystemExit):
            runner.check_config(cfg)

    def test_unpaired_agent_rows_are_refused(self):
        self.agents = [r for r in self.agents if not (r["seed"] == 2 and r["case"] == "f0@e:1")]
        with self.assertRaises(ValueError):
            _runner().analyse(self.cfg, self.agents, self.rules, {"2": "downwind"})

    def test_oracle_and_budget_differences_are_secondary_only(self):
        oracle = [dict(case="f%d@e:%d" % (i, v), oracle={"1": 0.5, "2": 0.6, "4": 0.7},
                       cross_seed={"1": 0.4, "2": None, "4": 0.6}) for i in range(30) for v in (0, 1)]
        out = _runner().analyse(self.cfg, self.agents, self.rules, {"2": "downwind"}, oracle)
        sec = out["secondary_means"]
        self.assertAlmostEqual(sec["oracle_upper_bound_B4"], 0.7)
        self.assertAlmostEqual(sec["oracle_cross_seed_B1"], 0.4)
        self.assertNotIn("oracle_cross_seed_B2", sec)
        self.assertAlmostEqual(sec["downwind_B4_minus_B1"], 0.0)
        self.assertEqual(len(out["primary_tests"]), 6)


if __name__ == "__main__":
    unittest.main()
