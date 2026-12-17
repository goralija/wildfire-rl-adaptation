#!/usr/bin/env python3
"""ADR-085: the 2023 replication gate and the TEST 2024 cohort, by the unchanged rules.

  # 1) replication gate: the same code on 2023 must give the 56 frame rows and the 20
  #    VALIDATION episodes exactly; no 2024 record is read
  .venv/Scripts/python.exe scripts/build_test2024_cohort.py replicate
  # 2) only if 1) passed and the FEDS 2024 layers are fetched (MD5-pinned):
  .venv/Scripts/python.exe scripts/build_test2024_cohort.py build \
      --test-plan configs/frozen/task-052-real-test-v1.json

Rules (fpa-feds-candidate-frame-v1 and feds-episode-cohort-v1): FPA-FOD >= 5,000 acres in ten
western states with an MTBS ID, a discovery date and a location -> one unique FEDS fire
(t_st -1/+2 days of discovery, perimeter within 3 km in the first 24 h after t_st) -> five
12-hour states to +48 h -> one record per FEDS fire (lowest fod_id). No cap.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT / "scripts", ROOT / "src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from audit_feds_fpa_fle_crosswalk import _feds_crosswalk, _fetch_json  # noqa: E402
from build_feds_episode_manifest import (  # noqa: E402
    _one_record_per_feds_fire, select_full_48h_cases,
)
from wildfire_rl import test_gate as tg  # noqa: E402

FPA_SERVICE = ("https://apps.fs.usda.gov/arcx/rest/services/EDW/"
               "EDW_FireOccurrenceCurrentEdition_01/MapServer/0")
FPA_RELEASE = "FPA_FOD_20260615 (7th edition, 6th update)"
STATES = ("CA", "OR", "WA", "ID", "NV", "AZ", "UT", "CO", "NM", "MT")
MIN_ACRES = 5000
RADIUS_M = 3000.0
OUT_FIELDS = ("fod_id,fpa_id,fire_name,mtbs_id,fire_year,discovery_date,discovery_time,"
              "fire_size,state,latitude,longitude")
REPLICATION_YEAR = 2023
COORDINATE_TOLERANCE_DEG = 1e-9
DISTANCE_TOLERANCE_M = 0.1
FRAME = ROOT / "data" / "manifests" / "fpa-feds-candidate-frame-v1.json"
COHORT = ROOT / "data" / "manifests" / "feds-episode-cohort-v1.json"
REPLICATION_SCHEMA = "test2024-replication-2023/1.0"
BUILD_SCHEMA = "test2024-cohort-build/1.0"
FRAME_FIELDS = ("fod_id", "fpa_unique_fire_id", "name", "state", "year", "discovery_date",
                "discovery_time_hhmm", "mtbs_id_reference_only",
                "reported_final_area_acres_reference_only", "scenario_id", "split")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fpa_where(year: int) -> str:
    states = ",".join("'%s'" % state for state in STATES)
    return (f"fire_year = {int(year)} AND fire_size >= {MIN_ACRES} AND state IN ({states}) "
            "AND mtbs_id IS NOT NULL AND discovery_date IS NOT NULL "
            "AND latitude IS NOT NULL AND longitude IS NOT NULL")


def scenario_id(fod_id: int, name: str) -> str:
    return "fpa-fod-%d-%s" % (int(fod_id), re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-"))


def frame_row(attrs: dict, split: str) -> dict:
    """One FPA-FOD service record as a candidate-frame row (frame v1 field names)."""
    day = datetime.fromtimestamp(attrs["discovery_date"] / 1000, timezone.utc).date()
    return {
        "discovery_date": day.isoformat(),
        "discovery_time_hhmm": attrs.get("discovery_time"),
        "fod_id": int(attrs["fod_id"]),
        "fpa_unique_fire_id": attrs["fpa_id"],
        "latitude": attrs["latitude"],
        "longitude": attrs["longitude"],
        "mtbs_id_reference_only": attrs["mtbs_id"],
        "name": attrs["fire_name"],
        "reported_final_area_acres_reference_only": attrs["fire_size"],
        "scenario_id": scenario_id(attrs["fod_id"], attrs["fire_name"]),
        "split": split,
        "state": attrs["state"],
        "year": int(attrs["fire_year"]),
    }


def _fetch_retry(url: str, params: dict, attempts: int = 6) -> dict:
    """The FPA-FOD service answers HTTP 500 intermittently (seen 2026-12-17); retry the same query."""
    import time
    from urllib.error import HTTPError, URLError
    for attempt in range(attempts):
        try:
            return _fetch_json(url, params)
        except (HTTPError, URLError, TimeoutError) as exc:
            if attempt == attempts - 1:
                raise
            print("FPA-FOD request failed (%s); retry %d/%d" % (exc, attempt + 1, attempts - 1),
                  file=sys.stderr, flush=True)
            time.sleep(3 * (attempt + 1))
    raise AssertionError("unreachable")


def _fetch_service(year: int) -> list[dict]:
    """One FPA-FOD query, checked against the service's own count.

    The service answers HTTP 500 when resultOffset is combined with orderByFields
    (seen 2026-12-17), and intermittently otherwise, so the screen (well under the 2,000-record page) is read in one
    page and refused if the service reports a truncated answer.
    """
    url = FPA_SERVICE + "/query"
    count = _fetch_retry(url, {"f": "json", "where": fpa_where(year), "returnCountOnly": "true",
                              "returnGeometry": "false"})  # without it the service answers 500
    if count.get("error"):
        raise RuntimeError("FPA-FOD count failed: %s" % count["error"])
    payload = _fetch_retry(url, {"f": "json", "where": fpa_where(year), "outFields": OUT_FIELDS,
                                "returnGeometry": "false", "orderByFields": "fod_id",
                                "resultRecordCount": 2000})
    if payload.get("error"):
        raise RuntimeError("FPA-FOD query failed: %s" % payload["error"])
    rows = [feature["attributes"] for feature in payload.get("features", [])]
    if payload.get("exceededTransferLimit") or len(rows) != int(count["count"]):
        raise RuntimeError("FPA-FOD answer is incomplete: %d rows, service count %s"
                           % (len(rows), count.get("count")))
    return rows


def screen(year: int, *, fetch: Optional[Callable[[int], list]] = None,
           test_plan: Optional[Path] = None) -> list[dict]:
    """The FPA-FOD screen of one year: 2023 (replication) or 2024 (TEST, plan required)."""
    if year == tg.TEST_YEAR:
        tg.require_test_plan(test_plan)
        split = tg.TEST_SPLIT
    elif year == REPLICATION_YEAR:
        split = "validation"
    else:
        raise ValueError("Only the 2023 replication or the 2024 TEST screen is built here.")
    fetch = _fetch_service if fetch is None else fetch
    rows = [frame_row(attrs, split) for attrs in fetch(year)]
    if any(row["year"] != year for row in rows):
        raise ValueError("The FPA-FOD answer contains a record of another year.")
    if len({row["fod_id"] for row in rows}) != len(rows):
        raise ValueError("The FPA-FOD answer has duplicate fod_id values.")
    return sorted(rows, key=lambda row: row["fod_id"])


def _close(a, b, tol) -> bool:
    return (a is None and b is None) or (
        a is not None and b is not None and math.isclose(float(a), float(b), rel_tol=0.0, abs_tol=tol))


def compare_frame(rows: list[dict], reference: list[dict]) -> dict:
    """Rows equal field by field; coordinates within 1e-9 degrees (service float rounding)."""
    mine = {row["fod_id"]: row for row in rows}
    ref = {row["fod_id"]: row for row in reference}
    missing = sorted(set(ref) - set(mine))
    extra = sorted(set(mine) - set(ref))
    mismatches = []
    max_coordinate_diff = 0.0
    for fod_id in sorted(set(mine) & set(ref)):
        a, b = mine[fod_id], ref[fod_id]
        fields = [f for f in FRAME_FIELDS if a.get(f) != b.get(f)]
        for f in ("latitude", "longitude"):
            if not _close(a.get(f), b.get(f), COORDINATE_TOLERANCE_DEG):
                fields.append(f)
            else:
                max_coordinate_diff = max(max_coordinate_diff, abs(float(a[f]) - float(b[f])))
        if fields:
            mismatches.append(dict(fod_id=fod_id, fields=fields))
    return dict(passes=not (missing or extra or mismatches), rows=len(rows),
                reference_rows=len(reference), missing=missing, extra=extra,
                mismatches=mismatches, max_coordinate_difference_deg=max_coordinate_diff)


def select_cohort(frame_cases: list[dict], crosswalk_cases: list[dict]):
    """Same selection and deduplication as feds-episode-cohort-v1; returns (kept, excluded)."""
    return _one_record_per_feds_fire(select_full_48h_cases(frame_cases, crosswalk_cases))


def compare_cohort(kept: list[dict], reference: list[dict]) -> dict:
    """Same scenario_id set, identical evaluation references, events within float rounding."""
    mine = {case["scenario_id"]: case for case in kept}
    ref = {case["scenario_id"]: case for case in reference}
    missing = sorted(set(ref) - set(mine))
    extra = sorted(set(mine) - set(ref))
    mismatches = []
    for sid in sorted(set(mine) & set(ref)):
        a, b = mine[sid], ref[sid]
        fields = []
        ea, eb = a["evaluation_reference"], b["evaluation_reference"]
        for key in set(ea) | set(eb):
            if key == "start_point_distance_m":
                if not _close(ea.get(key), eb.get(key), DISTANCE_TOLERANCE_M):
                    fields.append("evaluation_reference." + key)
            elif ea.get(key) != eb.get(key):
                fields.append("evaluation_reference." + key)
        va, vb = a["event"], b["event"]
        for key in set(va) | set(vb):
            if key in ("latitude", "longitude"):
                if not _close(va.get(key), vb.get(key), COORDINATE_TOLERANCE_DEG):
                    fields.append("event." + key)
            elif va.get(key) != vb.get(key):
                fields.append("event." + key)
        if a["split"] != b["split"]:
            fields.append("split")
        if fields:
            mismatches.append(dict(scenario_id=sid, fields=sorted(fields)))
    return dict(passes=not (missing or extra or mismatches), cases=len(kept),
                reference_cases=len(reference), missing=missing, extra=extra,
                mismatches=mismatches)


def crosswalk_rows(frame_cases: list[dict], crosswalk: Callable[[list], list]) -> list[dict]:
    """``_feds_crosswalk`` rows in the report shape {scenario_id, split, feds}."""
    by_id = {case["scenario_id"]: case for case in frame_cases}
    rows = crosswalk(frame_cases)
    if sorted(row["scenario_id"] for row in rows) != sorted(by_id):
        raise ValueError("The FEDS crosswalk does not cover every screened record.")
    out = []
    for row in rows:
        feds = {k: v for k, v in row.items() if k != "scenario_id"}
        out.append(dict(scenario_id=row["scenario_id"], split=by_id[row["scenario_id"]]["split"],
                        feds=feds))
    return out


def _status_counts(rows: list[dict]) -> dict:
    return dict(Counter(row["feds"]["status"] for row in rows))


def replicate_2023(*, fetch=None, crosswalk=None) -> dict:
    """The gate: the builder on 2023 must reproduce the frozen frame and the 20 VALIDATION cases."""
    frame = json.loads(FRAME.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    ref_rows = [c for c in frame["cases"] if c["split"] == "validation"]
    ref_cases = [c for c in cohort["cases"] if c["split"] == "validation"]
    rows = screen(REPLICATION_YEAR, fetch=fetch)
    frame_check = compare_frame(rows, ref_rows)
    crosswalk = crosswalk or (lambda cases: _feds_crosswalk(cases, RADIUS_M))
    xrows = crosswalk_rows(rows, crosswalk)
    kept, excluded = select_cohort(rows, xrows)
    cohort_check = compare_cohort(kept, ref_cases)
    return {
        "schema_version": REPLICATION_SCHEMA,
        "adr": "ADR-085",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "year": REPLICATION_YEAR,
        "records_2024_read": False,
        "fpa_fod": dict(service=FPA_SERVICE, release=FPA_RELEASE, where=fpa_where(REPLICATION_YEAR)),
        "reference_frame": dict(path="data/manifests/fpa-feds-candidate-frame-v1.json",
                                sha256=sha256_file(FRAME)),
        "reference_cohort": dict(path="data/manifests/feds-episode-cohort-v1.json",
                                 sha256=sha256_file(COHORT)),
        "frame": dict(frame_check, service_rows=len(rows)),
        "feds_status_counts": _status_counts(xrows),
        "cohort": dict(cohort_check, excluded_duplicates=excluded),
        "passes": bool(frame_check["passes"] and cohort_check["passes"]),
        "rule": "ADR-085 item 4: the same code on 2023 must give the 56 VALIDATION frame rows and the "
                "20 VALIDATION episodes exactly (coordinates within 1e-9 degrees); otherwise stop",
    }


def require_replication(report: dict) -> None:
    if (report.get("schema_version") != REPLICATION_SCHEMA or report.get("passes") is not True
            or report.get("records_2024_read") is not False):
        raise ValueError("The 2023 replication gate has not passed; TEST 2024 is not built.")


def build_test_cohort(test_plan, replication: dict, *, fetch=None, crosswalk=None):
    """The TEST 2024 cohort manifest and its build report (plan and passed gate required)."""
    plan_sha = tg.require_test_plan(test_plan)
    require_replication(replication)
    rows = screen(tg.TEST_YEAR, fetch=fetch, test_plan=test_plan)
    if crosswalk is None:
        pins = tg.feds_md5_pins(test_plan)
        crosswalk = lambda cases: _feds_crosswalk(cases, RADIUS_M, md5_pins=pins)  # noqa: E731
    xrows = crosswalk_rows(rows, crosswalk) if rows else []
    selected = select_full_48h_cases(rows, xrows) if rows else []
    kept, excluded = _one_record_per_feds_fire(selected)
    manifest = {
        "schema_version": "fpa-feds-episode-manifest/1.0",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "cohort_id": "fpa-fod-western-us-feds-test-2024-v1",
        "adr": "ADR-085",
        "test_plan_sha256": plan_sha,
        "case_count": len(kept),
        "case_counts_by_split": {tg.TEST_SPLIT: len(kept)},
        "test_cases_loaded": True,
        "cap": None,
        "candidate_frame": {
            "source": FPA_SERVICE, "release": FPA_RELEASE, "where": fpa_where(tg.TEST_YEAR),
            "screened_candidate_count": len(rows),
            "selection_filter": {"minimum_reported_fire_size_acres": MIN_ACRES,
                                 "western_states": list(STATES),
                                 "requires": "known discovery date, latitude/longitude, MTBS ID"},
        },
        "crosswalk": {
            "spatial_search_radius_m": RADIUS_M,
            "feds_start_date_window_days": {"before": 1, "after": 2},
            "feds_layers_md5": {layer: pins[tg.TEST_YEAR] for layer, pins in tg.TEST_FEDS_FILE_MD5.items()},
            "matching_rule": (
                "One unique FEDS fire whose t_st date is within -1/+2 days of the FPA-FOD discovery "
                "date and whose perimeter lies within the fixed 3 km radius during the first 24 hours "
                "after t_st. Each retained episode has five consecutive 12-hour FEDS states from its "
                "initial observed state through +48 hours."),
        },
        "deduplication": {
            "rule": "ADR-030 section 6: one record per FEDS fire (fireID and start time); when several "
                    "FPA-FOD records join the same FEDS fire, keep the one with the lowest fod_id.",
            "excluded_records": excluded,
        },
        "replication_gate": {"passes": True, "report": "reports/real-fire-data/test2024-replication-2023-v1.json"},
        "information_boundary": {
            "agent_inputs": ["initial FEDS perimeter and active-front state",
                             "LANDFIRE LF2023 fuel and LF2020 terrain for the episode map",
                             "declared weather inputs",
                             "standardized resource budget and current simulator state"],
            "evaluation_only": ["future FEDS state timestamps and geometries",
                                "FPA-FOD discovery point and metadata"],
            "excluded_from_policy": ["reported final area", "MTBS identifier and final perimeter",
                                     "FLE post-hoc outcome",
                                     "LANDFIRE LF2024 (it would likely contain the 2024 fires: leakage)"],
        },
        "limitations": [
            "The FPA-FOD discovery point is an incident reference point with unknown case-specific positional uncertainty, not a verified ignition coordinate.",
            "The candidate frame is restricted to screened >=5,000-acre incidents in ten western states and is not a representative national sample.",
            "FEDS perimeters are satellite-derived 375 m observations and are noisy references, not ground-truth fire boundaries.",
            "Fuel is LANDFIRE LF2023 (pre-event for 2024), a different release from TRAIN (LF2016) and VALIDATION (LF2022).",
        ],
        "cases": kept,
    }
    report = {
        "schema_version": BUILD_SCHEMA,
        "adr": "ADR-085",
        "created_utc": manifest["created_utc"],
        "test_plan_sha256": plan_sha,
        "replication": {"passes": True, "created_utc": replication.get("created_utc")},
        "screen_rows": len(rows),
        "status_counts": _status_counts(xrows),
        "two_consecutive": sum(bool(r["feds"].get("selected"))
                               and bool(r["feds"]["selected"].get("two_consecutive_12h_states"))
                               for r in xrows),
        "full_48h": sum(bool(r["feds"].get("selected"))
                        and bool(r["feds"]["selected"].get("five_states_cover_48h")) for r in xrows),
        "selected_before_dedup": len(selected),
        "duplicates_excluded": len(excluded),
        "cases": len(kept),
        "screen": rows,
        "feds_status_by_record": {r["scenario_id"]: dict(status=r["feds"]["status"],
                                                        candidate_count=r["feds"].get("candidate_count"))
                                  for r in xrows},
        "kept_scenario_ids": [c["scenario_id"] for c in kept],
    }
    return manifest, report


def _write(path: Path, data: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return sha256_file(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("replicate", "build"))
    parser.add_argument("--test-plan", type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        if args.command == "replicate":
            report = replicate_2023()
            _write(tg.REPLICATION_REPORT, report)
            print(json.dumps(dict(report=str(tg.REPLICATION_REPORT), passes=report["passes"],
                                  frame=dict(rows=report["frame"]["rows"], missing=report["frame"]["missing"],
                                             extra=report["frame"]["extra"],
                                             mismatches=report["frame"]["mismatches"]),
                                  cohort=dict(cases=report["cohort"]["cases"],
                                              missing=report["cohort"]["missing"],
                                              extra=report["cohort"]["extra"],
                                              mismatches=report["cohort"]["mismatches"])), indent=2))
            if not report["passes"]:
                print("STOP: the 2023 replication gate failed; do not open 2024 (ADR-085 item 4).")
                return 2
            return 0
        if tg.TEST_MANIFEST.exists():
            raise ValueError("%s exists; the TEST cohort is built once." % tg.TEST_MANIFEST)
        replication = json.loads(tg.REPLICATION_REPORT.read_text(encoding="utf-8"))
        manifest, report = build_test_cohort(args.test_plan, replication)
        report["manifest_sha256"] = _write(tg.TEST_MANIFEST, manifest)
        _write(tg.COHORT_REPORT, report)
        print(json.dumps(dict(manifest=str(tg.TEST_MANIFEST), manifest_sha256=report["manifest_sha256"],
                              screen_rows=report["screen_rows"], status_counts=report["status_counts"],
                              full_48h=report["full_48h"], duplicates_excluded=report["duplicates_excluded"],
                              cases=report["cases"]), indent=2))
        return 0
    except Exception as exc:
        print("TEST cohort step failed: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
