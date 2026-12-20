"""First look at the raw Bondora file: size, columns, outcome fields, countries, dates."""

import sys

import pandas as pd

df = pd.read_csv(sys.argv[1], low_memory=False)
print(df.shape)
print("columns:", ", ".join(df.columns))
for c in ["Country", "Status", "DefaultDate", "Rating", "LoanDate", "ListedOnUTC"]:
    if c in df:
        s = df[c]
        print(f"\n{c}: {s.isna().mean():.0%} missing; ", end="")
        print(s.value_counts().head(8).to_dict() if s.nunique() < 30 else (s.min(), s.max()))
print("\nid unique:", df.iloc[:, 0].is_unique, "| first cols:", list(df.columns[:3]))
