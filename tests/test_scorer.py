import numpy as np
import pandas as pd

from loandefault import export, features, scorer


def fitted():
    rng = np.random.default_rng(5)
    n = 4000
    df = pd.DataFrame({
        "AppliedAmount": rng.gamma(2, 1500, n), "LoanDuration": rng.integers(6, 60, n),
        "IncomeTotal": rng.gamma(2, 600, n), "LiabilitiesTotal": rng.gamma(1, 300, n),
        "IncomeFromPrincipalEmployer": rng.gamma(2, 500, n), "IncomeFromSocialWelfare": 0.0,
        "IncomeFromPension": 0.0, "Country": rng.choice(["EE", "FI", "ES"], n),
        "NewCreditCustomer": rng.choice([True, False], n),
    })  # fmt: skip
    df.loc[::17, "IncomeTotal"] = 0.0
    df = pd.concat([df, features.derive(df)], axis=1)
    p = 1 / (1 + np.exp(-(df.loan_to_income.fillna(3).clip(0, 6) - 2 + (df.Country == "ES"))))
    y = rng.random(n) < p
    num = [
        "AppliedAmount",
        "LoanDuration",
        "IncomeTotal",
        "loan_to_income",
        "repay_proxy",
        "employer_share",
    ]
    card = features.Scorecard(num, ["Country", "NewCreditCustomer"], C=1.0).fit(df, y)
    return card, df


def test_plain_scorer_matches_the_fitted_scorecard():
    card, df = fitted()
    risk = card.predict_proba(df)
    sc = scorer.Scorer(export.spec(card, 0.0, risk))
    base = df.drop(
        columns=[
            "loan_to_income",
            "repay_proxy",
            "employer_share",
            "welfare_share",
            "pension_share",
            "liabilities_to_income",
        ]
    )
    for i in list(range(60)) + [17, 34]:
        row = {
            k: (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))
            for k, v in base.iloc[i].items()
        }
        out = sc.score(row)
        assert abs(out["risk"] - risk[i]) < 1e-6, (i, out["risk"], risk[i])
    contrib = card.contributions(df.iloc[:30])
    for i in range(30):
        row = {
            k: (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))
            for k, v in base.iloc[i].items()
        }
        _, eff = sc.effects(row)
        for name, value in eff.items():
            assert abs((value - card.reference[name]) - contrib.iloc[i][name]) < 1e-6


def test_unseen_and_missing_values_and_percentile():
    card, df = fitted()
    risk = card.predict_proba(df)
    sc = scorer.Scorer(export.spec(card, 0.2, risk))
    out = sc.score(
        {
            "AppliedAmount": None,
            "LoanDuration": 12,
            "IncomeTotal": 0,
            "Country": "ZZ",
            "NewCreditCustomer": None,
        }
    )
    assert 0 < out["risk"] < 1 and 0 <= out["percentile"] <= 1
    assert scorer.pretty("(-inf, 5.0]") == "5 or less" and scorer.pretty("(5.0, inf]") == "above 5"
    assert (
        scorer.pretty("(1000.0, 2500.5]") == "1,000 to 2,500"
        and scorer.pretty("missing") == "not given"
    )
