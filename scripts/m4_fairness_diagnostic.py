"""After the locked run: which inputs make Finnish women score riskier than Finnish men?

A diagnostic on the frozen scorecard (same fit as the test); it changes nothing.
"""

import warnings

from loandefault import data, features, reasons, splits

warnings.filterwarnings("ignore", category=FutureWarning)
cfg = data.config()
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
dev = splits.development(df, cfg)
sc = cfg["scorecard"]
card = features.Scorecard(numeric, categorical, sc["bins"], sc["min_share"], 0.3)
card.fit(dev, dev.default_12m.astype(float))
test = df[
    df.observed & (df.year == cfg["test_year"]) & (df.Country == "FI") & df.Gender.isin([0, 1])
]
c = card.contributions(test)
men, women = c[test.Gender == 0].mean(), c[test.Gender == 1].mean()
diff = (women - men).sort_values(ascending=False)
L = ["# After the test: why Finnish women score riskier than Finnish men", "",
     f"Finland, {cfg['test_year']} loans: {int((test.Gender == 0).sum()):,} men (code 0), {int((test.Gender == 1).sum()):,} women (code 1).",
     "Default rates were almost equal (49.7% and 49.4%), yet 63% of women and 33% of men would be declined.", "",
     "Average push on the log-odds of default, women minus men, by input (largest first):", "",
     "| Input | Women minus men | Men's average | Women's average |", "|---|---|---|---|"]  # fmt: skip
for k in list(diff.index[:6]) + list(diff.index[-2:]):
    L.append(f"| {reasons.LABELS.get(k, k)} | {diff[k]:+.2f} | {men[k]:+.2f} | {women[k]:+.2f} |")
L += ["", "Typical values (medians):", "", "| Field | Men | Women |", "|---|---|---|"]
for k in [
    "IncomeTotal",
    "LiabilitiesTotal",
    "AppliedAmount",
    "FreeCash",
    "DebtToIncome",
    "NoOfPreviousLoansBeforeLoan",
    "liabilities_to_income",
]:
    L.append(
        f"| {reasons.LABELS.get(k, k)} | {test[test.Gender == 0][k].median():,.2f} | {test[test.Gender == 1][k].median():,.2f} |"
    )
cats = ["EmploymentStatus", "OccupationArea", "UseOfLoan", "NewCreditCustomer"]
L += ["", "Most common categories among women vs men:", ""]
for k in cats:
    a = test[test.Gender == 0][k].value_counts(normalize=True).head(3)
    b = test[test.Gender == 1][k].value_counts(normalize=True).head(3)
    L.append(
        f"- {reasons.LABELS.get(k, k)}: men "
        + ", ".join(f"{i} ({v:.0%})" for i, v in a.items())
        + "; women "
        + ", ".join(f"{i} ({v:.0%})" for i, v in b.items())
    )
(data.ROOT / "reports" / "04b_fairness_diagnostic.md").write_text("\n".join(L) + "\n", "utf-8")
print("\n".join(L))
