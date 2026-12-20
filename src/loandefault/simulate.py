"""Approval-cutoff economics over a fixed horizon, kept additive so a website can re-price it.

Profit of an approved loan over the horizon:
  repaid:    balance-months x (rate / 12 - cost of funds / 12)
  defaulted: - lgd x exposure share x amount   (interest before default is ignored)
For a set of approved loans the totals are  I - cost/12 * BM - lgd * LD,  so the four sums
(I, BM, LD and the counts) are enough to price any lgd and cost afterwards.
"""

import numpy as np
import pandas as pd


def balance_months(amount, rate_pct, months, horizon: int = 12) -> np.ndarray:
    """Sum over the first `horizon` months of the scheduled outstanding balance (annuity loan)."""
    amount, months = np.asarray(amount, float), np.asarray(months, float)
    i = np.asarray(rate_pct, float) / 1200
    total = np.zeros_like(amount)
    for k in range(horizon):
        with np.errstate(divide="ignore", invalid="ignore"):
            level = amount * ((1 + i) ** months - (1 + i) ** k) / ((1 + i) ** months - 1)
        level = np.where(i == 0, amount * (1 - k / months), level)
        total += np.where(k < months, level, 0.0)
    return total


def curve(
    frame: pd.DataFrame, risk: str, shares: np.ndarray, exposure_share: float
) -> pd.DataFrame:
    """Aggregates when the riskiest `share` of loans (by `risk`) is declined.

    `frame` needs: y (defaulted within the horizon), Amount, Interest, LoanDuration.
    """
    f = frame.assign(
        bm=balance_months(frame.Amount, frame.Interest, frame.LoanDuration),
        ld=frame.Amount * exposure_share,
    ).sort_values(risk, ascending=True, kind="stable")  # safest first
    good = f.y == 0
    f["i_part"] = np.where(good, f.bm * f.Interest / 1200, 0.0)
    f["bm_good"] = np.where(good, f.bm, 0.0)
    f["ld_def"] = np.where(good, 0.0, f.ld)
    n = len(f)
    rows = []
    for s in shares:
        kept = f.iloc[: n - round(s * n)]
        rows.append({
            "decline_share": float(s), "approved": len(kept), "defaults": int(kept.y.sum()),
            "income": float(kept.i_part.sum()), "balance_months": float(kept.bm_good.sum()),
            "loss_exposure": float(kept.ld_def.sum()),
        })  # fmt: skip
    return pd.DataFrame(rows)


def profit(curve_frame: pd.DataFrame, lgd: float, cost: float) -> pd.Series:
    c = curve_frame
    return c.income - cost / 12 * c.balance_months - lgd * c.loss_exposure
