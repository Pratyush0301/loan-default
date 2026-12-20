"""Milestone 3: boosting challenger, gate 1, calibration under drift and gate 2, development years only."""

import itertools
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from loandefault import data, features, metrics, models, splits

warnings.filterwarnings("ignore", category=FutureWarning)
cfg = data.config()
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
dev = splits.development(df, cfg)
folds = list(splits.folds(dev, cfg))
sc, bo = cfg["scorecard"], cfg["boosting"]


def label(frame):
    return frame.default_12m.astype(float).to_numpy()


def scorecard(C):
    return lambda: features.Scorecard(numeric, categorical, sc["bins"], sc["min_share"], C)


def boosting(**p):
    return lambda: models.Boosting(numeric, categorical, **bo["fixed"], **p)


def mean_log_loss(make):
    return np.mean(
        [
            metrics.summary(label(v), make().fit(t, label(t)).predict_proba(v))["log_loss"]
            for t, v in folds
        ]
    )


C_scores = {C: mean_log_loss(scorecard(C)) for C in sc["C_grid"]}
C_best = min(C_scores, key=C_scores.get)
keys = list(bo["grid"])
settings = [dict(zip(keys, v, strict=True)) for v in itertools.product(*bo["grid"].values())]
b_scores = [(s, mean_log_loss(boosting(**s))) for s in settings]
b_best = min(b_scores, key=lambda t: t[1])[0]
make_sc, make_bo = scorecard(C_best), boosting(**b_best)

L = ["# Milestone 3: challenger, gates and calibration (development years only)", "",
     f"Development loans {cfg['dev_years'][0]}-{cfg['dev_years'][1]}; the {cfg['test_year']} test year was not read.", "",
     "## Boosting settings (mean validation log loss over both folds)", "",
     "| Rounds | Leaves | Log loss |", "|---|---|---|"]  # fmt: skip
for s, v in b_scores:
    mark = " (chosen)" if s == b_best else ""
    L.append(f"| {s['max_iter']} | {s['max_leaf_nodes']} | {v:.4f}{mark} |")
L += ["", "Chosen and reported on the same two folds, so slightly optimistic. "
      f"Scorecard A uses C = {C_best} (as in Milestone 2).", ""]  # fmt: skip

# ---- Gate 1 ----
L += ["## Gate 1: ranking", "",
      f"Boosting must beat both scorecard A and the lender's Rating by {cfg['gate1_margin']} AUC in both years.", "",
      "| Year | Boosting | Scorecard A | Rating | Lender PD | Gap vs scorecard (95%) | Gap vs Rating (95%) | Gap vs lender PD |",
      "|---|---|---|---|---|---|---|---|"]  # fmt: skip
passed = []
for train, valid in folds:
    y = label(valid)
    pb = make_bo().fit(train, label(train)).predict_proba(valid)
    ps = make_sc().fit(train, label(train)).predict_proba(valid)
    rating = valid.Rating.map(features.RATING).to_numpy()
    pd_ = valid.ProbabilityOfDefault.clip(0, 1).to_numpy()
    r = ~np.isnan(rating)
    g_s = metrics.auc_gap(y, pb, ps)
    g_r = metrics.auc_gap(y[r], pb[r], rating[r])
    m = ~np.isnan(pd_)
    g_p = roc_auc_score(y[m], pb[m]) - roc_auc_score(y[m], pd_[m])
    passed.append(g_s[0] >= cfg["gate1_margin"] and g_r[0] >= cfg["gate1_margin"])
    L.append(
        f"| {valid.year.iloc[0]} | {roc_auc_score(y, pb):.3f} | {roc_auc_score(y, ps):.3f} | "
        f"{roc_auc_score(y[r], rating[r]):.3f} | {roc_auc_score(y[m], pd_[m]):.3f} | "
        f"{g_s[0]:+.3f} ({g_s[1]:+.3f} to {g_s[2]:+.3f}) | {g_r[0]:+.3f} ({g_r[1]:+.3f} to {g_r[2]:+.3f}) | {g_p:+.3f} |"
    )
gate1 = all(passed)
L += ["", f"**Gate 1: {'PASSED' if gate1 else 'FAILED'}**" + ("" if gate1 else
      ": the scorecard is the headline model; boosting is reported as a challenger that did not "
      "clear the margin."), ""]  # fmt: skip

# ---- Calibration ----
L += ["## Calibration under drift", "",
      "Raw: fitted on all training years. Platt: model fitted on the earlier training years, then "
      "its risks recalibrated on the last training year. Level shift: model fitted on all training "
      "years, then all risks moved up or down so the average matches the last training year's "
      "default rate. Chosen by lowest mean validation log loss.", ""]  # fmt: skip
chosen = {}
for name, make in [("Scorecard A", make_sc), ("Boosting", make_bo)]:
    rows = {m: [] for m in ("raw", "platt", "shift")}
    for train, valid in folds:
        last = train.year.max()
        base, cal = train[train.year < last], train[train.year == last]
        m_all = make().fit(train, label(train))
        rows["raw"].append((valid, m_all.predict_proba(valid)))
        m_base = make().fit(base, label(base))
        platt = models.Platt().fit(m_base.predict_proba(cal), label(cal))
        rows["platt"].append((valid, platt.predict(m_base.predict_proba(valid))))
        shift = models.LevelShift().fit(m_all.predict_proba(cal), label(cal))
        rows["shift"].append((valid, shift.predict(m_all.predict_proba(valid))))
    L += [f"### {name}", "", "| Method | Year | AUC | Log loss | Calibration error | Mean predicted | Actual rate |",
          "|---|---|---|---|---|---|---|"]  # fmt: skip
    means = {}
    for method, res in rows.items():
        ll = []
        for v, p in res:
            s = metrics.summary(label(v), p)
            ll.append(s["log_loss"])
            L.append(
                f"| {method} | {v.year.iloc[0]} | {s['auc']:.3f} | {s['log_loss']:.3f} | {s['ece']:.3f} | "
                f"{s['mean_p']:.1%} | {s['rate']:.1%} |"
            )
        means[method] = np.mean(ll)
    chosen[name] = min(means, key=means.get)
    L += ["", "Mean log loss: " + ", ".join(f"{k} {v:.4f}" for k, v in means.items())
          + f". **Chosen: {chosen[name]}.**", ""]  # fmt: skip

# ---- Gate 2 ----
snapshot = df.attrs.get("snapshot", pd.Timestamp("2020-01-27"))
d = dev[dev.default_date.notna() & (dev.EAD1 > 0)].copy()
d["share"] = d.PrincipalRecovery / d.EAD1
d["age"] = (snapshot - d.default_date).dt.days / 30.4
edges = [0, 12, 24, *cfg["gate2"]["min_age_months"], 120]
d["bucket"] = pd.cut(d.age, edges)
tab = d.groupby("bucket", observed=True).agg(n=("share", "size"), recovered=("share", "mean"),
                                             none=("PrincipalRecovery", lambda s: (s == 0).mean()))  # fmt: skip
L += ["## Gate 2: is loss given default usable?", "",
      "Defaulted development loans (issued up to 2017), principal recovered so far as a share of "
      "the exposure at default, by months since default at the snapshot:", "",
      "| Months since default | Loans | Mean share recovered | Nothing recovered |", "|---|---|---|---|"]  # fmt: skip
for b, r in tab.iterrows():
    L.append(f"| {b.left:.0f}-{b.right:.0f} | {int(r.n):,} | {r.recovered:.1%} | {r.none:.0%} |")
lo, hi = tab.recovered.iloc[3], tab.recovered.iloc[4]
gate2 = abs(hi - lo) <= cfg["gate2"]["max_gap"]
L += ["", f"Rule: settled if the 36-48 and 48-60 month cohorts differ by at most "
      f"{cfg['gate2']['max_gap']:.0%} points. They differ by {hi - lo:+.1%} points. "
      f"**Gate 2: {'PASSED' if gate2 else 'FAILED'}.**", "",
      "Older cohorts also come from earlier loan years, so age and loan year are mixed. Recovery "
      f"rises quickly in the first four years and then flattens (48-60 months {tab.recovered.iloc[4]:.1%}, "
      f"60-120 months {tab.recovered.iloc[5]:.1%}), but that was not the pre-set rule. "
      + ("" if gate2 else "Loss given default will therefore not be modelled: the site shows default "
         "probability, with a clearly labelled scenario loss the user can set."), ""]  # fmt: skip
lg = dev.LossGivenDefault.dropna()
L += [f"For context only: the lender's own recorded loss-given-default field averages {lg.mean():.2f} "
      f"on these loans ({len(lg):,} filled).", ""]  # fmt: skip
(data.ROOT / "reports" / "03_development.md").write_text("\n".join(L), "utf-8")
print("\n".join(L))
