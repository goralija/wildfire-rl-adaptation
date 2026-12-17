"""ADR-085 (TEST 2024, once): the lock, the 2023 replication gate and the TEST cohort builder.

Written before the code. Nothing here reads a 2024 record: the FPA-FOD screen and the FEDS
crosswalk are replaced by fixtures, and the committed 2023 frame, crosswalk report and cohort
are the only real data used (to show that the builder reproduces the VALIDATION cohort).
"""
import copy
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TEST_CONFIG = ROOT / "configs" / "frozen" / "task-052-real-test-v1.json"
FRAME = ROOT / "data" / "manifests" / "fpa-feds-candidate-frame-v1.json"
COHORT = ROOT / "data" / "manifests" / "feds-episode-cohort-v1.json"
CROSSWALK = ROOT / "reports" / "real-fire-data" / "fpa-feds-candidate-frame-crosswalk-v1.json"


def _load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# FPA-FOD service attributes of one VALIDATION fire, as the service returned them (2026-12-17).
PASS_ATTRS = {
    "objectid": 2491912, "fod_id": 401308187, "fpa_id": "INF-2023-NMGNF-000191",
    "fire_name": "PASS", "mtbs_id": "NM3340610828920230519", "fire_year": 2023,
    "discovery_date": 1684368000000, "discovery_time": "1826", "fire_size": 59883.0,
    "state": "NM", "latitude": 33.4063889, "longitude": -108.2894444,
}


class LockTests(unittest.TestCase):
    def setUp(self):
        from wildfire_rl import test_gate as tg
        self.tg = tg

    def test_the_committed_plan_opens_the_lock(self):
        self.assertEqual(self.tg.TEST_SPLIT, "test")
        self.assertEqual(self.tg.TEST_YEAR, 2024)
        self.assertEqual(self.tg.TEST_PLAN, TEST_CONFIG)
        self.assertEqual(self.tg.require_test_plan(TEST_CONFIG), self.tg.TEST_PLAN_SHA256)

    def test_no_plan_or_a_changed_plan_keeps_it_closed(self):
        with self.assertRaises(ValueError):
            self.tg.require_test_plan(None)
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "plan.json"
            cfg = _json(TEST_CONFIG)
            cfg["decision"]["margin"] = 0.05
            changed.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                self.tg.require_test_plan(changed)
            with self.assertRaises(ValueError):
                self.tg.require_test_plan(Path(tmp) / "missing.json")

    def test_pins_match_the_frozen_plan(self):
        cfg = _json(TEST_CONFIG)
        self.assertEqual(cfg["adr"], "ADR-085")
        self.assertEqual(self.tg.TEST_FEDS_FILE_MD5, {
            "perimeter": {2024: cfg["data"]["feds_md5"]["perimeter_2024"]},
            "fireline": {2024: cfg["data"]["feds_md5"]["fireline_2024"]}})
        self.assertEqual(self.tg.TEST_FUEL_RELEASE, cfg["data"]["fuel_release"])
        self.assertEqual(self.tg.TEST_FUEL_RELEASE, "LF2023")
        self.assertEqual(self.tg.TEST_FUEL_SERVICE, cfg["data"]["fuel_service"])
        self.assertEqual(self.tg.TEST_GRIDMET_YEARS, (2023, 2024, 2025))
        for key in ("manifest", "input_root", "weather"):
            self.assertIn("test2024", cfg["data"][key])

    def test_leakage_reason_is_written_in_the_plan(self):
        rule = _json(TEST_CONFIG)["data"]["fuel_rule"]
        self.assertIn("LF2024 is not used", rule)
        self.assertIn("leakage", rule)

    def test_split_check(self):
        self.assertEqual(self.tg.check_split("train", None), "train")
        self.assertEqual(self.tg.check_split("validation", None), "validation")
        self.assertEqual(self.tg.check_split("test", TEST_CONFIG), "test")
        for split in ("test", "TEST", "2024", ""):
            with self.assertRaises(ValueError):
                self.tg.check_split(split, None)


class FrameTests(unittest.TestCase):
    def setUp(self):
        self.mod = _load("build_test2024_cohort", "scripts/build_test2024_cohort.py")
        self.frame = _json(FRAME)
        self.val_rows = [c for c in self.frame["cases"] if c["split"] == "validation"]

    def test_where_clause_is_the_frame_filter(self):
        where = self.mod.fpa_where(2024)
        self.assertIn("fire_year = 2024", where)
        self.assertIn("fire_size >= 5000", where)
        for state in ("CA", "OR", "WA", "ID", "NV", "AZ", "UT", "CO", "NM", "MT"):
            self.assertIn("'%s'" % state, where)
        for field in ("mtbs_id", "discovery_date", "latitude", "longitude"):
            self.assertIn("%s IS NOT NULL" % field, where)
        self.assertEqual(self.frame["candidate_frame"]["filter"]["minimum_reported_fire_size_acres"],
                         self.mod.MIN_ACRES)
        self.assertEqual(self.frame["candidate_frame"]["filter"]["western_states"], list(self.mod.STATES))

    def test_service_row_becomes_the_frozen_frame_row(self):
        row = self.mod.frame_row(PASS_ATTRS, "validation")
        ref = next(c for c in self.val_rows if c["fod_id"] == 401308187)
        self.assertEqual(row, ref)

    def test_scenario_id_rule_reproduces_every_frame_id(self):
        for case in self.frame["cases"]:
            self.assertEqual(self.mod.scenario_id(case["fod_id"], case["name"]), case["scenario_id"])

    def test_frame_comparison_tolerates_float_rounding_only(self):
        rows = copy.deepcopy(self.val_rows)
        rows[0]["latitude"] += 1e-14
        self.assertTrue(self.mod.compare_frame(rows, self.val_rows)["passes"])
        moved = copy.deepcopy(self.val_rows)
        moved[0]["latitude"] += 1e-6
        self.assertFalse(self.mod.compare_frame(moved, self.val_rows)["passes"])
        renamed = copy.deepcopy(self.val_rows)
        renamed[1]["name"] = "OTHER"
        self.assertFalse(self.mod.compare_frame(renamed, self.val_rows)["passes"])
        out = self.mod.compare_frame(self.val_rows[1:], self.val_rows)
        self.assertFalse(out["passes"])
        self.assertEqual(out["missing"], [self.val_rows[0]["fod_id"]])

    def test_screen_refuses_2024_without_the_plan_and_other_years(self):
        calls = []

        def fetch(year):
            calls.append(year)
            return []
        with self.assertRaises(ValueError):
            self.mod.screen(2024, fetch=fetch)
        for year in (2018, 2019, 2022, 2025):
            with self.assertRaises(ValueError):
                self.mod.screen(year, fetch=fetch, test_plan=TEST_CONFIG)
        self.assertEqual(calls, [])
        rows = self.mod.screen(2023, fetch=lambda year: [dict(PASS_ATTRS)])
        self.assertEqual([r["split"] for r in rows], ["validation"])
        attrs = dict(PASS_ATTRS, fire_year=2024, fod_id=1, fire_name="X")
        rows = self.mod.screen(2024, fetch=lambda year: [attrs], test_plan=TEST_CONFIG)
        self.assertEqual(rows[0]["split"], "test")
        self.assertEqual(rows[0]["year"], 2024)
        with self.assertRaises(ValueError):  # a row of another year in the answer
            self.mod.screen(2024, fetch=lambda year: [dict(PASS_ATTRS)], test_plan=TEST_CONFIG)


class SelectionTests(unittest.TestCase):
    """The committed 2023 crosswalk, run through the builder's selection, gives the 20 cases."""

    def setUp(self):
        self.mod = _load("build_test2024_cohort", "scripts/build_test2024_cohort.py")
        frame = _json(FRAME)
        self.val_rows = [c for c in frame["cases"] if c["split"] == "validation"]
        self.crosswalk = [c for c in _json(CROSSWALK)["cases"] if c["split"] == "validation"]
        self.reference = [c for c in _json(COHORT)["cases"] if c["split"] == "validation"]

    def test_selection_and_deduplication_reproduce_the_validation_cohort(self):
        kept, _excluded = self.mod.select_cohort(self.val_rows, self.crosswalk)
        self.assertEqual(len(kept), 20)
        self.assertEqual(sorted(c["scenario_id"] for c in kept),
                         sorted(c["scenario_id"] for c in self.reference))
        self.assertTrue(self.mod.compare_cohort(kept, self.reference)["passes"])

    def test_cohort_comparison_detects_a_changed_reference_or_a_missing_case(self):
        kept, _ = self.mod.select_cohort(self.val_rows, self.crosswalk)
        changed = copy.deepcopy(kept)
        changed[0]["evaluation_reference"]["initial_state_time"] = "2000-01-01T00:00:00"
        self.assertFalse(self.mod.compare_cohort(changed, self.reference)["passes"])
        out = self.mod.compare_cohort(kept[1:], self.reference)
        self.assertFalse(out["passes"])
        self.assertEqual(out["missing"], [kept[0]["scenario_id"]])

    def test_replication_report_and_its_check(self):
        rows = [dict(r) for r in self.val_rows]
        by_id = {c["scenario_id"]: c["feds"] for c in self.crosswalk}
        report = self.mod.replicate_2023(
            fetch=lambda year: [_attrs(r) for r in rows],
            crosswalk=lambda cases: [dict(by_id[c["scenario_id"]], scenario_id=c["scenario_id"])
                                     for c in cases])
        self.assertTrue(report["passes"])
        self.assertEqual(report["frame"]["service_rows"], 56)
        self.assertEqual(report["cohort"]["cases"], 20)
        self.assertFalse(report["records_2024_read"])
        self.mod.require_replication(report)
        with self.assertRaises(ValueError):
            self.mod.require_replication(dict(report, passes=False))


def _attrs(frame_row):
    """Service attributes that map back onto a frame row (inverse of frame_row)."""
    from datetime import datetime, timezone
    day = datetime.fromisoformat(frame_row["discovery_date"]).replace(tzinfo=timezone.utc)
    return {
        "fod_id": frame_row["fod_id"], "fpa_id": frame_row["fpa_unique_fire_id"],
        "fire_name": frame_row["name"], "mtbs_id": frame_row["mtbs_id_reference_only"],
        "fire_year": frame_row["year"], "discovery_date": int(day.timestamp() * 1000),
        "discovery_time": frame_row["discovery_time_hhmm"],
        "fire_size": frame_row["reported_final_area_acres_reference_only"],
        "state": frame_row["state"], "latitude": frame_row["latitude"],
        "longitude": frame_row["longitude"],
    }


class TestCohortTests(unittest.TestCase):
    def setUp(self):
        self.mod = _load("build_test2024_cohort", "scripts/build_test2024_cohort.py")
        self.passed = dict(schema_version=self.mod.REPLICATION_SCHEMA, passes=True,
                           records_2024_read=False)

    def _fixture(self):
        attrs = [dict(PASS_ATTRS, fire_year=2024, fod_id=900 + i, fire_name="F%d" % i,
                      discovery_date=1719792000000 + i * 86400000) for i in range(3)]

        def crosswalk(cases):
            out = []
            for i, case in enumerate(cases):
                start = "2024-07-%02dT00:00:00" % (1 + i)
                times = ["2024-07-%02dT%s" % (1 + i + h // 24, "00:00:00" if h % 24 == 0 else "12:00:00")
                         for h in range(0, 60, 12)]
                fire_id = "7" if i < 2 else "8"  # the first two join the same FEDS fire
                cand = dict(fire_id=fire_id, t_start="2024-07-01T00:00:00" if i < 2 else start,
                            episode_start_state=times[0], episode_48h_state_timestamps=times,
                            two_consecutive_12h_states=True, five_states_cover_48h=True,
                            minimum_start_window_distance_m=10.0)
                out.append(dict(scenario_id=case["scenario_id"], status="unique_spatiotemporal_candidate",
                                candidate_count=1, selected=cand, candidates=[cand]))
            return out
        return attrs, crosswalk

    def test_build_needs_the_plan_and_a_passed_replication(self):
        attrs, crosswalk = self._fixture()
        with self.assertRaises(ValueError):
            self.mod.build_test_cohort(None, self.passed, fetch=lambda y: attrs, crosswalk=crosswalk)
        with self.assertRaises(ValueError):
            self.mod.build_test_cohort(TEST_CONFIG, dict(self.passed, passes=False),
                                       fetch=lambda y: attrs, crosswalk=crosswalk)

    def test_build_keeps_every_fire_by_the_rules_with_no_cap(self):
        attrs, crosswalk = self._fixture()
        manifest, report = self.mod.build_test_cohort(TEST_CONFIG, self.passed,
                                                      fetch=lambda y: attrs, crosswalk=crosswalk)
        self.assertIs(manifest["test_cases_loaded"], True)
        self.assertEqual(manifest["case_counts_by_split"], {"test": 2})
        self.assertEqual({c["split"] for c in manifest["cases"]}, {"test"})
        self.assertEqual({c["event"]["year"] for c in manifest["cases"]}, {2024})
        self.assertEqual(len(manifest["deduplication"]["excluded_records"]), 1)
        self.assertEqual(manifest["deduplication"]["excluded_records"][0]["fod_id"], 901)
        self.assertEqual(report["screen_rows"], 3)
        self.assertEqual(report["selected_before_dedup"], 3)
        self.assertEqual(report["cases"], 2)
        self.assertEqual(report["status_counts"], {"unique_spatiotemporal_candidate": 3})
        self.assertEqual(report["test_plan_sha256"], _sha(TEST_CONFIG))
        self.assertIsNone(manifest["cap"])
        for case in manifest["cases"]:
            self.assertNotIn("mtbs_id_reference_only", case["event"])
            self.assertNotIn("reported_final_area_acres_reference_only", case["event"])

    def test_cases_without_five_states_are_listed_not_kept(self):
        attrs, crosswalk = self._fixture()

        def partial(cases):
            rows = crosswalk(cases)
            rows[2]["selected"]["five_states_cover_48h"] = False
            rows[1]["status"] = "ambiguous"
            rows[1]["selected"] = None
            return rows
        manifest, report = self.mod.build_test_cohort(TEST_CONFIG, self.passed,
                                                      fetch=lambda y: attrs, crosswalk=partial)
        self.assertEqual([c["event"]["fod_id"] for c in manifest["cases"]], [900])
        self.assertEqual(report["status_counts"], {"unique_spatiotemporal_candidate": 2, "ambiguous": 1})
        self.assertEqual(report["full_48h"], 1)


def _sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class FedsArchiveTests(unittest.TestCase):
    def test_test_year_needs_the_test_pins_and_a_local_file(self):
        from scripts import audit_feds_fpa_fle_crosswalk as audit
        from wildfire_rl import test_gate as tg
        pins = tg.feds_md5_pins(TEST_CONFIG)
        self.assertEqual(pins["perimeter"][2024], "d5508cd4b7c6ef7e839e62d1d1e990e6")
        self.assertEqual(pins["perimeter"][2023], audit.FEDS_FILE_MD5["perimeter"][2023])
        with self.assertRaises(ValueError):
            tg.feds_md5_pins(None)
        self.assertNotIn(2024, audit.FEDS_FILE_MD5["perimeter"])
        with patch.object(audit, "FEDS_LOCAL_CACHE", Path("/missing/feds-cache")):
            with self.assertRaises(ValueError):  # never a remote read for the test year
                audit._feds_file_path(2024, md5_pins=pins)
        with patch.object(audit, "FEDS_LOCAL_CACHE", Path("/feds-cache")), \
                patch.object(audit.Path, "is_file", return_value=True), \
                patch.object(audit, "_md5_file", return_value=pins["perimeter"][2024]):
            self.assertEqual(Path(audit._feds_file_path(2024, md5_pins=pins)),
                             Path("/feds-cache/feds_2024_lf_perimeter.fgb"))
            with self.assertRaises(ValueError):  # the default pins have no 2024
                audit._feds_file_path(2024)

    def test_fetch_allows_2024_only_with_the_plan(self):
        from scripts import fetch_feds_archive as fetch
        self.assertNotIn(2024, fetch.allowed_years(None))
        self.assertIn(2024, fetch.allowed_years(TEST_CONFIG))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                fetch.fetch_archive(2024, "perimeter", Path(tmp))
            self.assertEqual(fetch.main(["--year", "2024", "--out-dir", tmp]), 1)


class LandfireTests(unittest.TestCase):
    def setUp(self):
        self.mod = _load("build_feds_simfire_inputs", "scripts/build_feds_simfire_inputs.py")

    def test_fuel_release_per_split(self):
        self.assertEqual(self.mod.fuel_release_for(2018, "train"), "LF2016")
        self.assertEqual(self.mod.fuel_release_for(2019, "train"), "LF2016")
        self.assertEqual(self.mod.fuel_release_for(2023, "validation"), "LF2022")
        self.assertEqual(self.mod.fuel_release_for(2024, "test"), "LF2023")
        for year, split in ((2024, "train"), (2024, "validation"), (2023, "test"), (2025, "test")):
            with self.assertRaises(ValueError):
                self.mod.fuel_release_for(year, split)
        cfg = _json(TEST_CONFIG)
        self.assertEqual(self.mod.FUEL_SERVICES["LF2023"], cfg["data"]["fuel_service"])
        self.assertNotIn("LF2024", self.mod.FUEL_SERVICES)

    def _item(self, sid, fits=True):
        return {"case": {"scenario_id": sid, "split": "test"}, "fits_grid": fits}

    def _receipt(self, item, _root):
        return {"fuel": {"sha256": "f"}, "terrain": {"sha256": "t"},
                "initial_feds_state": {"mask_sha256": "m"}}

    def test_test_fetch_needs_the_plan_and_lists_cases_that_do_not_fit(self):
        geometries = {"a": self._item("a"), "b": self._item("b", fits=False)}
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                self.mod.fetch_split_cases(geometries, "test", Path(tmp), fetcher=self._receipt)
            report = self.mod.fetch_split_cases(geometries, "test", Path(tmp), fetcher=self._receipt,
                                                test_plan=TEST_CONFIG)
        self.assertIs(report["test_cases_loaded"], True)
        self.assertEqual(report["split"], "test")
        self.assertEqual(report["fuel_release"], "LF2023")
        self.assertEqual({r["scenario_id"]: r["status"] for r in report["cases"]},
                         {"a": "verified", "b": "does_not_fit_map"})
        self.assertEqual(report["verified_case_count"], 1)
        self.assertEqual(report["not_fitting_case_count"], 1)
        self.assertTrue(report["all_cases_verified"])

    def test_geometry_reader_refuses_test_without_the_plan(self):
        manifest = {"test_cases_loaded": True, "cases": [
            {"scenario_id": "x", "split": "test", "event": {"year": 2024}}]}
        with self.assertRaises(ValueError):
            self.mod._read_exact_geometries(manifest, None)


class GridmetTests(unittest.TestCase):
    def test_gridmet_years(self):
        from scripts import fetch_gridmet_archives as fg
        self.assertEqual(fg.allowed_years(None), (2018, 2019, 2023))
        self.assertEqual(fg.allowed_years(TEST_CONFIG), (2018, 2019, 2023, 2024, 2025))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                fg.fetch_archive(2024, "vs", Path(tmp))

    def test_sampler_refuses_test_without_the_plan(self):
        mod = _load("sample_gridmet_episode_weather", "scripts/sample_gridmet_episode_weather.py")
        manifest = {"test_cases_loaded": True, "cases": []}
        preflight = {"test_cases_loaded": True, "cases": []}
        with self.assertRaises(ValueError):
            mod._read_weather(manifest, preflight, Path("."), split="test")
        with self.assertRaises(ValueError):  # a test manifest is never read as train/validation
            mod._read_weather(manifest, preflight, Path("."), split="validation", test_plan=TEST_CONFIG)
        self.assertEqual(mod.allowed_gridmet_years("validation"), (2018, 2019, 2023))
        self.assertEqual(mod.allowed_gridmet_years("test"), (2023, 2024, 2025))

    def test_sampler_lists_test_cases_that_do_not_fit_the_map(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("NumPy needed for sampling")
        mod = _load("sample_gridmet_episode_weather", "scripts/sample_gridmet_episode_weather.py")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.json"
            manifest = {"test_cases_loaded": True, "cases": [
                {"scenario_id": "big", "split": "test", "event": {"year": 2024},
                 "evaluation_reference": {"initial_state_time": "2024-07-01T00:00:00",
                                          "source_fire_id": "1"}}]}
            path.write_text(json.dumps(manifest), encoding="utf-8")
            preflight = {"test_cases_loaded": True, "cases": [{"scenario_id": "big", "fits_grid": False}]}
            out = mod._read_weather(manifest, preflight, Path(tmp), split="test",
                                    test_plan=TEST_CONFIG, manifest_path=path)
            self.assertEqual(out["cases"], [])
            self.assertEqual(out["cases_not_fitting_map"], ["big"])
            self.assertIs(out["test_cases_loaded"], True)
            with self.assertRaises(ValueError):  # outside TEST a non-fitting case still stops
                mod._read_weather({"test_cases_loaded": False, "cases": [dict(manifest["cases"][0], split="train")]},
                                  dict(preflight, test_cases_loaded=False), Path(tmp), split="train")


class SetupTests(unittest.TestCase):
    def setUp(self):
        from wildfire_rl import feds_simfire_setup as fs
        self.fs = fs
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def _manifest(self, loaded=True, splits=("test",)):
        path = self.tmp / "m.json"
        cases = [{"scenario_id": "case-%d" % i, "split": s} for i, s in enumerate(splits)]
        path.write_text(json.dumps({"test_cases_loaded": loaded, "cases": cases}), encoding="utf-8")
        return path

    def test_test_cases_load_only_with_the_plan(self):
        path = self._manifest()
        with self.assertRaises(ValueError):
            self.fs.load_split_cases("test", path)
        self.assertEqual(list(self.fs.load_split_cases("test", path, test_plan=TEST_CONFIG)), ["case-0"])

    def test_test_manifest_must_be_test_only(self):
        with self.assertRaises(ValueError):
            self.fs.load_split_cases("test", self._manifest(loaded=False), test_plan=TEST_CONFIG)
        with self.assertRaises(ValueError):
            self.fs.load_split_cases("test", self._manifest(splits=("test", "train")),
                                     test_plan=TEST_CONFIG)
        with self.assertRaises(ValueError):  # train/validation never from a test manifest
            self.fs.load_split_cases("train", self._manifest(splits=("train",)))

    def test_weather_for_test_only_with_the_plan(self):
        with self.assertRaises(ValueError):
            self.fs.load_weather_records("test", manifest_path=self._manifest(),
                                         weather_path=self.tmp / "missing.json")


if __name__ == "__main__":
    unittest.main()
