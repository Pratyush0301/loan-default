"""Turn a fitted Scorecard into the plain-data spec that `scorer.Scorer` reads."""

import numpy as np
import pandas as pd

from loandefault.reasons import LABELS


def spec(card, shift: float, risk_2018) -> dict:
    d = card.to_dict()
    numeric = {}
    for c, edges in card.edges.items():
        labels = [str(x) for x in pd.cut([], edges, include_lowest=True).categories]
        numeric[c] = {"edges": d["edges"][c], "labels": labels}
    return {
        "numeric": numeric,
        "categorical": d["levels"],
        "coef": d["coef"],
        "reference": d["reference"],
        "intercept": d["intercept"],
        "shift": float(shift),
        "percentiles": [float(v) for v in np.quantile(risk_2018, np.linspace(0, 1, 201))],
        "names": LABELS,
    }
