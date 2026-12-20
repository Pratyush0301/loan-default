import numpy as np
import pandas as pd

from loandefault import data, features, metrics, splits


def test_every_application_field_is_a_candidate_or_excluded():
    cfg = data.config()
    app = set(cfg["groups"]["application"])
    cand = set(cfg["candidates"]["numeric"]) | set(cfg["candidates"]["categorical"])
    excluded = set(cfg["excluded_by_judgement"])
    assert app == cand | excluded and not cand & excluded


def test_derived_ratios_handle_zero_income():
    df = pd.DataFrame({
        "IncomeTotal": [1000.0, 0.0], "AppliedAmount": [2000.0, 500.0], "LoanDuration": [10, 10],
        "LiabilitiesTotal": [100.0, 0.0], "IncomeFromPrincipalEmployer": [800.0, 0.0],
        "IncomeFromSocialWelfare": [0.0, 0.0], "IncomeFromPension": [200.0, 0.0],
    })  # fmt: skip
    out = features.derive(df)
    assert out.loan_to_income.tolist()[0] == 2.0 and np.isnan(out.loan_to_income[1])
    assert out.repay_proxy[0] == 0.2 and out.pension_share[0] == 0.2


def test_availability_rule():
    df = pd.DataFrame({"year": [2014, 2014, 2015, 2015], "a": [1, 1, 1, np.nan], "b": [1, 1, 1, 1]})
    miss = features.missing_by_year(df, ["a", "b"], 2014, 2015)
    assert features.usable(miss, 0.05) == ["b"] and features.usable(miss, 0.6) == ["a", "b"]


def test_scorecard_learns_and_handles_unseen_and_missing():
    rng = np.random.default_rng(0)
    n = 4000
    x = rng.normal(size=n)
    df = pd.DataFrame({"x": x, "c": rng.choice(["a", "b", "c"], n)})
    y = rng.random(n) < 1 / (1 + np.exp(-(2 * x - 0.5)))
    card = features.Scorecard(["x"], ["c"], C=1.0).fit(df, y)
    new = pd.DataFrame({"x": [np.nan, 3.0, -3.0], "c": ["zzz", None, "a"]})
    p = card.predict_proba(new)
    assert ((p >= 0) & (p <= 1)).all() and p[1] > p[2]
    assert metrics.summary(y, card.predict_proba(df))["auc"] > 0.8


def test_metrics_on_known_cases():
    y = np.array([0, 0, 1, 1])
    assert metrics.ece(y, np.array([0.0, 0.0, 1.0, 1.0]), bins=2) == 0
    gap, lo, hi = metrics.auc_gap(
        y, np.array([0.1, 0.2, 0.8, 0.9]), np.array([0.5, 0.5, 0.5, 0.5]), n=50
    )
    assert gap == 0.5 and lo <= hi


def test_development_never_includes_the_test_year():
    cfg = data.config()
    df = pd.DataFrame({"year": [2013, 2014, 2017, 2018, 2019], "observed": True})
    assert splits.development(df, cfg).year.tolist() == [2014, 2017]
    try:
        splits.development(df, cfg | {"dev_years": [2014, 2018]})
    except ValueError:
        return
    raise AssertionError("test year was reachable")


def test_boosting_learns_and_handles_unseen_categories():
    from loandefault import models

    rng = np.random.default_rng(1)
    n = 3000
    df = pd.DataFrame({"x": rng.normal(size=n), "c": rng.choice(["a", "b"], n)})
    y = rng.random(n) < 1 / (1 + np.exp(-(1.5 * df.x + (df.c == "a"))))
    model = models.Boosting(["x"], ["c"], max_iter=60, learning_rate=0.1).fit(df, y)
    assert metrics.summary(y, model.predict_proba(df))["auc"] > 0.75
    p = model.predict_proba(pd.DataFrame({"x": [0.0, np.nan], "c": ["zzz", None]}))
    assert ((p > 0) & (p < 1)).all()


def test_recalibration_fixes_a_level_error():
    from loandefault import models

    rng = np.random.default_rng(2)
    p = rng.uniform(0.05, 0.5, 5000)
    y = rng.random(5000) < np.clip(p + 0.15, 0, 1)  # true risk is higher than predicted
    for method in (models.Platt(), models.LevelShift()):
        fixed = method.fit(p, y).predict(p)
        assert abs(fixed.mean() - y.mean()) < 0.01


def test_contributions_add_up_to_the_log_odds():
    rng = np.random.default_rng(3)
    n = 3000
    df = pd.DataFrame({"x": rng.normal(size=n), "c": rng.choice(["a", "b", "c"], n)})
    y = rng.random(n) < 1 / (1 + np.exp(-(1.2 * df.x + (df.c == "a"))))
    card = features.Scorecard(["x"], ["c"], C=1.0).fit(df, y)
    new = df.head(50)
    logit = np.log(card.predict_proba(new) / (1 - card.predict_proba(new)))
    total = card.baseline + card.contributions(new).sum(axis=1)
    assert np.allclose(logit, total, atol=1e-6)
    assert abs(card.contributions(df).mean().sum()) < 1e-6
    assert set(card.to_dict()) >= {"edges", "levels", "coef", "intercept", "reference"}


def test_top_reasons_name_only_risk_raising_inputs():
    from loandefault import reasons

    rng = np.random.default_rng(4)
    n = 3000
    df = pd.DataFrame({"AppliedAmount": rng.normal(size=n), "Country": rng.choice(["EE", "FI"], n)})
    y = rng.random(n) < 1 / (1 + np.exp(-(1.5 * df.AppliedAmount + (df.Country == "FI"))))
    card = features.Scorecard(["AppliedAmount"], ["Country"], C=1.0).fit(df, y)
    risky = pd.DataFrame({"AppliedAmount": [3.0], "Country": ["FI"]})
    out = reasons.top_reasons(card, risky, k=3)[0]
    assert out and out[0]["input"] == "Requested amount" and all(r["effect"] > 0 for r in out)
