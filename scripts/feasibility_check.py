"""Feasibility check on the raw Bondora file: structure, outcome rates, a quick baseline.

Not the project's model: a first look, trained on earlier loans and scored on later ones.
"""

import sys

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_csv(sys.argv[1], low_memory=False, parse_dates=["LoanDate", "DefaultDate"])
print(
    "rows",
    len(df),
    "| unique LoanId",
    df.LoanId.nunique(),
    "| snapshot",
    df.ReportAsOfEOD.unique()[:3],
)
dup = df[df.LoanId.duplicated(keep=False)]
print(
    "duplicated ids:",
    dup.LoanId.nunique(),
    "| identical rows among them:",
    int(dup.duplicated().sum()),
)
df = df.drop_duplicates("LoanId")
df["year"] = df.LoanDate.dt.year
df["default"] = df.DefaultDate.notna()
df["months_to_default"] = (df.DefaultDate - df.LoanDate).dt.days / 30.4
cutoff = pd.Timestamp("2020-01-27")
df["mature12"] = df.LoanDate <= cutoff - pd.DateOffset(months=12)
df["d12"] = df.default & (df.months_to_default <= 12)
print("\nstatus x default:\n", pd.crosstab(df.Status, df.default))
print("\nby origination year (loans, ever-defaulted %, default within 12m %):")
print(
    df.groupby("year")
    .agg(n=("LoanId", "size"), ever=("default", "mean"), d12=("d12", "mean"))
    .round(3)
    .T.to_string()
)
print(
    "\nmonths to default among defaults:",
    df.months_to_default.dropna().describe().round(1).to_dict(),
)
d = df[df.default]
print(
    "\nrecovery among defaulted: n",
    len(d),
    "| principal recovery / amount, median",
    round(float((d.PrincipalRecovery / d.Amount).median()), 3),
    "| EAD1 present",
    round(float(d.EAD1.notna().mean()), 2),
    "| defaults with stage:",
    d.RecoveryStage.value_counts(dropna=False).to_dict(),
)
print("\nmissing share of candidate fields:")
num = [
    "Age",
    "AppliedAmount",
    "Amount",
    "Interest",
    "LoanDuration",
    "MonthlyPayment",
    "IncomeTotal",
    "ExistingLiabilities",
    "LiabilitiesTotal",
    "DebtToIncome",
    "FreeCash",
    "NoOfPreviousLoansBeforeLoan",
    "AmountOfPreviousLoansBeforeLoan",
    "PreviousRepaymentsBeforeLoan",
]
cat = [
    "Country",
    "NewCreditCustomer",
    "VerificationType",
    "UseOfLoan",
    "Education",
    "MaritalStatus",
    "EmploymentStatus",
    "EmploymentDurationCurrentEmployer",
    "OccupationArea",
    "HomeOwnershipType",
]
print(df[num + cat + ["Rating"]].isna().mean().round(2)[lambda s: s > 0].to_dict())

m = df[df.mature12 & (df.year >= 2013)].copy()
train, test = m[m.year <= 2016], m[m.year >= 2017]
print(
    f"\nbaseline: train 2013-16 n={len(train)} rate={train.d12.mean():.3f}; test 2017-18+ n={len(test)} rate={test.d12.mean():.3f}"
)


def encode(frame):
    x = frame[num].copy()
    for c in cat:
        x[c] = (
            frame[c].astype("category").cat.codes
            if c != "NewCreditCustomer"
            else frame[c].astype(float)
        )
    return x


codes = {c: pd.Categorical(m[c]).categories for c in cat}


def design(frame):
    x = frame[num].copy()
    for c in cat:
        x[c] = pd.Categorical(frame[c], categories=codes[c]).codes
    return x


xtr, xte = design(train), design(test)
gb = HistGradientBoostingClassifier(
    max_iter=300,
    learning_rate=0.05,
    categorical_features=[xtr.columns.get_loc(c) for c in cat],
    random_state=0,
)
gb.fit(xtr, train.d12)
print(
    "AUC gradient boosting (application fields):",
    round(roc_auc_score(test.d12, gb.predict_proba(xte)[:, 1]), 3),
)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
lr.fit(xtr[num].fillna(xtr[num].median()), train.d12)
print(
    "AUC logistic (numeric only):",
    round(roc_auc_score(test.d12, lr.predict_proba(xte[num].fillna(xtr[num].median()))[:, 1]), 3),
)
order = {"AA": 0, "A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "HR": 7}
r = test.Rating.map(order)
print(
    "AUC Bondora's own rating:",
    round(roc_auc_score(test.d12[r.notna()], r.dropna()), 3),
    "| n rated",
    int(r.notna().sum()),
)
print(
    "AUC interest rate alone:",
    round(roc_auc_score(test.d12[test.Interest.notna()], test.Interest.dropna()), 3),
)
print(
    "by test year AUC (gb):",
    {
        int(y): round(roc_auc_score(g.d12, gb.predict_proba(design(g))[:, 1]), 3)
        for y, g in test.groupby("year")
        if g.d12.nunique() > 1
    },
)
