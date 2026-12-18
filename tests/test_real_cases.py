"""TASK-052 (ADR-083): real FEDS TRAIN fires on the dispatch platform (phase 4).

Written before the code. Unit tests use small procedural fires from the unit-test seed range
(74000-74099) and hand-made FEDS-like inputs; the real rasters are only read by the
local-data test at the end. No VALIDATION or TEST data is opened.
"""
import json
import tempfile
import unittest
from datetime import datetime, timezone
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
from wildfire_rl import real_cases as rc
from wildfire_rl import synthetic_real_cases as src

S2 = dict(crew="dozer", standoff=7, trend_features=True)
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "frozen" / "task-052-real-train-v1.json"
UNIT_SALT = "TASK052-unit"
_CACHE = {}


def _has_pyproj():
    try:
        import pyproj  # noqa: F401
    except ImportError:
        return False
    return True


def fake_inputs(size=256, scenario_id="fake-fire-1", split="train"):
    """A FEDS-like ``load_case_inputs`` result: grass with an urban block, a small start."""
    fuel = np.full((size, size), 2, dtype=np.int16)
    fuel[150:160, 150:170] = 91
    fuel[0:3, 0:3] = -9999  # nodata goes to barren
    elevation = np.zeros((size, size))
    scar = np.zeros((size, size), dtype=bool)
    front = np.zeros((size, size), dtype=bool)
    scar[120:124, 120:124] = True
    front[119:125, 119:125] = True
    front &= ~scar
    segments = [{"start_utc": "2019-08-01T09:30:00+00:00", "end_utc": "2019-08-01T21:30:00+00:00",
                 "gridmet_values": {"vs": {"value": 5.0}, "th": {"value": 270.0},
                                    "fm100": {"value": 8.0}}},
                {"start_utc": "2019-08-01T21:30:00+00:00", "end_utc": "2019-08-02T09:30:00+00:00",
                 "gridmet_values": {"vs": {"value": 3.0}, "th": {"value": 180.0},
                                    "fm100": {"value": 9.0}}}]
    grid = {"crs": "EPSG:5070", "raster_transform": [180.0, 0.0, -2000000.0, 0.0, -180.0,
                                                     2000000.0]}
    return dict(split=split, scenario_id=scenario_id, scar=scar, front=front, fuel=fuel,
                elevation=elevation, receipt={"grid": grid}, receipt_sha256="0" * 64,
                weather={"segments": segments})


def small_line_cases():
    """Three small procedural fires with an urban block added near each start."""
    if "cases" not in _CACHE:
        cases = []
        for seed in (74000, 74001, 74002):
            c = pb.make_synthetic_case(seed, shape=(64, 64), min_growth_cells=30)
            fuel = c.landscape.fuel.copy()
            r, col = np.argwhere(c.scar | c.front).mean(axis=0).astype(int)
            fuel[max(r - 12, 0):r - 4, max(col - 12, 0):col + 12] = 91
            land = pb._landscape_like(c.landscape, fuel)
            cases.append(pb.LineCase(name="real-unit-%d" % seed, landscape=land,
                                     scar=c.scar & land.burnable, front=c.front & land.burnable,
                                     weather=c.weather, seed=c.seed, params=c.params))
        _CACHE["cases"] = cases
    return _CACHE["cases"]


class ConstantsTests(unittest.TestCase):
    def test_constants_match_adr083(self):
        self.assertEqual(rc.SALT, "TASK052-train")
        self.assertEqual(rc.VARIANTS, (0, 1))
        self.assertEqual(rc.MAP_SIZE, 256)
        self.assertEqual(rc.WIND_ADJUSTMENT, pb.ALIGNED_WIND_ADJUSTMENT)
        self.assertEqual(rc.WIND_ADJUSTMENT, 0.1)
        self.assertEqual(rc.MIN_GROWTH_CELLS, bl.MIN_GROWTH_CELLS)
        self.assertEqual(rc.MIN_FIRES, 20)
        self.assertEqual(rc.URBAN_FUEL, 91)
        self.assertEqual(rc.URBAN_MIN_ZONE_NOOP, pr.MIN_ZONE_NOOP)

    def test_salt_is_new(self):
        used = set(hy.USED_TEST_SALTS) | {hy.T2.salt, hy.T3.salt, bl.TRAIN_SALT, bl.EVAL_SALT,
                                          pr.TEST_ZONE_SALT, pr.TRAIN_ZONE_SALT}
        self.assertNotIn(rc.SALT, used)


@unittest.skipUnless(_has_pyproj(), "pyproj (geo extra) is needed for the map centre")
class EpisodeTests(unittest.TestCase):
    def test_full_raster_and_training_wind(self):
        spec, meta = src.build_real_episode(fake_inputs(), crop_size=rc.MAP_SIZE,
                                            wind_adjustment=rc.WIND_ADJUSTMENT)
        self.assertEqual(spec.landscape.shape, (256, 256))
        self.assertEqual((meta["crop_offset_row"], meta["crop_offset_col"]), (0, 0))
        self.assertEqual(meta["crop_size"], 256)
        self.assertEqual(meta["wind_adjustment"], 0.1)
        self.assertEqual(meta["initial_cells_outside_crop"], 0)
        self.assertAlmostEqual(spec.weather.steps[0].wind_midflame_m_s, 0.5)
        self.assertAlmostEqual(spec.weather.steps[0].wind_to_deg, 90.0)

    def test_defaults_are_unchanged(self):
        spec, meta = src.build_real_episode(fake_inputs())
        self.assertEqual(spec.landscape.shape, (src.CROP, src.CROP))
        self.assertEqual(meta["wind_adjustment"], src.REAL_WIND_ADJUSTMENT)
        self.assertAlmostEqual(spec.weather.steps[0].wind_midflame_m_s,
                               src.REAL_WIND_ADJUSTMENT * 5.0)

    def test_line_case_keeps_everything_and_has_60_hours(self):
        spec, _ = src.build_real_episode(fake_inputs(), crop_size=256, wind_adjustment=0.1)
        case = rc.line_case(spec)
        self.assertIsInstance(case, pb.LineCase)
        self.assertEqual(case.name, spec.name)
        self.assertEqual(case.seed, spec.seed)
        self.assertEqual(len(case.weather), pb.TOTAL_HOURS)
        self.assertEqual(case.weather, tuple(spec.weather.steps[:pb.TOTAL_HOURS]))
        self.assertTrue(np.array_equal(case.scar, spec.scar))
        self.assertTrue(np.array_equal(case.front, spec.front))
        self.assertTrue(np.array_equal(case.landscape.fuel, spec.landscape.fuel))
        self.assertEqual(case.params, spec.params)

    def test_line_case_refuses_short_weather_and_other_map_sizes(self):
        spec, _ = src.build_real_episode(fake_inputs(), crop_size=256, wind_adjustment=0.1)
        from dataclasses import replace
        short = replace(spec, weather=type(spec.weather)(spec.weather.steps[:40]))
        with self.assertRaises(ValueError):
            rc.line_case(short)
        small, _ = src.build_real_episode(fake_inputs(), crop_size=128, wind_adjustment=0.1)
        with self.assertRaises(ValueError):
            rc.line_case(small)


class LoaderGuardTests(unittest.TestCase):
    def test_test_split_is_refused_before_any_file(self):
        missing = Path(tempfile.gettempdir()) / "no-such-manifest.json"
        for split in ("test", "TEST", "2024", ""):
            with self.assertRaises(ValueError):
                rc.load_real_line_cases(split, manifest_path=missing, weather_path=missing,
                                        input_root=missing)

    def test_train_then_validation_only(self):
        self.assertEqual(rc.PHASE4_SPLIT, "train")
        self.assertEqual(rc.VALIDATION_SPLIT, "validation")
        self.assertEqual(rc.SPLITS, ("train", "validation"))


class SetTests(unittest.TestCase):
    def build(self, min_growth=30, zone_min=3):
        return rc.build_real_set(small_line_cases(), UNIT_SALT, rc.VARIANTS,
                                 min_growth=min_growth, zone_min=zone_min)

    def test_variants_are_named_seeded_and_deterministic(self):
        cases, zones, log = self.build()
        again, zones2, _ = self.build()
        self.assertEqual([c.name for c in cases], [c.name for c in again])
        self.assertEqual([c.seed for c in cases], [c.seed for c in again])
        for c in cases:
            fire, tag = c.name.split("@")
            self.assertIn(fire, [b.name for b in small_line_cases()])
            self.assertTrue(tag.startswith(UNIT_SALT + ":"))
        self.assertEqual(sorted(zones), sorted(zones2))
        self.assertEqual(log["fires"], 3)
        self.assertEqual(log["salt"], UNIT_SALT)

    def test_floor_drops_and_logs_without_replacing(self):
        _, _, base = self.build()
        growth = {v["case"]: v["noop_new_cells"] for v in base["variants"]}
        floor = sorted(growth.values())[len(growth) // 2]
        cases, _, log = self.build(min_growth=floor)
        kept = {c.name for c in cases}
        self.assertEqual(kept, {n for n, g in growth.items() if g >= floor})
        self.assertEqual({d["case"] for d in log["excluded_variants"]},
                         {n for n, g in growth.items() if g < floor})
        accepted = {bl.fire_of(n) for n in kept}
        self.assertEqual(sorted(log["accepted_fires"]), sorted(accepted))
        self.assertEqual(sorted(log["fires_below_floor"]),
                         sorted({bl.fire_of(n) for n in growth} - accepted))

    def test_urban_zone_is_fuel_91_outside_the_start(self):
        cases, zones, log = self.build()
        self.assertTrue(zones, "the unit fires have urban blocks that burn")
        for c in cases:
            if c.name not in zones:
                continue
            z = zones[c.name]
            expected = (c.landscape.fuel == 91) & c.landscape.burnable & ~(c.scar | c.front)
            self.assertTrue(np.array_equal(z, expected))
            self.assertGreaterEqual(log["urban"][c.name]["zone_noop_cells"], 3)
        kept, no_zones, _ = self.build(zone_min=10 ** 6)
        self.assertEqual(no_zones, {})
        self.assertEqual([c.name for c in kept], [c.name for c in cases])
        self.assertTrue(set(zones) <= {c.name for c in cases})

    def test_edge_and_growth_are_logged_for_every_variant(self):
        _, _, log = self.build()
        self.assertEqual(len(log["variants"]), 3 * len(rc.VARIANTS))
        for v in log["variants"]:
            self.assertIn("noop_edge", v)
            self.assertIn("noop_new_cells", v)
            self.assertIn("urban_cells", v)

    def test_used_salts_are_refused(self):
        for salt in ("TASK057-test2", "TASK057-test3", "TASK051-train", "TASK048-alt",
                     "TASK007-zone", ""):
            with self.assertRaises(ValueError):
                rc.build_real_set(small_line_cases(), salt, rc.VARIANTS, min_growth=30)

    def test_cases_run_in_the_dispatch_env(self):
        cases, _, _ = self.build()
        env = bl.make_env(cases, 2, 30, **S2)
        row = bl.run_policy(env, 0, 2, bl.rule_actor("downwind"))
        self.assertEqual(row["budget"], 2)
        self.assertIsInstance(row["saved"], float)


def _runner():
    import importlib.util
    path = ROOT / "scripts" / "run_task052_real_train.py"
    spec = importlib.util.spec_from_file_location("run_task052", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _small_cfg(seeds, v3=None, P=None):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg = json.loads(json.dumps(cfg))
    cfg.update(min_noop_growth_cells=30, training_seeds=seeds, min_fires=1,
               v3_models=v3 or {}, P_models=P or {})
    cfg["urban_zone"]["min_zone_noop"] = 3
    cfg["statistics"].update(sign_flip_resamples=500, bootstrap_resamples=200)
    return cfg


class AnalysisTests(unittest.TestCase):
    """The gate and descriptive analysis on synthetic rows with a known effect."""

    def setUp(self):
        self.seeds = [0, 1, 2]
        self.cfg = _small_cfg(self.seeds)
        self.fires = ["fire%d" % i for i in range(30)]
        rng = np.random.default_rng(3)
        self.base = {f: 0.2 + 0.1 * rng.random() for f in self.fires}

    def rows(self, a_effect=0.02, a_close=1, b1_same=True):
        def row(policy, b, f, v, saved, seed=None, close=1, actions=(3, 0, 0, 0)):
            r = dict(policy=policy, budget=b, case="%s@%s:%d" % (f, rc.SALT, v), saved=saved,
                     ret=saved, lines=1, units_lost=0, close_calls=close, retreats=0, invalid=0,
                     fire_out_early=False, actions=list(actions))
            if seed is not None:
                r["seed"] = seed
            return r
        rules = [row(n, b, f, v, self.base[f]) for n in self.cfg["rules"]
                 for b in ([1, 2, 4] if n == "downwind" else [2])
                 for f in self.fires for v in (0, 1)]
        agents = []
        for s in self.seeds:
            for f in self.fires:
                for v in (0, 1):
                    for b in (1, 2, 4):
                        eff = 0.0 if b == 1 else a_effect
                        if b == 1 and not b1_same:
                            eff = 0.05
                        agents.append(row("A", b, f, v, self.base[f] + eff, s,
                                          close=a_close if b == 2 else 1))
                    agents.append(row("v3", 2, f, v, self.base[f] - 0.01, s))
        urban = []
        for f in self.fires[:5]:
            for n in ("downwind", pr.TOWARD_ZONE):
                urban.append(dict(row(n, 2, f, 0, self.base[f]), priority_loss=0.8))
            for s in self.seeds:
                urban.append(dict(row("P", 2, f, 0, self.base[f], s), priority_loss=0.7))
        return dict(agents=agents, rules=rules, urban=urban)

    def analyse(self, rows, loaded=98):
        prep = dict(fires_loaded=loaded, fires_total=98, accepted_fires=len(self.fires))
        return _runner().analyse(self.cfg, rows, prep)

    def test_positive_effect_passes_the_gate(self):
        out = self.analyse(self.rows())
        g = out["gate_D6"]
        self.assertTrue(g["technical"])
        self.assertTrue(g["performance"])
        self.assertTrue(g["safety"])
        self.assertTrue(g["passes"])
        main = out["A_minus_downwind"]["B2"]
        self.assertAlmostEqual(main["mean"], 0.02, places=6)
        for key in ("median", "positive", "negative", "zero", "ci95", "p", "seed_min",
                    "seed_max", "win_share", "mean_without_largest", "fires"):
            self.assertIn(key, main)
        self.assertNotIn("p_holm", main)
        self.assertIn("B1", out["A_minus_downwind"])
        self.assertIn("B4", out["A_minus_downwind"])
        self.assertIn("v3_minus_downwind_B2", out["descriptive"])
        self.assertIn("sector3_B2", out["means"])
        self.assertEqual(out["urban"]["variants"], 5)
        self.assertAlmostEqual(out["urban"]["priority_loss"]["P"], 0.7)

    def test_negative_effect_closes_the_gate(self):
        out = self.analyse(self.rows(a_effect=-0.01))
        self.assertFalse(out["gate_D6"]["performance"])
        self.assertFalse(out["gate_D6"]["passes"])

    def test_zero_effect_passes_the_performance_part(self):
        self.assertTrue(self.analyse(self.rows(a_effect=0.0))["gate_D6"]["performance"])

    def test_safety_breach_closes_the_gate(self):
        out = self.analyse(self.rows(a_close=3))
        self.assertFalse(out["gate_D6"]["safety"])
        self.assertFalse(out["gate_D6"]["passes"])

    def test_failed_budget_one_check_closes_the_gate(self):
        out = self.analyse(self.rows(b1_same=False))
        self.assertFalse(out["budget_one_check"]["ok"])
        self.assertFalse(out["gate_D6"]["technical"])
        self.assertFalse(out["gate_D6"]["passes"])

    def test_missing_fires_close_the_gate(self):
        out = self.analyse(self.rows(), loaded=97)
        self.assertFalse(out["gate_D6"]["technical"])

    def test_unpaired_rows_are_refused(self):
        rows = self.rows()
        rows["agents"] = rows["agents"][1:]
        with self.assertRaises(ValueError):
            self.analyse(rows)


class ConfigTests(unittest.TestCase):
    def test_frozen_config_matches_the_module(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        _runner().check_config(cfg)
        self.assertEqual(cfg["adr"], "ADR-083")
        self.assertEqual(cfg["map_size"], 256)
        self.assertEqual(cfg["wind_adjustment"], 0.1)
        self.assertEqual(cfg["variants"], [0, 1])
        self.assertEqual(cfg["min_noop_growth_cells"], 500)
        self.assertEqual(cfg["data"]["split"], "train")
        self.assertEqual(len(cfg["v3_models"]), 10)
        self.assertEqual(len(cfg["P_models"]), 10)
        for bad in (dict(cfg, map_size=128), dict(cfg, wind_adjustment=0.3),
                    dict(cfg, salt="TASK057-test2"), dict(cfg, data=dict(cfg["data"], split="test")),
                    dict(cfg, gate_D6=dict(cfg["gate_D6"], min_mean_difference=-0.01))):
            with self.assertRaises(SystemExit):
                _runner().check_config(bad)

    def test_v3_models_are_the_adr079_models(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        a = json.loads((ROOT / "configs" / "frozen" / "task-057-hybrid-v1.json").read_text(
            encoding="utf-8"))["hybrid_A"]["models"]
        self.assertEqual(cfg["v3_models"], a)


class RunnerTests(unittest.TestCase):
    def test_job_plan_counts(self):
        cfg = _small_cfg([0, 1])
        plan = _runner().job_plan(cfg, urban=True)
        names = [p[0] for p in plan]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(sum(n.startswith("A-") for n in names), 2 * 3)
        self.assertEqual(sum(n.startswith("v3-") for n in names), 2)
        self.assertEqual(sum(n.startswith("rules-") for n in names), 3 + 8)
        self.assertEqual(sum(n.startswith("urbanP-") for n in names), 2)
        self.assertEqual(sum(n.startswith("urban-rules-") for n in names), 2)
        self.assertFalse(any(n.startswith("urban") for n in (p[0] for p in
                                                            _runner().job_plan(cfg, urban=False))))

    def test_runner_end_to_end(self):
        try:
            import sb3_contrib  # noqa: F401
        except ImportError as exc:
            self.skipTest("sb3_contrib/torch (RL extra) not installed: %s" % exc)
        import pickle
        from concurrent.futures import ThreadPoolExecutor
        runner = _runner()
        cases, zones, log = rc.build_real_set(small_line_cases(), UNIT_SALT, rc.VARIANTS,
                                              min_growth=30, zone_min=3)
        settings = dict(bl.TUNE_CANDIDATES["K1e"], n_steps=16, batch_size=16, n_epochs=2)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            seeds, v3, P = [0, 1], {}, {}
            for s in seeds:
                m = bl.train(bl.make_env(cases, 2, 30, **S2), 16, seed=s, settings=settings)
                v3[str(s)] = bl.save_model(m, tmp / ("seed%d-base.zip" % s))
                penv = pr.make_priority_env(cases, zones, 2, 10, 30, **S2)
                P[str(s)] = bl.save_model(pr.widen_model(m, penv, settings, seed=s),
                                          tmp / ("seed%d-P.zip" % s))
            cfg = _small_cfg(seeds, v3, P)
            path = tmp / "real-train.pkl"
            with open(path, "wb") as fh:
                pickle.dump(dict(cases=cases, zones=zones), fh)
            plan = runner.job_plan(cfg, urban=True)
            with ThreadPoolExecutor(3) as pool:
                done = runner.run_jobs(pool, plan, str(path), cfg, tmp / "jobs", 3,
                                       log=lambda m: None)
            # a second call resumes from the written jobs and runs nothing
            with ThreadPoolExecutor(1) as pool:
                again = runner.run_jobs(pool, plan, str(path), cfg, tmp / "jobs", 1,
                                        log=lambda m: self.fail("re-ran " + m))
            self.assertEqual(sorted(done), sorted(again))
            rows = runner.collect(done)
            prep = dict(fires_loaded=98, fires_total=98, accepted_fires=len(log["accepted_fires"]))
            out = runner.analyse(cfg, rows, prep)
            self.assertTrue(out["budget_one_check"]["ok"])
            self.assertIn("passes", out["gate_D6"])
            self.assertEqual(out["urban"]["variants"], len(zones))


VAL_CONFIG = ROOT / "configs" / "frozen" / "task-052-real-validation-v1.json"


def _val_cfg(seeds):
    cfg = json.loads(VAL_CONFIG.read_text(encoding="utf-8"))
    cfg.update(min_noop_growth_cells=30, training_seeds=seeds, v3_models={}, P_models={})
    cfg["statistics"].update(sign_flip_resamples=500, bootstrap_resamples=200)
    return cfg


class ValidationConstantsTests(unittest.TestCase):
    def test_constants_match_adr084(self):
        self.assertEqual(rc.VALIDATION_SALT, "TASK052-validation")
        self.assertNotEqual(rc.VALIDATION_SALT, rc.SALT)
        self.assertEqual(rc.MIN_FIRES_FOR_TEST, 5)
        self.assertEqual(rc.NONINFERIORITY_MARGIN, 0.02)

    def test_validation_salt_builds_and_differs_from_train(self):
        a, _, _ = rc.build_real_set(small_line_cases()[:1], rc.VALIDATION_SALT, (0,), min_growth=0)
        b, _, _ = rc.build_real_set(small_line_cases()[:1], rc.SALT, (0,), min_growth=0)
        self.assertNotEqual(a[0].seed, b[0].seed)
        self.assertIn("@TASK052-validation:0", a[0].name)


class ValidationAnalysisTests(AnalysisTests):
    """The ADR-084 verdicts on synthetic rows with a known effect."""

    def setUp(self):
        super().setUp()
        self.cfg = _val_cfg(self.seeds)
        self.fires = self.fires[:12]

    def analyse(self, rows, loaded=20, accepted=None):
        prep = dict(fires_loaded=loaded, fires_total=20,
                    accepted_fires=len(self.fires) if accepted is None else accepted)
        return _runner().analyse(self.cfg, rows, prep)

    def test_clear_gain_is_better(self):
        d = self.analyse(self.rows(a_effect=0.03))["decision"]
        self.assertTrue(d["test_allowed"])
        self.assertTrue(d["non_inferior"])
        self.assertTrue(d["better"])
        self.assertEqual(d["verdict"], "better")

    def test_no_difference_is_not_worse(self):
        d = self.analyse(self.rows(a_effect=0.0))["decision"]
        self.assertTrue(d["non_inferior"])
        self.assertFalse(d["better"])
        self.assertEqual(d["verdict"], "not_worse")

    def test_large_loss_is_not_shown(self):
        d = self.analyse(self.rows(a_effect=-0.03))["decision"]
        self.assertFalse(d["non_inferior"])
        self.assertEqual(d["verdict"], "not_shown")

    def test_few_fires_is_descriptive_only(self):
        d = self.analyse(self.rows(a_effect=0.03), accepted=4)["decision"]
        self.assertFalse(d["test_allowed"])
        self.assertIsNone(d["non_inferior"])
        self.assertEqual(d["verdict"], "descriptive_only")

    def test_safety_or_technical_failure_is_failed_check(self):
        self.assertEqual(self.analyse(self.rows(a_close=3))["decision"]["verdict"], "failed_check")
        self.assertEqual(self.analyse(self.rows(b1_same=False))["decision"]["verdict"], "failed_check")
        self.assertEqual(self.analyse(self.rows(), loaded=19)["decision"]["verdict"], "failed_check")

    def test_no_train_gate_in_validation(self):
        out = self.analyse(self.rows())
        self.assertNotIn("gate_D6", out)
        self.assertIn("A_minus_downwind", out)

    # the phase-4 gate tests do not apply to the validation config
    test_positive_effect_passes_the_gate = None
    test_negative_effect_closes_the_gate = None
    test_zero_effect_passes_the_performance_part = None
    test_safety_breach_closes_the_gate = None
    test_failed_budget_one_check_closes_the_gate = None
    test_missing_fires_close_the_gate = None


class ValidationConfigTests(unittest.TestCase):
    def test_frozen_validation_config_matches_the_module(self):
        cfg = json.loads(VAL_CONFIG.read_text(encoding="utf-8"))
        runner = _runner()
        runner.check_config(cfg)
        self.assertEqual(cfg["adr"], "ADR-084")
        self.assertEqual(cfg["data"]["split"], "validation")
        self.assertEqual(cfg["data"]["fires"], 20)
        self.assertEqual(cfg["decision"]["margin"], 0.02)
        self.assertEqual(cfg["decision"]["min_fires_for_test"], 5)
        train = json.loads(CONFIG.read_text(encoding="utf-8"))
        for key in ("map_size", "wind_adjustment", "variants", "min_noop_growth_cells",
                    "environment", "rules", "policies", "v3_models", "P_models", "urban_zone",
                    "statistics", "safety", "first_rule", "training_seeds"):
            self.assertEqual(cfg[key], train[key], key)
        for bad in (dict(cfg, data=dict(cfg["data"], split="test")),
                    dict(cfg, salt=rc.SALT),
                    dict(cfg, decision=dict(cfg["decision"], margin=0.05)),
                    dict(cfg, decision=dict(cfg["decision"], min_fires_for_test=2)),
                    dict(cfg, wind_adjustment=0.3)):
            with self.assertRaises(SystemExit):
                runner.check_config(bad)

    def test_input_reference_is_the_committed_coverage_report(self):
        cfg = json.loads(VAL_CONFIG.read_text(encoding="utf-8"))
        ref = ROOT / cfg["data"]["input_reference"]
        import hashlib
        self.assertEqual(hashlib.sha256(ref.read_bytes()).hexdigest(),
                         cfg["data"]["input_reference_sha256"])
        data = json.loads(ref.read_text(encoding="utf-8"))
        self.assertEqual(data["split"], "validation")
        self.assertEqual(len(data["cases"]), 20)

    def test_paths_depend_on_the_split(self):
        runner = _runner()
        val = json.loads(VAL_CONFIG.read_text(encoding="utf-8"))
        train = json.loads(CONFIG.read_text(encoding="utf-8"))
        self.assertNotEqual(runner.paths_for(val), runner.paths_for(train))
        self.assertIn("validation", str(runner.paths_for(val)["manifest"]))
        self.assertIn("validation", runner.paths_for(val)["pickle"])


class ReceiptTests(unittest.TestCase):
    def test_fuel_and_terrain_hashes_are_compared(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for sid, fuel in (("a", "f" * 64), ("b", "x" * 64)):
                (tmp / sid).mkdir()
                (tmp / sid / "input-receipt.json").write_text(json.dumps(dict(
                    scenario_id=sid, fuel=dict(sha256=fuel), terrain=dict(sha256="t" * 64),
                    initial_feds_state=dict(mask_sha256="m" * 64, burn_scar_cells=3,
                                            active_front_cells=2))), encoding="utf-8")
            ref = dict(cases=[dict(scenario_id="a", fuel_sha256="f" * 64, terrain_sha256="t" * 64,
                                   mask_sha256="z" * 64),
                              dict(scenario_id="b", fuel_sha256="f" * 64, terrain_sha256="t" * 64,
                                   mask_sha256="z" * 64)])
            out = _runner().compare_receipts(tmp, ref, ["a", "b"])
            self.assertEqual(out["fuel_match"], 1)
            self.assertEqual(out["terrain_match"], 2)
            self.assertEqual(out["mismatches"], [dict(scenario_id="b", fields=["fuel"])])
            self.assertEqual(out["masks"]["a"], dict(burn_scar_cells=3, active_front_cells=2))


class LocalDataTests(unittest.TestCase):
    def test_one_real_train_fire_on_the_full_raster(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        root = Path(*ROOT.parts[:ROOT.parts.index(".worktrees")]) if ".worktrees" in ROOT.parts else ROOT
        weather, inputs = root / cfg["data"]["weather"], root / cfg["data"]["input_root"]
        if not weather.is_file() or not inputs.is_dir():
            self.skipTest("phase-4 inputs are not copied to the main clone yet")
        try:
            import rasterio  # noqa: F401
            import pyproj  # noqa: F401
        except ImportError as exc:
            self.skipTest("rasterio/pyproj (geo extra) needed: %s" % exc)
        [(case, meta)] = rc.load_real_line_cases(
            "train", weather_path=weather, input_root=inputs,
            scenario_ids=["fpa-fod-400300427-plateau"])
        self.assertEqual(case.landscape.shape, (256, 256))
        self.assertEqual(meta["crop_size"], 256)
        self.assertEqual(meta["wind_adjustment"], 0.1)
        self.assertEqual(len(case.weather), pb.TOTAL_HOURS)


# ----------------------------------------------------------------- ADR-085 (TEST 2024, once)

TEST_CONFIG = ROOT / "configs" / "frozen" / "task-052-real-test-v1.json"


def _test_cfg(seeds):
    cfg = json.loads(TEST_CONFIG.read_text(encoding="utf-8"))
    cfg.update(min_noop_growth_cells=30, training_seeds=seeds, v3_models={}, P_models={})
    cfg["statistics"].update(sign_flip_resamples=500, bootstrap_resamples=200)
    return cfg


class TestSplitConstantsTests(unittest.TestCase):
    def test_constants_match_adr085(self):
        self.assertEqual(rc.TEST_SPLIT, "test")
        self.assertEqual(rc.TEST_SALT, "TASK052-test")
        self.assertNotIn(rc.TEST_SALT, rc._USED)
        self.assertNotIn(rc.TEST_SALT, (rc.SALT, rc.VALIDATION_SALT))
        self.assertEqual(rc.SPLITS, ("train", "validation"))

    def test_test_salt_builds_and_differs(self):
        a, _, _ = rc.build_real_set(small_line_cases()[:1], rc.TEST_SALT, (0,), min_growth=0)
        b, _, _ = rc.build_real_set(small_line_cases()[:1], rc.VALIDATION_SALT, (0,), min_growth=0)
        self.assertNotEqual(a[0].seed, b[0].seed)
        self.assertIn("@TASK052-test:0", a[0].name)

    def test_test_split_needs_the_unchanged_plan(self):
        missing = Path(tempfile.gettempdir()) / "no-such-manifest.json"
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "plan.json"
            changed.write_text(TEST_CONFIG.read_text(encoding="utf-8") + " ", encoding="utf-8")
            for plan in (None, changed):
                with self.assertRaises(ValueError):
                    rc.load_real_line_cases("test", manifest_path=missing, weather_path=missing,
                                            input_root=missing, test_plan=plan)


class TestEpisodeTests(unittest.TestCase):
    @unittest.skipUnless(_has_pyproj(), "pyproj needed")
    def test_test_inputs_build_only_with_the_plan(self):
        inputs = fake_inputs(split="test")
        with self.assertRaises(ValueError):
            src.build_real_episode(inputs, crop_size=rc.MAP_SIZE)
        spec, meta = src.build_real_episode(inputs, crop_size=rc.MAP_SIZE, test_plan=TEST_CONFIG)
        self.assertEqual(spec.landscape.shape, (rc.MAP_SIZE, rc.MAP_SIZE))


class TestAnalysisTests(ValidationAnalysisTests):
    """ADR-085 uses the ADR-084 verdicts; the fire count comes from the prepared cohort."""

    def setUp(self):
        super().setUp()
        self.cfg = _test_cfg(self.seeds)

    def analyse(self, rows, loaded=17, accepted=None, total=17):
        prep = dict(fires_loaded=loaded, fires_total=total,
                    accepted_fires=len(self.fires) if accepted is None else accepted)
        return _runner().analyse(self.cfg, rows, prep)

    def test_cohort_size_is_not_fixed_in_advance(self):
        self.assertIsNone(self.cfg["data"]["fires"])
        self.assertEqual(self.analyse(self.rows(a_effect=0.0), loaded=40, total=40)
                         ["decision"]["verdict"], "not_worse")
        self.assertEqual(self.analyse(self.rows(a_effect=0.0), loaded=39, total=40)
                         ["decision"]["verdict"], "failed_check")
        self.assertEqual(self.analyse(self.rows(a_effect=0.0), loaded=0, total=0)
                         ["decision"]["verdict"], "failed_check")


class TestConfigTests(unittest.TestCase):
    def test_frozen_test_config_matches_the_module(self):
        cfg = json.loads(TEST_CONFIG.read_text(encoding="utf-8"))
        runner = _runner()
        runner.check_config(cfg)
        self.assertEqual(cfg["adr"], "ADR-085")
        self.assertEqual(cfg["salt"], rc.TEST_SALT)
        self.assertEqual(cfg["data"]["split"], "test")
        self.assertEqual(cfg["data"]["year"], 2024)
        self.assertIsNone(cfg["data"]["fires"])
        self.assertIsNone(cfg["data"]["cohort_rules"]["cap"])
        val = json.loads(VAL_CONFIG.read_text(encoding="utf-8"))
        for key in ("map_size", "wind_adjustment", "variants", "min_noop_growth_cells", "min_fires",
                    "environment", "rules", "policies", "v3_models", "P_models", "urban_zone",
                    "safety", "first_rule", "training_seeds", "outcome", "platform"):
            self.assertEqual(cfg[key], val[key], key)
        for key in ("budget", "margin", "min_fires_for_test", "primary", "secondary",
                    "small_sample", "verdicts"):
            self.assertEqual(cfg["decision"][key], val["decision"][key], key)
        for k in ("sign_flip_resamples", "bootstrap_resamples", "interval", "seed"):
            self.assertEqual(cfg["statistics"][k], val["statistics"][k], k)
        data = cfg["data"]
        for bad in (dict(cfg, salt=rc.VALIDATION_SALT),
                    dict(cfg, data=dict(data, split="validation")),
                    dict(cfg, data=dict(data, fires=20)),
                    dict(cfg, data=dict(data, year=2023)),
                    dict(cfg, data=dict(data, fuel_release="LF2024")),
                    dict(cfg, data=dict(data, feds_md5=dict(data["feds_md5"], perimeter_2024="0" * 32))),
                    dict(cfg, decision=dict(cfg["decision"], margin=0.05)),
                    dict(cfg, decision=dict(cfg["decision"], min_fires_for_test=2)),
                    dict(cfg, gate_D6=dict(budget=2, min_mean_difference=0.0))):
            with self.assertRaises(SystemExit):
                runner.check_config(bad)

    def test_paths_for_test(self):
        runner = _runner()
        paths = runner.paths_for(json.loads(TEST_CONFIG.read_text(encoding="utf-8")))
        self.assertTrue(str(paths["manifest"]).endswith("task-052-real-test-manifest.json"))
        self.assertTrue(str(paths["report"]).endswith("task-052-real-test-v1.json"))
        self.assertEqual(paths["pickle"], "real-test.pkl")

    def test_runner_refuses_a_changed_test_plan_before_writing(self):
        runner = _runner()
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "plan.json"
            changed.write_text(TEST_CONFIG.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            out = Path(tmp) / "out"
            with self.assertRaises((ValueError, SystemExit)):
                runner.main(["prepare", "--config", str(changed), "--out", str(out)])
            self.assertFalse(out.exists())

    def test_scope_follows_the_map_preflight(self):
        runner = _runner()
        preflight = dict(test_cases_loaded=True, cases=[
            dict(scenario_id="a", split="test", fits_grid=True),
            dict(scenario_id="b", split="test", fits_grid=False),
            dict(scenario_id="c", split="test", fits_grid=True)])
        fitting, not_fitting = runner.test_scope(preflight, ["a", "b", "c"])
        self.assertEqual(fitting, ["a", "c"])
        self.assertEqual(not_fitting, ["b"])
        with self.assertRaises(SystemExit):  # every cohort case needs a preflight row
            runner.test_scope(preflight, ["a", "b", "c", "d"])
        with self.assertRaises(SystemExit):
            runner.test_scope(dict(preflight, test_cases_loaded=False), ["a", "b", "c"])

    def test_cohort_build_report_is_checked(self):
        runner = _runner()
        plan_sha = runner.sha256_file(TEST_CONFIG)
        good = dict(schema_version="test2024-cohort-build/1.0", manifest_sha256="m" * 64,
                    test_plan_sha256=plan_sha, replication=dict(passes=True))
        runner.check_cohort_report(good, "m" * 64, plan_sha)
        for bad in (dict(good, manifest_sha256="x" * 64), dict(good, test_plan_sha256="y" * 64),
                    dict(good, replication=dict(passes=False))):
            with self.assertRaises(SystemExit):
                runner.check_cohort_report(bad, "m" * 64, plan_sha)


if __name__ == "__main__":
    unittest.main()
