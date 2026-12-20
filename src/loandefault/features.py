"""Inputs for the models: derived ratios, an availability rule and a scorecard-style model."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from loandefault import data

RATING = {"AA": 0, "A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "HR": 7}


def derive(df: pd.DataFrame) -> pd.DataFrame:
    """Ratios against total income; income that is zero or missing gives a missing ratio."""
    income = df.IncomeTotal.where(df.IncomeTotal > 0)
    months = df.LoanDuration.where(df.LoanDuration > 0)
    out = pd.DataFrame(index=df.index)
    out["loan_to_income"] = df.AppliedAmount / income
    out["repay_proxy"] = df.AppliedAmount / months / income
    out["liabilities_to_income"] = df.LiabilitiesTotal / income
    out["employer_share"] = df.IncomeFromPrincipalEmployer / income
    out["welfare_share"] = df.IncomeFromSocialWelfare / income
    out["pension_share"] = df.IncomeFromPension / income
    return out.replace([np.inf, -np.inf], np.nan)


def missing_by_year(df: pd.DataFrame, fields: list[str], first: int, last: int) -> pd.DataFrame:
    return df[fields].isna().groupby(df.year).mean().loc[first:last]


def usable(missing: pd.DataFrame, max_missing: float) -> list[str]:
    """Fields filled in (at most `max_missing` empty) in every year of the table."""
    return [c for c in missing if missing[c].max() <= max_missing]


class Scorecard:
    """Logistic regression on binned numbers and grouped categories (points per band).

    Bins and category groups are learned on the training rows only; missing is its own band.
    """

    def __init__(self, numeric, categorical, bins=8, min_share=0.01, C=0.1):
        self.numeric, self.categorical = list(numeric), list(categorical)
        self.bins, self.min_share, self.C = bins, min_share, C

    def _bands(self, df: pd.DataFrame) -> pd.DataFrame:
        cols = {}
        for c in self.numeric:
            x = pd.to_numeric(df[c], errors="coerce")
            band = pd.cut(x, self.edges[c], include_lowest=True).astype(object)
            cols[c] = band.where(x.notna(), "missing").astype(str)
        for c in self.categorical:
            v = df[c].astype(object).where(df[c].notna(), "missing").astype(str)
            cols[c] = v.where(v.isin(self.levels[c]), "other")
        return pd.DataFrame(cols, index=df.index)

    def _design(self, df: pd.DataFrame) -> pd.DataFrame:
        dummies = pd.get_dummies(self._bands(df), prefix_sep="=").astype(np.float32)
        return (
            dummies if self.columns is None else dummies.reindex(columns=self.columns, fill_value=0)
        )

    def fit(self, df: pd.DataFrame, y) -> "Scorecard":
        self.edges, self.levels, self.columns = {}, {}, None
        grid = np.linspace(0, 1, self.bins + 1)[1:-1]
        for c in self.numeric:
            x = pd.to_numeric(df[c], errors="coerce").dropna()
            self.edges[c] = [-np.inf, *np.unique(x.quantile(grid)), np.inf]
        for c in self.categorical:
            share = df[c].astype(object).fillna("missing").astype(str).value_counts(normalize=True)
            self.levels[c] = set(share[share >= self.min_share].index) | {"missing"}
        design = self._design(df)
        self.columns = design.columns
        self.model = LogisticRegression(C=self.C, max_iter=3000).fit(design, np.asarray(y, float))
        self.coef = pd.Series(self.model.coef_[0], index=design.columns)
        # Average effect of each input over the training loans: the reference "typical applicant".
        self.reference = {
            c: float(self._effects(df)[c].mean()) for c in self.numeric + self.categorical
        }
        return self

    def _effects(self, df: pd.DataFrame) -> pd.DataFrame:
        bands = self._bands(df)
        return pd.DataFrame(
            {c: [self.coef.get(f"{c}={b}", 0.0) for b in bands[c]] for c in bands}, index=df.index
        )

    def contributions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Each input's push on the log-odds of default relative to the typical applicant.

        Exact: baseline + sum of contributions = log-odds of `predict_proba` (before any shift).
        """
        effects = self._effects(df)
        return effects - pd.Series(self.reference)

    @property
    def baseline(self) -> float:
        return float(self.model.intercept_[0] + sum(self.reference.values()))

    def bands(self, df: pd.DataFrame) -> pd.DataFrame:
        return self._bands(df)

    def to_dict(self) -> dict:
        """Plain-data copy of the fitted scorecard (None marks an open end of a number band)."""
        cut = lambda e: [None if np.isinf(v) else float(v) for v in e]
        return {
            "numeric": self.numeric,
            "categorical": self.categorical,
            "edges": {c: cut(e) for c, e in self.edges.items()},
            "levels": {c: sorted(v) for c, v in self.levels.items()},
            "intercept": float(self.model.intercept_[0]),
            "coef": {k: float(v) for k, v in self.coef.items()},
            "reference": self.reference,
        }

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        return self.model.predict_proba(self._design(df))[:, 1]


def table(cfg: dict) -> pd.DataFrame:
    """The processed loan table with derived ratios attached."""
    df = pd.read_csv(
        data.ROOT / "data" / "processed" / "loans.csv",
        parse_dates=["issue_date", "default_date"],
        low_memory=False,
        dtype={"default_12m": "boolean"},
    )
    df["observed"] = df.observed.astype(bool)
    return pd.concat([df, derive(df)], axis=1)


def inputs(df: pd.DataFrame, cfg: dict):
    """Numeric and categorical inputs that pass the availability rule, plus the missing table."""
    cand = cfg["candidates"]
    fields = cand["numeric"] + cand["categorical"] + cand["derived"]
    first, last = cfg["availability"]["years"]
    miss = missing_by_year(df, fields, first, last)
    ok = set(usable(miss, cfg["availability"]["max_missing"]))
    numeric = [c for c in cand["numeric"] + cand["derived"] if c in ok]
    categorical = [c for c in cand["categorical"] if c in ok]
    return numeric, categorical, miss, fields
