"""TASK-051: budget learning and fine-tuning on the dispatch platform (ADR-070/071).

Sample building, scripted and learned policy evaluation in ``DispatchLineEnv``, and the
pre-registered statistics. Training helpers import ``sb3_contrib`` lazily, so the rest of
the module runs without torch (CI).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import ca_phase_b as pb
from .budget_response import USED_SALTS, make_large_case, spread_variant
from .dispatch_control import CONTRACT_VERSION, DispatchLineEnv

TRAIN_SALT = "TASK051-train"
EVAL_SALT = "TASK051-eval"
TRAIN_SEEDS = tuple(range(72000, 72200))
EVAL_SEEDS = tuple(range(73000, 73100))
PILOT_SEEDS = (72990, 72991, 72992)
TRAIN_VARIANTS = (0, 1, 2, 3)
EVAL_VARIANTS = (0, 1)
MIN_GROWTH_CELLS = 500
MAX_ATTEMPTS = 32
BASE_BUDGET = 2
TARGET_BUDGETS = (1, 4)
EVAL_BUDGETS = (1, 2, 4)
RULES = pb.POLICIES  # sector0..sector7 and downwind
# Fire seeds already used by earlier work (ADR-064/067 and older); TASK-051 must not touch them.
USED_SEED_RANGES = ((0, 255), (69990, 69992), (70000, 70059), (70990, 70995), (71000, 71059))
USED_SEED_FLOOR = 1_000_000

# ADR-073: the frozen PPO_SETTINGS did not learn (learnability check, ADR-072 addendum).
# Three candidates for learning from scratch; network, reward, gamma, decisions unchanged.
_TUNE_COMMON = dict(gamma=1.0, gae_lambda=1.0, vf_coef=0.5, max_grad_norm=0.5, target_kl=None,
                    n_epochs=10, clip_range=0.2)
TUNE_CANDIDATES = {
    "K1": dict(_TUNE_COMMON, learning_rate=3e-4, n_steps=128, batch_size=32, ent_coef=0.01),
    "K2": dict(_TUNE_COMMON, learning_rate=1e-3, n_steps=128, batch_size=32, ent_coef=0.01),
    "K3": dict(_TUNE_COMMON, learning_rate=3e-4, n_steps=256, batch_size=64, ent_coef=0.0),
    # ADR-076: K1 with a three times larger entropy bonus, so the second decision keeps
    # being explored (K1 collapsed to `downwind`-like play, entropy 0.07-0.22)
    "K1e": dict(_TUNE_COMMON, learning_rate=3e-4, n_steps=128, batch_size=32, ent_coef=0.03),
}
ADR073_CANDIDATES = ("K1", "K2", "K3")  # the ADR-073 tuning set; K1e came later (ADR-076)
TUNE_SEED = 100  # learner seed for tuning, apart from the study seeds 0-9
TUNE_CASES = (60, 120)  # train cases used to choose; the learnability check uses 0-59
TUNE_ENTROPY_MAX = 0.85


def choose_learner(rows: Dict[str, dict], random_saved: float) -> Optional[str]:
    """ADR-073 rule: among candidates with mean normalized entropy <= 0.85 and saved above the
    uniform random policy, the highest saved (ties: lower entropy, then name). None if none."""
    ok = [k for k, r in rows.items()
          if r["entropy"] <= TUNE_ENTROPY_MAX and r["saved"] > random_saved]
    if not ok:
        return None
    return min(ok, key=lambda k: (-rows[k]["saved"], rows[k]["entropy"], k))


def check_seeds(seeds: Sequence[int]) -> None:
    for s in seeds:
        if type(s) is not int or s < 0:
            raise ValueError("seeds must be non-negative integers")
        if s >= USED_SEED_FLOOR or any(lo <= s <= hi for lo, hi in USED_SEED_RANGES):
            raise ValueError("seed %d was already used before TASK-051" % s)


def noop_growth(case: pb.LineCase) -> int:
    """New no-op cells over the full 60 h, as DispatchLineEnv's reward denominator."""
    prior = case.scar | case.front
    return int((pb.noop_final(case).ever_burned & ~prior).sum())


def build_cases(seeds: Sequence[int], salt: str, variants: Sequence[int], *,
                shape=(256, 256), min_growth: int = MIN_GROWTH_CELLS,
                max_attempts: int = MAX_ATTEMPTS) -> Tuple[List[pb.LineCase], dict]:
    """Large fires with spread variants; every variant must itself grow >= min_growth."""
    check_seeds(seeds)
    if salt in USED_SALTS:
        raise ValueError("salt %r was already used" % salt)
    cases, log = [], dict(excluded_seeds=[], excluded_variants=[], fires=0)
    for seed in seeds:
        case, meta = make_large_case(seed, shape=shape, min_growth_cells=min_growth,
                                     max_attempts=max_attempts)
        if case is None:
            log["excluded_seeds"].append(int(seed))
            continue
        log["fires"] += 1
        for k in variants:
            v = spread_variant(case, salt, int(k))
            growth = noop_growth(v)
            if growth < min_growth:
                log["excluded_variants"].append(dict(case=v.name, noop_new_cells=growth))
            else:
                cases.append(v)
        release_caches([case])  # variants share this landscape and its spread cache
    log["cases"] = [c.name for c in cases]
    return cases, log


def slim_cases(cases) -> None:
    """Drop ``Landscape.slope_into`` (8 x H x W float64, a third of a fire's memory).

    It is only an intermediate of ``Landscape.__post_init__`` (``slope_factor`` is derived
    from it there) and is never read during simulation, so results do not change (tested).
    """
    for c in cases:
        c.landscape.slope_into = None


def release_caches(cases, keep=None) -> None:
    """Empty the spread cache of every landscape in ``cases`` except ``keep``.

    ``Landscape.log_q_cache`` memoizes up to 64 arrays of 8 x H x W float64 per landscape
    (~250 MB at 256x256). It is a pure function of (wind, direction, scale), so emptying it
    never changes a result; keeping it on every fire does not fit in memory.
    """
    seen = set()
    for c in cases:
        land = c.landscape
        if land is keep or id(land) in seen:
            continue
        seen.add(id(land))
        if land.log_q_cache:
            land.log_q_cache.clear()


def fire_of(case_name: str) -> str:
    """The fire a spread variant belongs to (the name before '@')."""
    return case_name.split("@", 1)[0]


# ---------------------------------------------------------------- policies

def rule_actor(name: str) -> Callable[[DispatchLineEnv, np.ndarray], int]:
    policy = pb.make_policy(name)

    def act(env, _obs):
        # The frozen runner stops asking once the fire is out or the budget is spent
        # (ca_phase_b._run_dispatch); policy_view() has no decision hour after an early end.
        if env.native_done or env.remaining_budget <= 0:
            return 0
        sector = policy(env.policy_view())
        return 0 if sector is None else int(sector) + 1
    return act


def model_actor(model) -> Callable[[DispatchLineEnv, np.ndarray], int]:
    def act(env, obs):
        action, _ = model.predict(obs, action_masks=env.action_masks(), deterministic=True)
        return int(action)
    return act


def run_policy(env: DispatchLineEnv, case_index: int, budget: int, act) -> dict:
    obs, _ = env.reset(options=dict(case_index=int(case_index), budget=int(budget)))
    done, total, info, invalid = False, 0.0, {}, 0
    while not done:
        obs, reward, done, _, info = env.step(act(env, obs))
        total += reward
        invalid += int(info["invalid_action"])
    return dict(case=info["case"], budget=int(budget), saved=float(info["saved_fraction"]),
                ret=float(total), lines=int(info["lines"]), units_lost=int(info["units_lost"]),
                close_calls=int(info["close_calls"]), retreats=int(info["retreats"]),
                invalid=invalid, fire_out_early=bool(env.fire_out_early))


def evaluate(env: DispatchLineEnv, act, budgets: Sequence[int], label: str) -> List[dict]:
    rows = []
    for b in budgets:
        for i in range(len(env.cases)):
            row = run_policy(env, i, b, act)
            row["policy"] = label
            rows.append(row)
    return rows


def choose_best_fixed(rows: Sequence[dict], budget: int) -> Tuple[str, Dict[str, float]]:
    """Best single rule by mean saved fraction at one budget (TRAIN rows only)."""
    means = {}
    for name in RULES:
        vals = [r["saved"] for r in rows if r["policy"] == name and r["budget"] == budget]
        if vals:
            means[name] = float(np.mean(vals))
    if not means:
        raise ValueError("no rows for budget %d" % budget)
    best = max(RULES, key=lambda n: (means.get(n, -np.inf), -RULES.index(n)))
    return best, means


# -------------------------------------------------------------- statistics

def per_fire(rows: Sequence[dict], key: str = "saved") -> Dict[str, float]:
    """Mean over spread variants for each fire."""
    acc: Dict[str, List[float]] = {}
    for r in rows:
        acc.setdefault(fire_of(r["case"]), []).append(float(r[key]))
    return {f: float(np.mean(v)) for f, v in acc.items()}


def sign_flip_test(diffs, n: int = 10_000, seed: int = 0) -> float:
    """Two-sided paired sign-flip p-value for the mean difference."""
    d = np.asarray(diffs, dtype=float)
    if not len(d):
        raise ValueError("no differences")
    observed = abs(d.mean())
    if observed == 0.0:
        return 1.0
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(n, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return float((1 + np.sum(null >= observed - 1e-15)) / (n + 1))


def holm(pvalues: Dict[str, float]) -> Dict[str, float]:
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m, running, out = len(items), 0.0, {}
    for i, (name, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[name] = running
    return out


def two_level_bootstrap(matrix, n: int = 10_000, seed: int = 0, alpha: float = 0.05):
    """CI of the grand mean of a (training seed x fire) matrix, resampling seeds then fires."""
    m = np.asarray(matrix, dtype=float)
    if m.ndim != 2 or not m.size:
        raise ValueError("matrix must be 2-D and non-empty")
    rng = np.random.default_rng(seed)
    s = rng.integers(m.shape[0], size=(n, m.shape[0]))
    f = rng.integers(m.shape[1], size=(n, m.shape[1]))
    means = np.array([m[s[i]][:, f[i]].mean() for i in range(n)])
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def describe(diffs) -> dict:
    d = np.asarray(diffs, dtype=float)
    worst = int(np.argmax(np.abs(d)))
    rest = np.delete(d, worst)
    return dict(mean=float(d.mean()), median=float(np.median(d)), positive=int((d > 1e-12).sum()),
                negative=int((d < -1e-12).sum()), zero=int((np.abs(d) <= 1e-12).sum()),
                mean_without_largest=float(rest.mean()) if len(rest) else None)


def helps(adjusted_p: float, mean: float, ci_low: float, min_effect: float = 0.01) -> bool:
    return adjusted_p < 0.05 and mean >= min_effect and ci_low > 0.0


# ---------------------------------------------------------------- training

_NOOP_CACHES: Dict[Tuple[str, ...], dict] = {}


def make_env(cases: Sequence[pb.LineCase], budget: int, min_growth: int = MIN_GROWTH_CELLS,
             **env_options):
    """A one-budget ``DispatchLineEnv`` whose no-op references are shared in this process.

    The no-op run depends only on the case, so environments over the same case list (other
    budgets, fine-tuning, evaluation) reuse it instead of recomputing it. The growth floor is
    checked exactly as ``DispatchLineEnv(min_noop_new_cells=...)`` does. ``env_options``
    (crew, standoff, trend_features) go to ``DispatchLineEnv``; the no-op run does not
    depend on them, so the shared no-op cache stays valid.
    """
    env = DispatchLineEnv(cases, budgets=(int(budget),), min_noop_new_cells=0, **env_options)
    key = tuple(c.name for c in env.cases)
    env._noop_cache = _NOOP_CACHES.setdefault(key, {})
    small = []
    for i, c in enumerate(env.cases):
        if min_growth and env._noop_reference(i)[0][-1] < int(min_growth):
            small.append(c.name)
        release_caches([c])
    if small:
        raise ValueError("no-op growth below %d cells: %s" % (int(min_growth), small))
    _keep_one_fire_cached(env)
    return env


def _keep_one_fire_cached(env) -> None:
    """After every reset only the current fire keeps its spread cache (bounded memory)."""
    reset = env.reset

    def bounded_reset(*, seed=None, options=None):
        out = reset(seed=seed, options=options)
        release_caches(env.cases, keep=env.case.landscape)
        return out
    env.reset = bounded_reset


def train(env, steps: int, seed: int, model=None, settings: Optional[dict] = None,
          log_dir=None):
    """Train a new MaskablePPO (64x64, common_control_rl settings) or continue ``model``.

    A loaded model has no env, so the new env is attached before seeding (ADR-072 addendum);
    otherwise SB3 leaves it unseeded and fine-tune case sampling is not reproducible.
    ``log_dir`` writes SB3's per-update diagnostics to ``progress.csv`` (no effect on numbers).
    """
    from .common_control_rl import create_model
    if model is None:
        model = create_model(env=env, seed=int(seed), settings=settings)
    else:
        model.set_env(env)
        model.set_random_seed(int(seed))
    if log_dir is not None:
        from stable_baselines3.common.logger import configure
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        model.set_logger(configure(str(log_dir), ["csv"]))
    try:
        model.learn(total_timesteps=int(steps), reset_num_timesteps=True)
    finally:
        if log_dir is not None:
            model.logger.close()  # flush and release progress.csv (Windows keeps it locked)
    return model


def train_chunked(env, steps: int, seed: int, settings: Optional[dict] = None, *,
                  partial, chunk: int = 10_240, log_dir=None, stop_after: Optional[int] = None,
                  model=None):
    """Train from scratch with a checkpoint every ``chunk`` decisions (ADR-076).

    ``model`` (TASK-057, ADR-079): continue a loaded model instead of starting from scratch,
    for ``steps`` more decisions. Uninterrupted, this equals ``train(env, steps, seed,
    model=model)`` (tested); a stopped run resumes from ``partial`` as below.

    Chunks continue the same ``learn`` (``reset_num_timesteps=False``), so an uninterrupted
    run is identical to one ``learn(steps)`` call (tested). After each chunk the model is
    saved to ``partial`` with its decision count; a later call resumes from it, reseeded
    with ``seed + decisions``, so a resumed run is complete but not bit-identical to an
    uninterrupted one. Partial files are removed when the run is complete.
    ``stop_after`` (tests only) stops after that many decisions and returns None.
    """
    from .common_control_rl import create_model
    partial = Path(partial)
    state_path = partial.with_suffix(".json")
    done, resumed, restart = 0, False, False
    if partial.exists() and state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        model = load_model(partial, state["sha256"])
        model.set_env(env)
        model.set_random_seed(int(seed) + int(state["decisions"]))
        done, resumed = int(state["decisions"]), True
    elif model is not None:  # continue a loaded model, as train(..., model=model) does
        model.set_env(env)
        model.set_random_seed(int(seed))
        restart = True  # the first chunk restarts the decision count at 0
    else:
        model = create_model(env=env, seed=int(seed), settings=settings)
    if log_dir is not None:
        from stable_baselines3.common.logger import configure
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        name = "progress-resumed-at-%d" % done if resumed else "progress"
        model.set_logger(configure(str(Path(log_dir) / name) if resumed else str(log_dir), ["csv"]))
    try:
        while restart or model.num_timesteps < int(steps):
            step = min(int(chunk), int(steps) - (0 if restart else model.num_timesteps))
            model.learn(total_timesteps=step, reset_num_timesteps=restart)
            restart = False
            if model.num_timesteps < int(steps):
                tmp = partial.with_name(partial.stem + ".tmp.zip")
                model.save(str(tmp))
                digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
                os.replace(tmp, partial)  # atomic: a crash never leaves a half-written partial
                state_path.write_text(json.dumps(dict(decisions=int(model.num_timesteps),
                                                      sha256=digest)) + "\n", encoding="utf-8")
                if stop_after is not None and model.num_timesteps >= stop_after:
                    return None
    finally:
        if log_dir is not None:
            model.logger.close()
    for p in (partial, state_path):
        if p.exists():
            p.unlink()
    return model


def save_model(model, path) -> dict:
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(path))
    return dict(path=path.as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                contract=CONTRACT_VERSION)


def load_model(path, sha256: str):
    from sb3_contrib import MaskablePPO
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError("checkpoint hash mismatch: %s" % path)
    return MaskablePPO.load(str(path), device="cpu")
