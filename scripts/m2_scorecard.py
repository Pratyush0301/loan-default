"""Milestone 2: availability rule, scorecard benchmark and lender benchmarks on development years."""

import warnings

import numpy as np
from sklearn.metrics import roc_auc_score

from loandefault import data, features, metrics, splits

warnings.filterwarnings("ignore", category=FutureWarning)
cfg = data.config()
df = features.table(cfg)
numeric, categorical, miss, fields = features.inputs(df, cfg)
cand = cfg["candidates"]
first, last = cfg["availability"]["years"]
ok = set(numeric + categorical)

dev = splits.development(df, cfg)
folds = list(splits.folds(dev, cfg))
sc = cfg["scorecard"]
variants = {
    "A: application fields only (headline)": (numeric, categorical),
    "B: A plus the lender's interest rate": (numeric + ["Interest"], categorical),
    "S: A plus age, marital status, language (sensitivity)": (
        numeric + ["Age"],
        categorical + ["MaritalStatus", "LanguageCode"],
    ),
}


def fit_variant(num, cat, C):
    out = []
    for train, valid in folds:
        card = features.Scorecard(num, cat, sc["bins"], sc["min_share"], C).fit(
            train, train.default_12m.astype(float)
        )
        out.append((valid, card.predict_proba(valid)))
    return out


L = ["# Milestone 2: scorecard benchmark (development years only)", "",
     f"Development loans {cfg['dev_years'][0]}-{cfg['dev_years'][1]}: {len(dev):,}. "
     f"The {cfg['test_year']} test year was not read (the code cannot reach it).", "",
     "## Input availability rule", "",
     f"A field must be at most {cfg['availability']['max_missing']:.0%} empty in every issue year "
     f"{first}-{last} (a property of the inputs, decided without looking at outcomes).", "",
     "| Field | Worst year's empty share | Result |", "|---|---|---|"]  # fmt: skip
for c in fields:
    worst = miss[c].max()
    L.append(
        f"| {c} | {worst:.0%} (year {miss[c].idxmax()}) | {'used' if c in ok else 'dropped'} |"
    )
L += ["", f"**Inputs used ({len(numeric)} numeric, {len(categorical)} categorical):** "
      + ", ".join(numeric + categorical) + ".", "",
      "Fields excluded by judgement, with reasons, are in `config/bondora.yaml`. Age and gender are "
      "not inputs in the headline model.", ""]  # fmt: skip

best = {}
L += ["## Scorecard results (validation years)", "",
      f"Bins per number: {sc['bins']}; rare categories (under {sc['min_share']:.0%}) grouped as 'other'; "
      "penalty strength C chosen by mean validation log loss over the two folds "
      "(chosen and reported on the same folds, so slightly optimistic).", ""]  # fmt: skip
for name, (num, cat) in variants.items():
    grid = {C: fit_variant(num, cat, C) for C in sc["C_grid"]}
    scores = {
        C: np.mean([metrics.summary(v.default_12m, p)["log_loss"] for v, p in r])
        for C, r in grid.items()
    }
    best[name] = min(scores, key=scores.get)
    L += [f"### {name}", "", f"Chosen C = {best[name]} (mean log loss by C: "
          + ", ".join(f"{C}: {s:.4f}" for C, s in scores.items()) + ")", "",
          "| Valid year | Loans | Default rate | AUC | Log loss | Brier | Calibration error | Mean predicted |",
          "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for v, p in grid[best[name]]:
        s = metrics.summary(v.default_12m, p)
        L.append(
            f"| {v.year.iloc[0]} | {len(v):,} | {s['rate']:.1%} | {s['auc']:.3f} | {s['log_loss']:.3f} | "
            f"{s['brier']:.3f} | {s['ece']:.3f} | {s['mean_p']:.1%} |"
        )
    L.append("")
    if name.startswith("A"):
        headline = grid[best[name]]

L += ["## The lender's own scores on the same loans", "",
      "| Valid year | Predictor | Loans | AUC | Log loss | Calibration error | Mean predicted |",
      "|---|---|---|---|---|---|---|"]  # fmt: skip
for v, _ in headline:
    y = v.default_12m.astype(float)
    y_year = v.year.iloc[0]
    rating = v.Rating.map(features.RATING)
    for label, score in [("Rating (AA best to HR worst)", rating), ("Interest rate", v.Interest)]:
        m = score.notna()
        L.append(
            f"| {y_year} | {label} | {int(m.sum()):,} | {roc_auc_score(y[m], score[m]):.3f} | - | - | - |"
        )
    m = v.ProbabilityOfDefault.notna()
    s = metrics.summary(y[m], v.ProbabilityOfDefault[m].clip(0, 1))
    L.append(
        f"| {y_year} | Lender's probability of default | {int(m.sum()):,} | {s['auc']:.3f} | {s['log_loss']:.3f} | "
        f"{s['ece']:.3f} | {s['mean_p']:.1%} (actual {s['rate']:.1%}) |"
    )

L += ["", "## Scorecard A against the lender's rating (same loans, 95% paired bootstrap interval)", "",
      "| Valid year | Loans rated | A | Rating | Gap (A - Rating) | 95% interval |", "|---|---|---|---|---|---|"]  # fmt: skip
for v, p in headline:
    y = v.default_12m.astype(float).to_numpy()
    r = v.Rating.map(features.RATING)
    m = r.notna().to_numpy()
    gap, lo, hi = metrics.auc_gap(y[m], p[m], r.to_numpy()[m])
    a, b = roc_auc_score(y[m], p[m]), roc_auc_score(y[m], r.to_numpy()[m])
    L.append(
        f"| {v.year.iloc[0]} | {int(m.sum()):,} | {a:.3f} | {b:.3f} | {gap:+.3f} | {lo:+.3f} to {hi:+.3f} |"
    )
L += [
    "",
    "Intervals treat loans as independent; repeat borrowers make them somewhat too narrow.",
    "",
]
(data.ROOT / "reports" / "02_scorecard.md").write_text("\n".join(L), "utf-8")
print("\n".join(L))
