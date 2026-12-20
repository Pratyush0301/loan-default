"""Gradient boosting challenger and probability recalibration."""

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

EPS = 1e-6


class Boosting:
    """Histogram gradient boosting; categories become codes learned on the training rows only."""

    def __init__(self, numeric, categorical, **params):
        self.numeric, self.categorical, self.params = list(numeric), list(categorical), params

    def _matrix(self, df: pd.DataFrame) -> pd.DataFrame:
        x = {c: pd.to_numeric(df[c], errors="coerce") for c in self.numeric}
        for c in self.categorical:  # unseen categories get -1, which the model treats as missing
            x[c] = pd.Categorical(df[c].astype(object), categories=self.levels[c]).codes
        return pd.DataFrame(x, index=df.index)

    def fit(self, df: pd.DataFrame, y) -> "Boosting":
        self.levels = {c: sorted(df[c].dropna().astype(str).unique()) for c in self.categorical}
        for c in self.categorical:
            df = df.assign(**{c: df[c].astype(object).where(df[c].isna(), df[c].astype(str))})
        x = self._matrix(df)
        flags = [c in self.categorical for c in x.columns]
        self.model = HistGradientBoostingClassifier(
            categorical_features=flags, random_state=0, **self.params
        ).fit(x, np.asarray(y, float))
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        for c in self.categorical:
            df = df.assign(**{c: df[c].astype(object).where(df[c].isna(), df[c].astype(str))})
        return self.model.predict_proba(self._matrix(df))[:, 1]


def _clip(p):
    return np.clip(np.asarray(p, float), EPS, 1 - EPS)


class Platt:
    """Logistic recalibration: new risk = expit(a * logit(p) + b), fitted on later loans."""

    def fit(self, p, y) -> "Platt":
        self.model = LogisticRegression(C=1e6, max_iter=1000).fit(
            logit(_clip(p)).reshape(-1, 1), np.asarray(y, float)
        )
        return self

    def predict(self, p) -> np.ndarray:
        return self.model.predict_proba(logit(_clip(p)).reshape(-1, 1))[:, 1]


class LevelShift:
    """Move every risk up or down on the logit scale so the average matches a reference rate."""

    def fit(self, p, y) -> "LevelShift":
        p, target = _clip(p), float(np.mean(y))
        self.delta = brentq(lambda d: expit(logit(p) + d).mean() - target, -10, 10)
        return self

    def predict(self, p) -> np.ndarray:
        return expit(logit(_clip(p)) + self.delta)
