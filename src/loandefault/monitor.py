"""Label-free drift checks: how far are new loans from the loans the model learned from?"""

import numpy as np
import pandas as pd


def psi(expected: pd.Series, actual: pd.Series, floor: float = 1e-4) -> float:
    """Population stability index between two sets of category labels (0 = identical)."""
    e = expected.value_counts(normalize=True)
    a = actual.value_counts(normalize=True)
    keys = e.index.union(a.index)
    e, a = (
        e.reindex(keys, fill_value=0).clip(lower=floor),
        a.reindex(keys, fill_value=0).clip(lower=floor),
    )
    return float(((a - e) * np.log(a / e)).sum())


def input_psi(card, reference: pd.DataFrame, new: pd.DataFrame) -> pd.Series:
    """PSI of each scorecard input, using the bands learned on the training loans."""
    ref, cur = card.bands(reference), card.bands(new)
    return pd.Series({c: psi(ref[c], cur[c]) for c in ref})


def score_psi(reference_scores, new_scores, bins: int = 10) -> float:
    edges = np.unique(np.quantile(reference_scores, np.linspace(0, 1, bins + 1)[1:-1]))
    cut = lambda s: pd.Series(np.searchsorted(edges, np.asarray(s), side="right"))
    return psi(cut(reference_scores), cut(new_scores))


def placeholder_share(series: pd.Series) -> float:
    return float(series.astype(str).isin(["-1", "-1.0"]).mean())


def top_share(series: pd.Series) -> float:
    return float(series.astype(str).value_counts(normalize=True, dropna=False).iloc[0])


def flags(new: pd.DataFrame, fields, placeholder: float, constant: float) -> list[str]:
    """Inputs that are mostly a placeholder code or almost constant in the new loans."""
    out = []
    for c in fields:
        if placeholder_share(new[c]) >= placeholder:
            out.append(f"{c}: placeholder")
        elif top_share(new[c]) >= constant:
            out.append(f"{c}: constant")
    return out


def status(value: float, moderate: float, significant: float) -> str:
    return "significant" if value > significant else "moderate" if value > moderate else "stable"
