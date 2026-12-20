"""Milestone 1: build the clean loan table and write reports/01_data.md."""

import pandas as pd

from loandefault import data

cfg = data.config()
raw = data.load(cfg, None)
groups = data.classify(raw.columns, cfg)
df = data.build(raw, cfg)
snapshot = df.attrs["snapshot"]
out = data.ROOT / "data" / "processed"
out.mkdir(parents=True, exist_ok=True)
df.to_csv(out / "loans.csv", index=False)

L = [f"# Milestone 1: the data (Bondora, snapshot {snapshot:%Y-%m-%d})", ""]
L += [f"{len(raw):,} rows, {raw[cfg['id']].nunique():,} unique loans, {raw.shape[1]} columns. "
      f"Issued {df.issue_date.min():%Y-%m-%d} to {df.issue_date.max():%Y-%m-%d}.", ""]  # fmt: skip
L += [
    "Countries: " + ", ".join(f"{k} {v:,}" for k, v in df.Country.value_counts().items()) + ".",
    "",
]

L += ["## Column groups", "", "| Group | Columns | Use |", "|---|---|---|"]
use = {"application": "model inputs (Milestone 2 chooses)", "protected": "fairness checks",
       "lender_model": "benchmarks only", "loss": "loss given default only (Milestone 4)",
       "not_at_decision": "excluded: investor funding, after the approval decision",
       "after_issue": "excluded: happened after issue", "identifiers_dropped": "dropped, not stored",
       "id": "key", "snapshot": "date of the file", "issue_date": "date", "outcome": "target date"}  # fmt: skip
counts = pd.Series(groups).value_counts()
for g, n in counts.items():
    L.append(f"| {g} | {n} | {use[g]} |")

L += ["", "## Loans usable for the 12-month target", "",
      "| Issue year | Loans | Observed 12 months | Defaulted within 12m | Ever defaulted |", "|---|---|---|---|---|"]  # fmt: skip
for y, g in df.groupby("year"):
    obs = g[g.observed]
    rate = f"{obs.default_12m.astype(float).mean():.1%}" if len(obs) else "-"
    L.append(f"| {y} | {len(g):,} | {len(obs):,} | {rate} | {g.default_date.notna().mean():.1%} |")
used = df[df.observed & (df.year >= cfg["train_from_year"])]
L += ["", f"From {cfg['train_from_year']} with a full window: **{len(used):,} loans**, "
      f"{used.default_12m.astype(float).mean():.1%} defaulted within {cfg['window_months']} months. "
      "Earlier loans are kept as history only (a different Bondora platform, few loans).", ""]  # fmt: skip

L += ["## What 'default' means in this file", ""]
d = raw[raw[cfg["default_date"]].notna() & raw.DebtOccuredOn.notna()]
gap = (d[cfg["default_date"]] - pd.to_datetime(d.DebtOccuredOn)).dt.days
L += [f"- For {len(d):,} defaulted loans with a recorded start of arrears, default was dated "
      f"{gap.quantile(.25):.0f} / {gap.median():.0f} / {gap.quantile(.75):.0f} days "
      "(25th / median / 75th percentile) after the arrears began.", ""]  # fmt: skip
ct = pd.crosstab(raw.WorseLateCategory.fillna("never late"), raw[cfg["default_date"]].notna())
order = [
    "never late",
    "1-7",
    "8-15",
    "16-30",
    "31-60",
    "61-90",
    "91-120",
    "121-150",
    "151-180",
    "180+",
]
ct = ct.reindex([o for o in order if o in ct.index])
L += ["Worst lateness reached against whether a default date exists:", "",
      "| Worst lateness (days) | No default date | Default date |", "|---|---|---|"]  # fmt: skip
for k, r in ct.iterrows():
    L.append(f"| {k} | {r.get(False, 0):,} | {r.get(True, 0):,} |")
st = pd.crosstab(raw.Status, raw[cfg["default_date"]].notna())
L += ["", f"Loans with a default date but status Current: {st.loc['Current', True]:,}; Repaid: "
      f"{st.loc['Repaid', True]:,} (arrears that were later cleared or settled).", "",
      "A definition is **inferred, not documented**: the file has no data dictionary. The table "
      "shows what the default date separates; it is reported so the target can be judged, not "
      "assumed.", ""]  # fmt: skip

L += ["## Quality checks (counted, nothing removed)", "", "| Check | Loans |", "|---|---|"]
for k, v in data.quality(df, snapshot).items():
    L.append(f"| {k} | {v:,} |")

L += ["", "## Missing values by issue year (model-input fields missing over 5% in some year)", ""]
fields = [c for c, g in groups.items() if g in ("application", "lender_model")]
miss = df[fields].isna().groupby(df.year).mean().loc[cfg["train_from_year"] :]
miss = miss.loc[:, (miss > 0.05).any()]
L += ["| Field | " + " | ".join(str(y) for y in miss.index) + " |",
      "|---|" + "---|" * len(miss)]  # fmt: skip
for c in miss:
    L.append(f"| {c} | " + " | ".join(f"{v:.0%}" for v in miss[c]) + " |")

L += ["", "## Privacy", "", "Identifier-like columns (" + ", ".join(cfg["groups"]["identifiers_dropped"])
      + ") are not written to the processed file. The processed file stays under `data/` (not in git).", ""]  # fmt: skip
(data.ROOT / "reports" / "01_data.md").write_text("\n".join(L), "utf-8")
print("\n".join(L))

cols = ["# Columns by group", "", "Generated from `config/bondora.yaml`. No official data dictionary exists",
        "for this file; groups are my judgement of when each field is known.", ""]  # fmt: skip
for g in counts.index:
    names = [c for c, k in groups.items() if k == g]
    cols += [f"## {g} ({len(names)}): {use[g]}", "", ", ".join(names), ""]
(data.ROOT / "docs" / "02_columns.md").write_text("\n".join(cols), "utf-8")
