"""ADR-085: the one lock that opens TEST 2024, and only under the frozen plan.

Every step of the real-fire pipeline (FPA-FOD screen, FEDS layers, LANDFIRE inputs, gridMET,
case loading, runner) accepts the split ``"test"`` only when it is handed the frozen plan
``configs/frozen/task-052-real-test-v1.json`` whose sha256 is pinned here. Without it, or
with any changed copy, TEST stays closed exactly as before. TRAIN and VALIDATION are not
affected.

Fuel: LANDFIRE LF2023 describes the landscape up to the end of 2023, before the 2024 fires.
LF2024 is not used because it would likely already contain the 2024 fires themselves, so the
policy would see the outcome it is scored on (information leakage). LF2022, used for
VALIDATION, is no longer on the LANDFIRE service.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Optional

ROOT = Path(__file__).resolve().parents[2]
TEST_SPLIT = "test"
TEST_YEAR = 2024
OPEN_SPLITS = ("train", "validation")
TEST_PLAN = ROOT / "configs" / "frozen" / "task-052-real-test-v1.json"
TEST_PLAN_SHA256 = "843e73ecbbf2e11b6ed0142859274340038fc76bd0157f764836664bc9bdcd64"
TEST_FEDS_FILE_MD5 = {
    "perimeter": {2024: "d5508cd4b7c6ef7e839e62d1d1e990e6"},
    "fireline": {2024: "24eeea4f3f781bb848ce2330484b9b99"},
}
TEST_FUEL_RELEASE = "LF2023"
TEST_FUEL_SERVICE = ("https://lfps.usgs.gov/arcgis/rest/services/Landfire_LF2023/"
                     "LF2023_FBFM13_CONUS/ImageServer/exportImage")
# gridMET years a 2024 episode may touch (its pre-start day or its last segment can cross
# a year boundary); only the years an episode needs are fetched.
TEST_GRIDMET_YEARS = (2023, 2024, 2025)
# Separate local paths and committed reports, so no TRAIN/VALIDATION file is touched.
TEST_MANIFEST = ROOT / "data" / "manifests" / "feds-episode-cohort-test2024-v1.json"
TEST_INPUT_ROOT_NAME = ".local/feds-simfire-cases-test2024"
TEST_WEATHER_NAME = ".local/gridmet/feds-episode-weather-test2024-v1.json"
REPLICATION_REPORT = ROOT / "reports" / "real-fire-data" / "test2024-replication-2023-v1.json"
COHORT_REPORT = ROOT / "reports" / "real-fire-data" / "test2024-cohort-build-v1.json"
PREFLIGHT_REPORT = ROOT / "reports" / "real-fire-data" / "feds-simfire-grid-preflight-test2024-v1.json"
INPUT_COVERAGE_REPORT = ROOT / "reports" / "real-fire-data" / "feds-simfire-input-test-coverage-v1.json"
WEATHER_COVERAGE_REPORT = ROOT / "reports" / "real-fire-data" / "feds-gridmet-weather-test2024-coverage-v1.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def require_test_plan(plan: Optional[Path]) -> str:
    """Return the plan's sha256 if it is the frozen ADR-085 plan; raise otherwise."""
    if plan is None:
        raise ValueError("TEST stays closed: no ADR-085 plan was given.")
    plan = Path(plan)
    if not plan.is_file():
        raise ValueError("TEST stays closed: plan %s does not exist." % plan)
    digest = _sha256(plan)
    if digest != TEST_PLAN_SHA256:
        raise ValueError("TEST stays closed: %s (sha256 %s) is not the frozen ADR-085 plan %s."
                         % (plan, digest, TEST_PLAN_SHA256))
    cfg = json.loads(plan.read_text(encoding="utf-8"))
    if cfg.get("adr") != "ADR-085" or cfg.get("data", {}).get("split") != TEST_SPLIT:
        raise ValueError("TEST stays closed: the plan is not the ADR-085 TEST plan.")
    return digest


def check_split(split: str, test_plan: Optional[Path] = None) -> str:
    """TRAIN and VALIDATION as before; TEST only under the frozen plan."""
    if split in OPEN_SPLITS:
        return split
    if split == TEST_SPLIT:
        require_test_plan(test_plan)
        return split
    raise ValueError("Only TRAIN or VALIDATION cases can be loaded; TEST stays closed "
                     "(it opens only under ADR-085); %r is refused." % (split,))


def feds_md5_pins(test_plan: Optional[Path]) -> Dict[str, Dict[int, str]]:
    """The FEDS MD5 pins with the 2024 layers added, only under the frozen plan."""
    require_test_plan(test_plan)
    try:
        from scripts.audit_feds_fpa_fle_crosswalk import FEDS_FILE_MD5
    except ModuleNotFoundError:
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        from audit_feds_fpa_fle_crosswalk import FEDS_FILE_MD5
    return {layer: {**FEDS_FILE_MD5[layer], **TEST_FEDS_FILE_MD5[layer]} for layer in FEDS_FILE_MD5}
