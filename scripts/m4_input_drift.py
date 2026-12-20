"""After the locked run: three inputs became a placeholder (-1) in 2017-2018. How much did that cost?

Diagnostic only. The 2018 outcomes are used here, so nothing below can replace the frozen model;
a model without these inputs would need a fresh test.
"""

import warnings

from sklearn.metrics import roc_auc_score

from loandefault import data, features, splits

warnings.filterwarnings("ignore", category=FutureWarning)
cfg = data.config()
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
dev = splits.development(df, cfg)
test = df[df.observed & (df.year == cfg["test_year"])]
sc = cfg["scorecard"]
drop = ["UseOfLoan", "EmploymentStatus", "OccupationArea"]

L = ["# After the test: inputs that stopped carrying information", "",
     "The availability rule counted empty values only. Three inputs were never empty but became the "
     "placeholder code -1 (share of loans):", "",
     "| Input | " + " | ".join(str(y) for y in range(2014, 2019)) + " |", "|---|" + "---|" * 5]  # fmt: skip
for c in drop:
    share = (df[c].astype(str).isin(["-1", "-1.0"])).groupby(df.year).mean().loc[2014:2018]
    L.append(f"| {c} | " + " | ".join(f"{v:.0%}" for v in share) + " |")
rows = []
for label, cat in [("Frozen scorecard A (all inputs)", categorical),
                   ("Scorecard without the three placeholder inputs", [c for c in categorical if c not in drop])]:  # fmt: skip
    card = features.Scorecard(numeric, cat, sc["bins"], sc["min_share"], 0.3).fit(
        dev, dev.default_12m.astype(float)
    )
    p = card.predict_proba(test)
    rows.append((label, roc_auc_score(test.default_12m.astype(float), p)))
L += ["", "AUC on the 2018 loans (diagnostic):", "", "| Model | AUC |", "|---|---|"]
L += [f"| {label} | {auc:.3f} |" for label, auc in rows]
L += ["", f"Dropping the three inputs changes the 2018 AUC by {rows[1][1] - rows[0][1]:+.3f}, so the fall "
      "from validation (0.747) is not explained by them going blank. A model without them would be a "
      "new design chosen after seeing the outcomes, so this is not a test result.", ""]  # fmt: skip
(data.ROOT / "reports" / "04c_input_drift.md").write_text("\n".join(L), "utf-8")
print("\n".join(L))
