"""Signal check before training (TASK-051 follow-up, ADR-074): is there anything to learn?

Pure functions on per-case value tables; no simulation here. A setting can support the
TASK-051 questions only if (U1) the choice changes the outcome and (U2) the better choice
can be recognised from the observation, measured leave-fire-out against the best fixed
choice. U3 (the budget changes the best choice) is reported for the fine-tuning question.
"""
from __future__ import annotations

from typing import Dict, Sequence

import numpy as np

U1_MEDIAN_BEST_MIN = 0.05
U1_SHARE_BEST_BELOW_1PCT_MAX = 0.25
U2_MIN_GAIN = 0.01
KNN_K = 10
RIDGE_ALPHA = 10.0  # as the action-value learner of ADR-059
BOOTSTRAP = 10_000


def fire_cluster_ci(values, fires, n: int = BOOTSTRAP, seed: int = 0):
    """95% CI of the mean, resampling fires (variants of a fire are not independent)."""
    groups: Dict[str, list] = {}
    for v, f in zip(values, fires):
        groups.setdefault(f, []).append(float(v))
    arrays = [np.asarray(g) for g in groups.values()]
    sums = np.array([a.sum() for a in arrays])
    counts = np.array([len(a) for a in arrays])
    rng = np.random.default_rng(seed)
    pick = rng.integers(len(arrays), size=(n, len(arrays)))
    means = sums[pick].sum(axis=1) / counts[pick].sum(axis=1)
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def loo_best_fixed(values: np.ndarray, fires: Sequence[str]) -> np.ndarray:
    """Per case, the value of the option with the best mean on the *other* fires."""
    values = np.asarray(values, float)
    fires = np.asarray(fires)
    out = np.empty(len(values))
    for i in range(len(values)):
        other = fires != fires[i]
        out[i] = values[i, int(np.argmax(values[other].mean(axis=0)))]
    return out


def knn_pick(X: np.ndarray, values: np.ndarray, fires: Sequence[str], k: int = KNN_K) -> np.ndarray:
    """Per case, the value of the option a k-nearest-neighbour model would choose from the
    observation, fitted only on the other fires (leave-fire-out)."""
    X = np.asarray(X, float)
    values = np.asarray(values, float)
    fires = np.asarray(fires)
    sd = X.std(axis=0)
    Xs = (X - X.mean(axis=0)) / np.where(sd > 1e-9, sd, 1.0)
    out = np.empty(len(values))
    for i in range(len(values)):
        other = np.flatnonzero(fires != fires[i])
        near = other[np.argsort(np.linalg.norm(Xs[other] - Xs[i], axis=1), kind="stable")[:k]]
        out[i] = values[i, int(np.argmax(values[near].mean(axis=0)))]
    return out


def ridge_pick(X: np.ndarray, values: np.ndarray, fires: Sequence[str],
               alpha: float = RIDGE_ALPHA) -> np.ndarray:
    """Per case, the value of the option a ridge regression (one output per option, features
    standardised on the training fold) would choose; fitted only on the other fires."""
    X = np.asarray(X, float)
    values = np.asarray(values, float)
    fires = np.asarray(fires)
    out = np.empty(len(values))
    for f in np.unique(fires):
        test, train = fires == f, fires != f
        mu, sd = X[train].mean(axis=0), X[train].std(axis=0)
        sd = np.where(sd > 1e-9, sd, 1.0)
        A = (X[train] - mu) / sd
        y_mu = values[train].mean(axis=0)
        W = np.linalg.solve(A.T @ A + alpha * np.eye(A.shape[1]), A.T @ (values[train] - y_mu))
        pred = ((X[test] - mu) / sd) @ W + y_mu
        out[test] = values[test][np.arange(test.sum()), pred.argmax(axis=1)]
    return out


def _gain(picked, fixed, fires):
    diff = picked - fixed
    lo, hi = fire_cluster_ci(diff, fires)
    return dict(picked=float(picked.mean()), gain=float(diff.mean()), ci95=[lo, hi],
                passes=bool(diff.mean() >= U2_MIN_GAIN and lo > 0.0))


def learnability(X, values, fires) -> dict:
    """U2: a choice from the observation (kNN or ridge, both leave-fire-out) minus the
    leave-fire-out best fixed option, with fire-cluster CIs. Passes if either learner passes;
    both are lower bounds on what a learned policy could use."""
    fixed = loo_best_fixed(values, fires)
    knn = _gain(knn_pick(X, values, fires), fixed, fires)
    ridge = _gain(ridge_pick(X, values, fires), fixed, fires)
    return dict(fixed=float(fixed.mean()), knn=knn, ridge=ridge,
                passes=bool(knn["passes"] or ridge["passes"]))


def impact(best_per_case) -> dict:
    """U1: does the best option save a meaningful share of the no-op growth?"""
    best = np.asarray(best_per_case, float)
    median, low = float(np.median(best)), float((best < 0.01).mean())
    return dict(median_best=median, mean_best=float(best.mean()), share_best_below_1pct=low,
                passes=bool(median >= U1_MEDIAN_BEST_MIN and low <= U1_SHARE_BEST_BELOW_1PCT_MAX))


def budget_dependence(values_b2, values_b4, fires) -> dict:
    """U3 (reported): at B=4, the rule chosen for B=4 minus the rule chosen for B=2
    (both chosen on the other fires)."""
    values_b2, values_b4 = np.asarray(values_b2, float), np.asarray(values_b4, float)
    fires = np.asarray(fires)
    diff = np.empty(len(values_b4))
    for i in range(len(values_b4)):
        other = fires != fires[i]
        r4 = int(np.argmax(values_b4[other].mean(axis=0)))
        r2 = int(np.argmax(values_b2[other].mean(axis=0)))
        diff[i] = values_b4[i, r4] - values_b4[i, r2]
    lo, hi = fire_cluster_ci(diff, fires)
    return dict(gain_of_b4_specific_rule=float(diff.mean()), ci95=[lo, hi])
