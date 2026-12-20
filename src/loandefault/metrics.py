"""Ranking, probability quality and paired bootstrap comparisons."""

import numpy as np
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score


def ece(y, p, bins: int = 10) -> float:
    """Expected calibration error with equal-count bins: weighted gap between mean risk and rate."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    order = np.argsort(p)
    return float(
        sum(len(i) / len(y) * abs(p[i].mean() - y[i].mean()) for i in np.array_split(order, bins))
    )


def summary(y, p) -> dict[str, float]:
    y = np.asarray(y, float)
    return {
        "auc": roc_auc_score(y, p),
        "log_loss": log_loss(y, np.clip(p, 1e-6, 1 - 1e-6)),
        "brier": brier_score_loss(y, p),
        "ece": ece(y, p),
        "mean_p": float(np.mean(p)),
        "rate": float(y.mean()),
    }


def auc_gap(y, a, b, n: int = 300, seed: int = 0) -> tuple[float, float, float]:
    """AUC(a) - AUC(b) with a 95% loan-level paired bootstrap (ignores clustering by borrower)."""
    y, a, b = np.asarray(y, float), np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    gaps = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        if y[i].min() == y[i].max():
            continue
        gaps.append(roc_auc_score(y[i], a[i]) - roc_auc_score(y[i], b[i]))
    return roc_auc_score(y, a) - roc_auc_score(y, b), *np.percentile(gaps, [2.5, 97.5])
