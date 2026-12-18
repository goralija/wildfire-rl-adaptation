"""TASK-052 (ADR-083): real FEDS TRAIN fires as dispatch-platform cases (phase 4).

Each real fire (FEDS burn scar and front, LANDFIRE fuel and terrain, gridMET weather) becomes
a :class:`~wildfire_rl.ca_phase_b.LineCase` on the full 256 x 256 raster at 180 m (D7, the
training map size) with the training wind factor 0.1 (D3). Spread is still the project's CA.
Two CA spread seeds per fire (D5) and the 500-cell no-op floor of training (D4) follow the
synthetic test sets; nothing is removed after results. The urban zone (LANDFIRE fuel 91)
is only descriptive.

Loading needs rasterio and pyproj (the geo extra, ``.venv``); the prepared cases are a
pickle that the RL venv reads. Phase 4 loads TRAIN (ADR-083), phase 5 VALIDATION once
(ADR-084), phase 6 TEST 2024 once (ADR-085) and only under the frozen plan; without it TEST is
refused before any file is opened (and by ``feds_simfire_setup`` again).
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import budget_learning as bl
from . import ca_phase_b as pb
from . import hybrid as hy
from . import priority as pr
from .budget_response import USED_SALTS, spread_variant
from .synthetic_env import EpisodeSpec

TASK = "TASK-052"
SALT = "TASK052-train"
VARIANTS = (0, 1)
MAP_SIZE = 256
WIND_ADJUSTMENT = pb.ALIGNED_WIND_ADJUSTMENT  # 0.1, as training and ADR-031
MIN_GROWTH_CELLS = bl.MIN_GROWTH_CELLS
MIN_FIRES = 20
URBAN_FUEL = 91
URBAN_MIN_ZONE_NOOP = pr.MIN_ZONE_NOOP
PHASE4_SPLIT = "train"
VALIDATION_SPLIT = "validation"
SPLITS = (PHASE4_SPLIT, VALIDATION_SPLIT)
# ADR-084 (phase 5): new spread seeds, non-inferiority margin and the small-sample rule
VALIDATION_SALT = "TASK052-validation"
NONINFERIORITY_MARGIN = 0.02
MIN_FIRES_FOR_TEST = 5
# ADR-085 (phase 6): TEST 2024 once, same decision as ADR-084, new spread seeds
TEST_SPLIT = "test"
TEST_SALT = "TASK052-test"

_USED = (set(USED_SALTS) | set(hy.USED_TEST_SALTS)
         | {hy.T2.salt, hy.T3.salt, bl.TRAIN_SALT, bl.EVAL_SALT,
            pr.TEST_ZONE_SALT, pr.TRAIN_ZONE_SALT})


def line_case(spec: EpisodeSpec) -> pb.LineCase:
    """The dispatch-platform case of one real episode (60 hourly weather steps, 256 x 256)."""
    if spec.landscape.shape != (MAP_SIZE, MAP_SIZE):
        raise ValueError("real cases use the full %d x %d raster, got %s"
                         % (MAP_SIZE, MAP_SIZE, spec.landscape.shape))
    steps = tuple(spec.weather.steps[:pb.TOTAL_HOURS])
    if len(steps) != pb.TOTAL_HOURS:
        raise ValueError("weather shorter than the %d h episode" % pb.TOTAL_HOURS)
    return pb.LineCase(name=spec.name, landscape=spec.landscape, scar=spec.scar.copy(),
                       front=spec.front.copy(), weather=steps, seed=int(spec.seed),
                       params=spec.params)


def load_real_line_cases(split: str = PHASE4_SPLIT, *, manifest_path: Optional[Path] = None,
                         weather_path: Optional[Path] = None, input_root: Optional[Path] = None,
                         scenario_ids: Optional[Sequence[str]] = None,
                         test_plan: Optional[Path] = None,
                         ) -> List[Tuple[pb.LineCase, dict]]:
    """Verified real cases of ``split`` as ``(LineCase, metadata)`` in manifest order.

    TRAIN (phase 4, ADR-083) or VALIDATION (phase 5, ADR-084); TEST (phase 6, ADR-085) only
    with ``test_plan`` naming the frozen plan.
    """
    if split == TEST_SPLIT:
        from . import test_gate
        test_gate.require_test_plan(test_plan)
    elif split not in SPLITS:
        raise ValueError("only TRAIN or VALIDATION are loaded; %r is refused" % split)
    from . import feds_simfire_setup as fs
    from .synthetic_real_cases import load_real_episode_specs

    episodes = load_real_episode_specs(
        (split,), manifest_path=Path(manifest_path or fs.MANIFEST),
        weather_path=Path(weather_path or fs.WEATHER), input_root=Path(input_root or fs.INPUT_ROOT),
        scenario_ids=scenario_ids, crop_size=MAP_SIZE, wind_adjustment=WIND_ADJUSTMENT,
        test_plan=test_plan)
    return [(line_case(spec), meta) for spec, meta in episodes]


def urban_zone(case: pb.LineCase) -> np.ndarray:
    """Burnable LANDFIRE fuel-91 cells outside the initial fire."""
    land = case.landscape
    return (land.fuel == URBAN_FUEL) & land.burnable & ~(case.scar | case.front)


def _touches_edge(mask: np.ndarray) -> bool:
    return bool(mask[0].any() or mask[-1].any() or mask[:, 0].any() or mask[:, -1].any())


def build_real_set(base_cases: Sequence[pb.LineCase], salt: str = SALT,
                   variants: Sequence[int] = VARIANTS, *, min_growth: int = MIN_GROWTH_CELLS,
                   zone_min: int = URBAN_MIN_ZONE_NOOP,
                   ) -> Tuple[List[pb.LineCase], Dict[str, np.ndarray], dict]:
    """Spread variants of every fire, the growth floor and the urban subset (ADR-083).

    Returns (kept cases, urban zones of kept cases that reach ``zone_min`` burned zone cells
    in the no-op run, log). Every variant is logged with its no-op growth, whether the no-op
    fire reaches the map edge and its urban cells; nothing is replaced.
    """
    if not salt or salt in _USED:
        raise ValueError("salt %r was already used" % salt)
    cases: List[pb.LineCase] = []
    zones: Dict[str, np.ndarray] = {}
    log = dict(salt=salt, variants=[int(k) for k in variants], min_growth=int(min_growth),
               zone_min=int(zone_min), fires=0, accepted_fires=[], fires_below_floor=[],
               excluded_variants=[], urban={})
    rows = []
    for base in base_cases:
        log["fires"] += 1
        kept_any = False
        for k in variants:
            v = spread_variant(base, salt, int(k))
            noop = pb.noop_final(v)
            prior = v.scar | v.front
            new = noop.ever_burned & ~prior
            growth = int(new.sum())
            zone = urban_zone(v)
            zone_noop = int((new & zone).sum())
            row = dict(case=v.name, fire=base.name, seed=int(v.seed), noop_new_cells=growth,
                       noop_edge=_touches_edge(noop.ever_burned), urban_cells=int(zone.sum()),
                       urban_noop_cells=zone_noop)
            rows.append(row)
            if growth < int(min_growth):
                log["excluded_variants"].append(dict(case=v.name, noop_new_cells=growth))
                continue
            kept_any = True
            cases.append(v)
            if zone_noop >= int(zone_min):
                zones[v.name] = zone
                log["urban"][v.name] = dict(zone_cells=int(zone.sum()), zone_noop_cells=zone_noop)
        bl.release_caches([base])
        (log["accepted_fires"] if kept_any else log["fires_below_floor"]).append(base.name)
    log["variants"] = rows
    return cases, zones, log
