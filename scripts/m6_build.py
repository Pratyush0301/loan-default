"""Milestone 6: build the aggregates and scorer the website serves (no loan rows).

Writes data/serving/site.json and data/serving/scorer.json.
"""

import json
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from loandefault import data, export, features, metrics, splits
from loandefault.reasons import LABELS

warnings.filterwarnings("ignore", category=FutureWarning)
cfg = data.config()
serve = data.ROOT / "data" / "serving"
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
dev = splits.development(df, cfg)
sc = cfg["scorecard"]
card = features.Scorecard(numeric, categorical, sc["bins"], sc["min_share"], 0.3)
card.fit(dev, dev.default_12m.astype(float))
saved = json.loads((data.ROOT / "data" / "processed" / "scorecard_final.json").read_text("utf-8"))
test = pd.read_csv(
    data.ROOT / "data" / "processed" / "test_predictions.csv", parse_dates=["issue_date"]
)
business = json.loads((serve / "business.json").read_text("utf-8"))
thr = saved["threshold"]

(serve / "scorer.json").write_text(
    json.dumps(export.spec(card, saved["shift"], test.p.to_numpy())), "utf-8"
)


def r(x, n=4):
    return None if pd.isna(x) else round(float(x), n)


# ---- overview: portfolio by year and quarter (aggregates of 25+ loans) ----
obs = df[df.observed]
years = []
for y, g in df[df.year.between(2014, 2019)].groupby("year"):
    o = g[g.observed]
    years.append({"year": int(y), "loans": len(g), "default_12m": r(o.default_12m.astype(float).mean()) if len(o) else None,
                  "mean_amount": r(g.AppliedAmount.mean(), 0), "mean_rate": r(g.Interest.mean(), 1),
                  "countries": {c: int(n) for c, n in g.Country.value_counts().items()}})  # fmt: skip
quarters = []
for q, g in df[df.year.between(2014, 2019)].groupby(df.issue_date.dt.to_period("Q")):
    o = g[g.observed]
    quarters.append(
        {
            "quarter": str(q),
            "loans": len(g),
            "default_12m": r(o.default_12m.astype(float).mean()) if len(o) > 200 else None,
        }
    )
by_country = []
for (y, c), g in obs[obs.year.between(2014, 2018)].groupby(["year", "Country"]):
    if len(g) >= 100:
        by_country.append(
            {
                "year": int(y),
                "country": c,
                "loans": len(g),
                "default_12m": r(g.default_12m.astype(float).mean()),
            }
        )

# ---- track record on the locked 2018 test ----
y = test.y
rows = []
for label, col in [
    ("Frozen scorecard", "p"),
    ("Boosting challenger", "p_boost"),
    ("Lender's probability of default", "lender_pd"),
]:
    m = test[col].notna()
    s = metrics.summary(y[m], test[col][m])
    rows.append(
        {
            "name": label,
            "auc": r(s["auc"], 3),
            "log_loss": r(s["log_loss"], 3),
            "mean_predicted": r(s["mean_p"]),
            "actual": r(s["rate"]),
        }
    )
for label, col in [("Lender's rating", "rating"), ("Lender's interest rate", "interest")]:
    m = test[col].notna()
    rows.append(
        {
            "name": label,
            "auc": r(roc_auc_score(y[m], test[col][m]), 3),
            "log_loss": None,
            "mean_predicted": None,
            "actual": None,
        }
    )
gaps = []
for label, other in [("rating", "rating"), ("lender_pd", "lender_pd"), ("interest", "interest")]:
    m = test[other].notna()
    g = metrics.auc_gap(y[m], test.p[m], test[other][m])
    gaps.append({"against": label, "gap": r(g[0], 3), "low": r(g[1], 3), "high": r(g[2], 3)})
tenth = test.assign(t=pd.qcut(test.p.rank(method="first"), 10, labels=range(1, 11)))
tenths = [
    {"tenth": int(t), "loans": len(d), "predicted": r(d.p.mean()), "actual": r(d.y.mean())}
    for t, d in tenth.groupby("t", observed=True)
]
quarterly = [{"quarter": str(q), "loans": len(d), "predicted": r(d.p.mean()), "actual": r(d.y.mean()), "auc": r(roc_auc_score(d.y, d.p), 3)}
             for q, d in test.groupby(test.issue_date.dt.to_period("Q"))]  # fmt: skip


def group_table(by):
    f = test.assign(g=by, declined=test.p >= thr)
    out = []
    for g, d in f.groupby("g"):
        non = d[d.y == 0]
        if len(d) >= 500:
            out.append({"group": str(g), "loans": len(d), "default_rate": r(d.y.mean()), "declined": r(d.declined.mean()),
                        "false_decline": r(non.declined.mean())})  # fmt: skip
    return out


age = pd.cut(
    test.Age, [0, 24, 34, 44, 54, 120], labels=["under 25", "25-34", "35-44", "45-54", "55+"]
).astype(str)
fi = test[(test.Country == "FI") & test.Gender.isin([0.0, 1.0])]
fi_gender = group_table(
    fi.Gender.map({0.0: "men", 1.0: "women"}).reindex(test.index).fillna("other")
)
fi_f = fi.assign(g=fi.Gender.map({0.0: "men", 1.0: "women"}), declined=fi.p >= thr)
fi_gender = [{"group": g, "loans": len(d), "default_rate": r(d.y.mean()), "declined": r(d.declined.mean()),
              "false_decline": r(d[d.y == 0].declined.mean())} for g, d in fi_f.groupby("g")]  # fmt: skip
track = {"headline": rows, "gaps": gaps, "tenths": tenths, "quarters": quarterly, "loans": len(test), "actual": r(y.mean()),
         "threshold": r(thr), "fairness": {"country": group_table(test.Country), "age": group_table(age), "finland_by_gender": fi_gender}}  # fmt: skip

# ---- scorer form ----
COUNTRY = {"EE": "Estonia", "FI": "Finland", "ES": "Spain", "SK": "Slovakia"}
NUM = {
    "AppliedAmount": ("Loan", "Requested amount (EUR)"), "LoanDuration": ("Loan", "Loan term (months)"),
    "IncomeTotal": ("Income and debts", "Total monthly income (EUR)"),
    "IncomeFromPrincipalEmployer": ("Income and debts", "of which from an employer (EUR)"),
    "IncomeFromSocialWelfare": ("Income and debts", "of which social welfare (EUR)"),
    "IncomeFromPension": ("Income and debts", "of which pension (EUR)"),
    "ExistingLiabilities": ("Income and debts", "Number of existing liabilities"),
    "LiabilitiesTotal": ("Income and debts", "Total liabilities (EUR)"),
    "RefinanceLiabilities": ("Income and debts", "Liabilities to refinance (number)"),
    "DebtToIncome": ("Income and debts", "Debt-to-income ratio (%)"), "FreeCash": ("Income and debts", "Free cash after expenses (EUR)"),
    "NoOfPreviousLoansBeforeLoan": ("History with the lender", "Earlier loans (number)"),
    "AmountOfPreviousLoansBeforeLoan": ("History with the lender", "Earlier loans (EUR)"),
    "PreviousEarlyRepaymentsCountBeforeLoan": ("History with the lender", "Earlier loans repaid early (number)"),
}  # fmt: skip
CAT_GROUP = "About the borrower"
form = []
for key, (group, label) in NUM.items():
    col = pd.to_numeric(dev[key], errors="coerce")
    form.append({"key": key, "group": group, "label": label, "type": "number", "default": r(col.median(), 2),
                 "min": 0 if key != "FreeCash" else r(col.min(), 0), "max": r(col.max(), 0)})  # fmt: skip
for key in [c for c in categorical]:
    levels = sorted(
        (v for v in card.levels[key] if v != "missing"),
        key=lambda v: (
            not v.lstrip("-").replace(".", "").isdigit(),
            float(v) if v.lstrip("-").replace(".", "").isdigit() else 0,
            v,
        ),
    )
    shown = {"Country": COUNTRY, "NewCreditCustomer": {"True": "Yes", "False": "No"}}.get(key, {})
    default = dev[key].astype(str).mode().iloc[0]
    form.append({"key": key, "group": CAT_GROUP, "label": LABELS.get(key, key), "type": "choice",
                 "options": [{"value": v, "label": shown.get(v, v if not v.lstrip("-").replace(".", "").isdigit() else f"code {float(v):g}")} for v in levels],
                 "default": default if default in levels else levels[0]})  # fmt: skip
assert {f["key"] for f in form} == set(NUM) | set(categorical), "form and model inputs differ"

site = {
    "meta": {
        "data_through": "2020-01-27",
        "trained": "2014-2017",
        "tested": "2018",
        "defined": "default within 12 months of issue",
        "loans_in_file": len(df),
        "training_loans": len(dev),
    },
    "overview": {"years": years, "quarters": quarters, "by_country": by_country},
    "track": track,
    "simulator": {
        "assumptions": business["assumptions"],
        "applicants": business["applicants"],
        "defaults": business["defaults"],
        "curves": business["curves"],
    },
    "monitoring": business["monitoring"],
    "form": form,
}


def clean(x):
    """JSON has no NaN: missing numbers become null."""
    if isinstance(x, float) and not np.isfinite(x):
        return None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


site = clean(site)
(serve / "site.json").write_text(json.dumps(site, allow_nan=False), "utf-8")
print(
    f"site.json {len(json.dumps(site)) / 1e3:.0f} kB; scorer.json {(serve / 'scorer.json').stat().st_size / 1e3:.0f} kB; form fields {len(form)}"
)
