"""Milestone 5: approval-cutoff backtest on the 2018 loans, drift monitoring and lagged recalibration.

Uses the frozen model only; nothing here changes it. Writes reports/05_business.md and
data/serving/business.json (aggregates only, no loan rows).
"""

import json
import warnings

import numpy as np
import pandas as pd
import yaml

from loandefault import data, features, metrics, models, monitor, simulate, splits

warnings.filterwarnings("ignore", category=FutureWarning)
cfg, app = data.config(), yaml.safe_load((data.ROOT / "config" / "app.yaml").read_text("utf-8"))
A = app["assumptions"]
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
dev = splits.development(df, cfg)
sc = cfg["scorecard"]
card = features.Scorecard(numeric, categorical, sc["bins"], sc["min_share"], 0.3)
card.fit(dev, dev.default_12m.astype(float))
saved = json.loads((data.ROOT / "data" / "processed" / "scorecard_final.json").read_text("utf-8"))
shift = models.LevelShift()
shift.delta = saved["shift"]
test = pd.read_csv(
    data.ROOT / "data" / "processed" / "test_predictions.csv", parse_dates=["issue_date"]
)
assert np.allclose(
    card.predict_proba(df[df.id.isin(test.id)].set_index("id").loc[test.id]), test.p_raw
), "model differs from the frozen run"

L = ["# Milestone 5: cutoff economics, monitoring and recalibration", ""]

# ---------- 1. Approval cutoff backtest on 2018 ----------
fields = df.set_index("id")[["Amount", "Interest", "LoanDuration"]]
b = test.join(fields, on="id")
before = len(b)
b = b.dropna(subset=["Amount", "Interest", "LoanDuration"]).reset_index(drop=True)
defaulted = dev[dev.default_date.notna() & (dev.Amount > 0) & (dev.EAD1 >= 0)]
exposure = float((defaulted.EAD1 / defaulted.Amount).mean())
rng = np.random.default_rng(0)
b["rating_t"] = b.rating + rng.random(len(b)) * 1e-3  # random tie-break between equal ratings
b["random"] = rng.random(len(b))
bm_all = simulate.balance_months(b.Amount, b.Interest, b.LoanDuration)
good_gain = bm_all * (b.Interest / 1200 - A["cost_of_funds"] / 12)
b["neg_profit"] = -(
    (1 - b.p) * good_gain - b.p * A["lgd"] * exposure * b.Amount
)  # riskiest = least profitable
rankers = {"Frozen scorecard": "p", "Scorecard risk plus price (expected profit)": "neg_profit", "Boosting challenger": "p_boost", "Lender's rating": "rating_t",
           "Lender's probability of default": "lender_pd", "Random order": "random"}  # fmt: skip
rankers_f = b.assign(lender_pd=b.lender_pd.fillna(b.lender_pd.median()))
shares = np.round(
    np.arange(0, app["decline_shares"]["max"] + 1e-9, app["decline_shares"]["step"]), 2
)
curves = {name: simulate.curve(rankers_f, col, shares, exposure) for name, col in rankers.items()}
lgd, cost = A["lgd"], A["cost_of_funds"]
n_all, defaults_all = len(b), int(b.y.sum())
L += ["## Approval cutoff, 2018 loans", "",
      f"{len(b):,} loans issued in 2018 ({before - len(b)} dropped for a missing amount, rate or term), "
      f"{defaults_all / n_all:.1%} defaulted within {A['horizon_months']} months. The riskiest share by each "
      "ranking is declined; the rest are approved. Profit over the first 12 months uses the scheduled balance, "
      f"the loan's interest rate, a funding cost of {cost:.0%} and a loss of {lgd:.0%} of the exposure on a default "
      f"(exposure at default averages {exposure:.0%} of the amount in the data). Interest earned before a default "
      "and anything after month 12 are ignored. **The loss and funding cost are assumptions**, not model output.", "",
      "| Decline share | Loans approved | Default rate among approved | Defaults avoided | Good loans declined | Profit per applicant |",
      "|---|---|---|---|---|---|"]  # fmt: skip
c = curves["Frozen scorecard"]
pr = simulate.profit(c, lgd, cost)
good_all = n_all - defaults_all
for s in [0, 0.1, 0.2, 0.3, 0.4, 0.5]:
    r = c[np.isclose(c.decline_share, s)].iloc[0]
    L.append(
        f"| {s:.0%} | {int(r.approved):,} | {r.defaults / r.approved:.1%} | {1 - r.defaults / defaults_all:.0%} | "
        f"{1 - (r.approved - r.defaults) / good_all:.0%} | {pr[r.name] / n_all:+.0f} EUR |"
    )
L += ["", "Best decline share and profit per applicant by ranking (same assumptions):", "",
      "| Ranking | Best decline share | Profit per applicant at best | Profit per applicant, approve all |", "|---|---|---|---|"]  # fmt: skip
best = {}
for name, cv in curves.items():
    p_ = simulate.profit(cv, lgd, cost)
    k = int(p_.idxmax())
    best[name] = (float(cv.decline_share[k]), float(p_[k] / n_all))
    L.append(
        f"| {name} | {cv.decline_share[k]:.0%} | {p_[k] / n_all:+.0f} EUR | {p_[0] / n_all:+.0f} EUR |"
    )
L += ["", "How the best decline share (frozen scorecard) moves with the assumed loss and funding cost:", "",
      "| Loss given default | " + " | ".join(f"funding {cs:.0%}" for cs in A["cost_grid"]) + " |",
      "|---|" + "---|" * len(A["cost_grid"])]  # fmt: skip
for lg in A["lgd_grid"]:
    cells = []
    for cs in A["cost_grid"]:
        p_ = simulate.profit(c, lg, cs)
        cells.append(f"{c.decline_share[int(p_.idxmax())]:.0%}")
    L.append(f"| {lg:.0%} | " + " | ".join(cells) + " |")

# ---------- 2. Drift monitoring ----------
ref_scores = card.predict_proba(dev)
new = df[df.issue_date >= "2018-01-01"].copy()
new["raw"] = card.predict_proba(new)
new["risk"] = shift.predict(new.raw)
new["q"] = new.issue_date.dt.to_period("Q")
pth = app["psi"]
mon = app["monitor"]
rows, prev = [], None
for q, g in new.groupby("q"):
    ip = monitor.input_psi(card, dev, g)
    sp = monitor.score_psi(ref_scores, g.raw)
    vs_prev = monitor.score_psi(prev, g.raw) if prev is not None else float("nan")
    prev = g.raw
    fl = monitor.flags(g, numeric + categorical, mon["placeholder_share"], mon["constant_share"])
    rows.append({"quarter": str(q), "loans": len(g), "mean_risk": float(g.risk.mean()), "score_psi": sp, "score_psi_prev": vs_prev,
                 "inputs_significant": int((ip > pth["significant"]).sum()),
                 "inputs_moderate": int(((ip > pth["moderate"]) & (ip <= pth["significant"])).sum()),
                 "flag_list": fl, "top_inputs": ip.sort_values(ascending=False).head(5).round(3).to_dict()})  # fmt: skip
mon_df = pd.DataFrame(rows)
L += ["", "## Drift monitoring (no outcomes needed)", "",
      "Each quarter of new loans is compared with the 2014-2017 loans the scorecard learned from, "
      f"using population stability index (PSI): under {pth['moderate']} stable, {pth['moderate']}-{pth['significant']} "
      f"moderate, over {pth['significant']} significant (conventional rules of thumb). Loans issued in 2019 have no "
      "12-month outcome yet; they can still be monitored.", "",
      "| Quarter | Loans | Mean predicted risk | Score PSI vs training | Score PSI vs previous quarter | Inputs significant | Inputs moderate | Input flags |",
      "|---|---|---|---|---|---|---|---|"]  # fmt: skip
for r in mon_df.itertuples():
    L.append(
        f"| {r.quarter} | {r.loans:,} | {r.mean_risk:.1%} | {r.score_psi:.2f} ({monitor.status(r.score_psi, pth['moderate'], pth['significant'])}) | "
        f"{r.score_psi_prev:.2f} | {r.inputs_significant} | {r.inputs_moderate} | {len(r.flag_list)} |"
    )
last = mon_df.iloc[-2]  # latest full quarter (the last row is a partial quarter)
for q in ("2018Q4", "2019Q4"):
    names = mon_df[mon_df.quarter == q].iloc[0]["flag_list"]
    L += ["", f"Inputs flagged in {q}: " + ", ".join(names) + "."]
L += ["", f"Largest input shifts in {last.quarter}: " + ", ".join(f"{k} {v:.2f}" for k, v in last.top_inputs.items())
      + ". Flags in that quarter: " + (", ".join(last["flag_list"]) or "none") + ".", ""]  # fmt: skip

# ---------- 3. Label delay and recalibration ----------
dev_q = dev.assign(raw=ref_scores, q=dev.issue_date.dt.to_period("Q"))
t18 = new[(new.year == cfg["test_year"]) & new.observed].copy()
t18["y"] = t18.default_12m.astype(float)
L += ["## Recalibrating when outcomes arrive late", "",
      "A 12-month default is only known 12 months after issue. At the start of each 2018 quarter the "
      f"newest usable outcomes are from loans issued {mon['lag_quarters']} to {mon['lag_quarters'] + 3} quarters "
      "earlier. 'Lagged shift' moves risks so their average matches the default rate of that cohort; "
      "'oracle' uses the quarter's own outcomes (not available in practice).", "",
      "| Quarter | Actual | Frozen model | Lagged shift | Unshifted | Oracle | ", "|---|---|---|---|---|---|"]  # fmt: skip
res = {m: [] for m in ("frozen", "lagged", "raw", "oracle")}
for q, g in t18.groupby("q"):
    ref = dev_q[(dev_q.q >= q - (mon["lag_quarters"] + 3)) & (dev_q.q <= q - mon["lag_quarters"])]
    lag = models.LevelShift().fit(ref.raw, ref.default_12m.astype(float))
    out = {"frozen": g.risk.to_numpy(), "lagged": lag.predict(g.raw), "raw": g.raw.to_numpy(),
           "oracle": models.LevelShift().fit(g.raw, g.y).predict(g.raw)}  # fmt: skip
    for m, p in out.items():
        res[m].append(metrics.summary(g.y, p))
    L.append(
        f"| {q} | {g.y.mean():.1%} | "
        + " | ".join(f"{out[m].mean():.1%}" for m in ("frozen", "lagged", "raw", "oracle"))
        + " |"
    )
L += ["", "Calibration error over the four quarters (mean): "
      + ", ".join(f"{m} {np.mean([r['ece'] for r in v]):.3f}" for m, v in res.items()) + ".", ""]  # fmt: skip
(data.ROOT / "reports" / "05_business.md").write_text("\n".join(L), "utf-8")

# ---------- 4. Aggregates for the website ----------
serve = data.ROOT / "data" / "serving"
serve.mkdir(parents=True, exist_ok=True)
payload = {
    "assumptions": A | {"exposure_share": exposure}, "applicants": n_all, "defaults": defaults_all,
    "curves": {n: cv.round(4).to_dict("list") for n, cv in curves.items() if n in ("Frozen scorecard", "Lender's rating", "Random order")},
    "monitoring": mon_df.assign(n_flags=mon_df.flag_list.map(len)).drop(columns=["top_inputs"]).round(4).to_dict("records"),
}  # fmt: skip
(serve / "business.json").write_text(json.dumps(payload), "utf-8")
print("\n".join(L))
