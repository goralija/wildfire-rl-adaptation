#!/usr/bin/env python3
"""Sample checksum-verified daily gridMET records at FEDS start centroids.

This creates four 12-hour environment-forcing records per episode plus one
observation-only ``pre_start`` record (the gridMET day before segment 0, ADR-030). It
retains raw gridMET values and does not choose a wind-adjustment factor or expose
future daily weather as a policy observation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/manifests/feds-episode-cohort-v1.json"
PREFLIGHT = ROOT / "reports/real-fire-data/feds-simfire-grid-preflight-v1.json"
DEFAULT_OUTPUT = ROOT / ".local/gridmet/feds-episode-weather-v1.json"
DEFAULT_COVERAGE_REPORT = ROOT / "reports/real-fire-data/feds-gridmet-weather-coverage-v1.json"
GRIDMET_DIR = ROOT / ".local/gridmet"

try:
    from scripts.fetch_gridmet_archives import find_gridmet_variable, validate_gridmet_archive
    from wildfire_rl.gridmet_weather import (
        FEDS_TIME_REFERENCE, episode_weather_midpoints, pre_start_weather_day,
        select_case_gridmet_cell,
    )
except ModuleNotFoundError:
    sys.path.insert(0, str(ROOT / "scripts"))
    from fetch_gridmet_archives import find_gridmet_variable, validate_gridmet_archive
    from wildfire_rl.gridmet_weather import (
        FEDS_TIME_REFERENCE, episode_weather_midpoints, pre_start_weather_day,
        select_case_gridmet_cell,
    )
from wildfire_rl import test_gate as tg  # noqa: E402

OPEN_GRIDMET_YEARS = (2018, 2019, 2023)


def allowed_gridmet_years(split) -> tuple:
    """gridMET years an episode may read: the train/validation set, or the TEST 2024 years."""
    return tuple(tg.TEST_GRIDMET_YEARS) if split == tg.TEST_SPLIT else OPEN_GRIDMET_YEARS


def _relative(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verified_hash(path: Path) -> str:
    sidecar = path.with_suffix(path.suffix + ".sha256")
    if not path.is_file() or not sidecar.is_file():
        raise FileNotFoundError(f"Missing gridMET archive or SHA-256 sidecar: {path}")
    expected = sidecar.read_text(encoding="ascii").strip()
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"gridMET SHA-256 mismatch for {path.name}.")
    return actual


def _open_archive(gridmet_dir: Path, date_year: int, abbreviation: str) -> dict:
    import numpy as np
    from netCDF4 import Dataset, num2date

    path = gridmet_dir / f"{abbreviation}_{date_year}.nc"
    checksum = verified_hash(path)
    validate_gridmet_archive(path, date_year, abbreviation)
    dataset = Dataset(path)
    native_name, variable = find_gridmet_variable(dataset, abbreviation)
    day_values = num2date(
        dataset.variables["day"][:],
        units=dataset.variables["day"].units,
        calendar=getattr(dataset.variables["day"], "calendar", "gregorian"),
        only_use_cftime_datetimes=False,
    )
    day_index = {
        value.strftime("%Y-%m-%d"): index
        for index, value in enumerate(day_values)
    }
    units = str(getattr(variable, "units", "unknown"))
    expected_units = {
        "th": {"degrees clockwise from north"},
        "vs": {"m/s"},
        "fm100": {"%", "percent"},
    }[abbreviation]
    if units.lower() not in expected_units:
        dataset.close()
        raise ValueError(f"Unexpected gridMET units for {abbreviation}: {units!r}.")
    return {
        "dataset": dataset,
        "variable": variable,
        "native_name": native_name,
        "day_index": day_index,
        "longitudes": np.asarray(dataset.variables["lon"][:], dtype=float),
        "latitudes": np.asarray(dataset.variables["lat"][:], dtype=float),
        "units": units,
        "sha256": checksum,
        "path": path.name,
        "size_bytes": path.stat().st_size,
    }


def _read_weather(manifest: dict, preflight: dict, gridmet_dir: Path, *, split=None,
                  test_plan=None, manifest_path: Path = MANIFEST) -> dict:
    test = split == tg.TEST_SPLIT
    if test:
        tg.require_test_plan(test_plan)  # ADR-085: TEST only under the frozen plan
        if manifest.get("test_cases_loaded") is not True or preflight.get("test_cases_loaded") is not True:
            raise ValueError("TEST weather is sampled only from the TEST manifest and its preflight.")
        if any(case.get("split") != tg.TEST_SPLIT for case in manifest["cases"]):
            raise ValueError("The TEST manifest contains a non-TEST case.")
    else:
        if manifest.get("test_cases_loaded") is not False or preflight.get("test_cases_loaded") is not False:
            raise ValueError("Refusing to open weather for a manifest/preflight that includes test cases.")
        if split not in (None, "train", "validation"):
            raise ValueError("Only train or validation weather can be sampled")
    years_allowed = allowed_gridmet_years(split)
    import numpy as np  # after the split checks, so the lock works without NumPy
    preflight_cases = {case["scenario_id"]: case for case in preflight["cases"]}
    open_files = {}
    records = []
    not_fitting = []
    try:
        for case in manifest["cases"]:
            if split is not None and case["split"] != split:
                continue
            year = int(case["event"]["year"])
            preflight_case = preflight_cases.get(case["scenario_id"])
            if test and preflight_case is not None and preflight_case["fits_grid"] is False:
                # ADR-085 item 3: listed with the reason, not evaluated, so no weather
                not_fitting.append(case["scenario_id"])
                continue
            if preflight_case is None or not preflight_case["fits_grid"]:
                raise ValueError(f"Missing or failed geometry preflight for {case['scenario_id']}.")
            centroid = preflight_case["initial_perimeter_centroid_wgs84"]
            initial_time = case["evaluation_reference"]["initial_state_time"]
            # FEDS `t` names an overpass in local solar time; convert at the same point
            # that selects the gridMET cell (TASK-027).
            weather_segments = episode_weather_midpoints(
                initial_time, longitude=centroid["longitude"]
            )

            def sample_day(segment: dict) -> dict:
                date_label = segment["gridmet_daily_label_mst"]
                date_year = int(date_label[:4])
                if date_year not in years_allowed:
                    raise ValueError(
                        f"Episode {case['scenario_id']} needs gridMET year {date_year}, "
                        f"which is outside the approved archive set {years_allowed}."
                    )
                data = {}
                cells = {}
                for abbreviation in ("th", "vs", "fm100"):
                    # Archives are cached per year/variable; the cell is chosen per case.
                    cache_key = (date_year, abbreviation)
                    if cache_key not in open_files:
                        open_files[cache_key] = _open_archive(gridmet_dir, date_year, abbreviation)
                    sample = open_files[cache_key]
                    cell = select_case_gridmet_cell(
                        sample["longitudes"], sample["latitudes"],
                        centroid["longitude"], centroid["latitude"],
                    )
                    cells[abbreviation] = cell
                    index = sample["day_index"].get(date_label)
                    if index is None:
                        raise ValueError(f"gridMET daily record {date_label} is absent from {sample['path']}.")
                    value = sample["variable"][index, cell["row"], cell["column"]]
                    if np.ma.is_masked(value) or not np.isfinite(float(value)):
                        raise ValueError(f"Missing/non-finite {abbreviation} at {date_label} for {case['scenario_id']}.")
                    data[abbreviation] = {
                        "value": float(value),
                        "units": sample["units"],
                        "native_netcdf_variable": sample["native_name"],
                        "archive": sample["path"],
                        "archive_sha256": sample["sha256"],
                    }
                return {
                    **segment,
                    "gridmet_values": data,
                    "nearest_gridmet_cell": cells["vs"],
                }

            segment_records = [sample_day(segment) for segment in weather_segments]
            # ADR-030: observation-only initial condition, the gridMET day before segment 0.
            pre_start = sample_day(
                pre_start_weather_day(initial_time, longitude=centroid["longitude"])
            )
            records.append({
                "scenario_id": case["scenario_id"],
                "split": case["split"],
                "event_year": year,
                "source_fire_id": case["evaluation_reference"]["source_fire_id"],
                "initial_state_time": initial_time,
                "weather_sample_location": {
                    "source": "centroid of exact-time initial FEDS perimeter",
                    "longitude": centroid["longitude"],
                    "latitude": centroid["latitude"],
                },
                "segments": segment_records,
                "pre_start": pre_start,
            })
    finally:
        for item in open_files.values():
            item["dataset"].close()

    archive_manifest = []
    for year in sorted({key[0] for key in open_files}):
        for abbreviation in ("th", "vs", "fm100"):
            sample = open_files[(year, abbreviation)]
            archive_manifest.append({
                "file": f"{abbreviation}_{year}.nc",
                "size_bytes": sample["size_bytes"],
                "sha256": sample["sha256"],
                "source_url": f"https://www.northwestknowledge.net/metdata/data/{abbreviation}_{year}.nc",
            })
    return {
        "schema_version": "feds-gridmet-episode-weather/1.2",
        "kind": "retrospective_daily_environment_forcing_not_weather_forecast",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "test_cases_loaded": test,
        "episode_manifest": _relative(manifest_path),
        "episode_manifest_sha256": sha256_file(manifest_path),
        "source": {
            "dataset": "gridMET daily surface meteorology",
            "access": "official annual NetCDF archives",
            "archives": archive_manifest,
            "variables": {
                "th": "wind-from direction, degrees clockwise from north",
                "vs": "10 m wind speed, m/s",
                "fm100": "100-hour dead fuel moisture, percent",
            },
            "source_note": "gridMET daily labels correspond approximately to MST day boundaries; FEDS naive `t` (00:00/12:00) is the AM/PM VIIRS overpass label in local solar time (fireatlas v1.4.1), converted to UTC as 01:30/13:30 local solar time minus longitude / 15 h.",
        },
        "temporal_mapping": {
            "feds_time_reference": FEDS_TIME_REFERENCE,
            "segment_start": "UTC instant of the start-state VIIRS overpass (01:30 AM / 13:30 PM local solar time at the weather sample longitude), then 12-hour steps",
            "decision_step_hours": 12,
            "horizon_hours": 48,
            "segment_weather_sample": "six-hour midpoint of each 12-hour interval mapped to the fixed MST daily label",
            "pre_start_record": "the gridMET day before segment 0's daily label, same per-case cell; observation only, never simulator forcing",
            "agent_visibility": "ADR-030: at decision k a policy observes the latest daily record (pre_start or an earlier segment) whose label is strictly earlier than segment k's label; the upcoming segment's record is simulator forcing only",
            "interpretation": "ex-post historical forcing, not a forecast available to crews at decision time",
        },
        "mapping_status": "raw_values_only_no_wind_adjustment_factor_selected",
        "cases": records,
        **({"cases_not_fitting_map": not_fitting} if test else {}),
        "limitations": [
            "gridMET is daily and approximately 4 km; each 12-hour interval uses one sampled daily cell.",
            "10 m wind and NFDRS 100-hour fuel moisture are proxies, not measured SimFire midflame wind or FBFM13 fine-fuel moisture.",
            "FEDS `t` has no timezone; it is read as the nominal 01:30/13:30 local solar overpass (TASK-027). Lon/15 ignores the equation of time and swath-edge time spread; segment midpoints stay at least 3.2 h from the MST day boundary over the cohort, so daily labels do not depend on it.",
            "Raw weather presence does not validate SimFire spread or any suppression counterfactual.",
        ],
    }


def cell_key(record: dict) -> tuple[int, int]:
    cell = record["nearest_gridmet_cell"]
    return int(cell["row"]), int(cell["column"])


def compare_with_previous(result: dict, previous: dict, previous_sha256: str) -> dict:
    """Summarize how a regenerated file differs from an earlier one (TASK-027 receipt)."""
    earlier = {case["scenario_id"]: case for case in previous["cases"]}
    shared = [case for case in result["cases"] if case["scenario_id"] in earlier]
    return {
        "previous_sha256": previous_sha256,
        "previous_schema_version": previous.get("schema_version"),
        "previous_episode_manifest_sha256": previous.get("episode_manifest_sha256"),
        "previous_case_count": len(previous["cases"]),
        "previous_distinct_cells": len({cell_key(case["segments"][0]) for case in previous["cases"]}),
        "previous_cases_with_pre_start": sum("pre_start" in case for case in previous["cases"]),
        "cases_only_in_previous": sorted(set(earlier) - {case["scenario_id"] for case in result["cases"]}),
        "cases_compared": len(shared),
        "cases_with_changed_cell": sum(
            cell_key(case["segments"][0]) != cell_key(earlier[case["scenario_id"]]["segments"][0])
            for case in shared
        ),
        "segments_with_changed_daily_label": sum(
            new["gridmet_daily_label_mst"] != old["gridmet_daily_label_mst"]
            for case in shared
            for new, old in zip(case["segments"], earlier[case["scenario_id"]]["segments"])
        ),
        "segments_compared": sum(len(case["segments"]) for case in shared),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--preflight", type=Path, default=PREFLIGHT)
    parser.add_argument("--gridmet-dir", type=Path, default=GRIDMET_DIR)
    parser.add_argument("--split", choices=("train", "validation", "test"), default=None,
                        help="sample only this split; other raw weather archives are never opened")
    parser.add_argument("--test-plan", type=Path, default=None,
                        help="the frozen ADR-085 plan; needed only for --split test")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--coverage-report", type=Path, default=DEFAULT_COVERAGE_REPORT)
    parser.add_argument("--previous-weather", type=Path, default=None,
                        help="earlier weather file to compare with; it is only read")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        preflight = json.loads(args.preflight.read_text(encoding="utf-8"))
        result = _read_weather(manifest, preflight, args.gridmet_dir, split=args.split,
                               test_plan=args.test_plan, manifest_path=args.manifest)
        split_names = ("test",) if args.split == "test" else ("train", "validation")
        previous = None
        if args.previous_weather is not None:
            if args.previous_weather.resolve() == args.out.resolve():
                raise ValueError("--previous-weather must not be the output file.")
            previous = compare_with_previous(
                result,
                json.loads(args.previous_weather.read_text(encoding="utf-8")),
                sha256_file(args.previous_weather),
            )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        value_ranges = {}
        for abbreviation in ("th", "vs", "fm100"):
            samples = [
                segment["gridmet_values"][abbreviation]["value"]
                for case in result["cases"]
                for segment in [case["pre_start"], *case["segments"]]
            ]
            value_ranges[abbreviation] = {"minimum": min(samples), "maximum": max(samples)}
        by_split = {
            split: {
                "episode_count": sum(case["split"] == split for case in result["cases"]),
                "sampled_12h_segment_count": sum(
                    len(case["segments"]) for case in result["cases"] if case["split"] == split
                ),
            }
            for split in split_names
        }
        cell_selection = {
            split: {
                "distinct_cells": len({
                    (segment["nearest_gridmet_cell"]["row"], segment["nearest_gridmet_cell"]["column"])
                    for case in result["cases"] if case["split"] == split
                    for segment in [case["pre_start"], *case["segments"]]
                }),
                "maximum_distance_km": max(
                    (segment["nearest_gridmet_cell"]["distance_km"]
                     for case in result["cases"] if case["split"] == split
                     for segment in [case["pre_start"], *case["segments"]]),
                    default=None,
                ),
            }
            for split in split_names
        }
        coverage = {
            "schema_version": "feds-gridmet-weather-coverage/1.0",
            "kind": "weather_input_coverage_and_provenance_not_simulation_or_physical_validation",
            "created_utc": result["created_utc"],
            "episode_manifest": result["episode_manifest"],
            "episode_manifest_sha256": result["episode_manifest_sha256"],
            "test_cases_loaded": result["test_cases_loaded"],
            "source": result["source"],
            "temporal_mapping": result["temporal_mapping"],
            "mapping_status": result["mapping_status"],
            "by_split": by_split,
            "cell_selection": cell_selection,
            "sampled_value_ranges": value_ranges,
            "limitations": result["limitations"],
            "case_level_values": "ignored local cache: " + Path(args.out).name,
            "weather_file_sha256": sha256_file(args.out),
            "pre_start_records": sum(bool(case.get("pre_start")) for case in result["cases"]),
            "cell_distance_km_by_case": {
                case["scenario_id"]: round(case["segments"][0]["nearest_gridmet_cell"]["distance_km"], 3)
                for case in result["cases"]
            },
            "distinct_cells_all_splits": len({cell_key(case["segments"][0]) for case in result["cases"]}),
        }
        if "cases_not_fitting_map" in result:
            coverage["cases_not_fitting_map"] = result["cases_not_fitting_map"]
        if previous is not None:
            coverage["comparison_with_previous_file"] = previous
        args.coverage_report.parent.mkdir(parents=True, exist_ok=True)
        args.coverage_report.write_text(json.dumps(coverage, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({
            "output": str(args.out),
            "coverage_report": str(args.coverage_report),
            "cases": len(result["cases"]),
            "by_split": by_split,
            "segments_per_case": 4,
            "pre_start_records_per_case": 1,
            "mapping_status": result["mapping_status"],
            "test_cases_loaded": result["test_cases_loaded"],
        }, indent=2))
        return 0
    except Exception as exc:
        print(f"gridMET episode sampling failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
