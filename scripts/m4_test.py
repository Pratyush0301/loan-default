"""Milestone 4: the single locked 2018 test, with frozen code and data.

python scripts/m4_test.py dryrun   # same code on 2017 as a pretend test; writes nothing, locks nothing
python scripts/m4_test.py freeze   # record hashes and the model specification before the run
python scripts/m4_test.py run      # once; refuses a second time
python scripts/m4_test.py report   # rebuild the report from the saved predictions
python scripts/m4_test.py check    # hashes still match and the predictions reproduce
"""

import hashlib
import json
import sys
import warnings
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from loandefault import data, features, metrics, models, reasons, splits

warnings.filterwarnings("ignore", category=FutureWarning)
ROOT = data.ROOT
FILES = [
    "src/loandefault/data.py", "src/loandefault/features.py", "src/loandefault/models.py",
    "src/loandefault/metrics.py", "src/loandefault/splits.py", "config/bondora.yaml",
    "data/processed/loans.csv",
]  # fmt: skip
FROZEN, LOCK = ROOT / "config" / "model_frozen.json", ROOT / "config" / "test_run.lock"
PROC = ROOT / "data" / "processed"
SPEC = {
    "model": "scorecard A: logistic regression on 8 bands per number, application fields only",
    "C": 0.3,
    "calibration": "level shift to the default rate of the last training year",
    "challenger": {"learning_rate": 0.05, "min_samples_leaf": 100, "l2_regularization": 1.0,
                   "max_iter": 100, "max_leaf_nodes": 16},
    "decline_rule": "decline loans whose frozen risk is at or above the 80th percentile of training risk",
}  # fmt: skip
cfg = data.config()


def hashes() -> dict:
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES}


def y_of(frame):
    return frame.default_12m.astype(float).to_numpy()


def fit_final(train, numeric, categorical, spec):
    sc = cfg["scorecard"]
    card = features.Scorecard(numeric, categorical, sc["bins"], sc["min_share"], spec["C"]).fit(
        train, y_of(train)
    )
    boost = models.Boosting(numeric, categorical, **spec["challenger"]).fit(train, y_of(train))
    last = (train.year == train.year.max()).to_numpy()
    out = {"card": card, "boost": boost, "train_rate": float(y_of(train).mean())}
    for name, m in [("card", card), ("boost", boost)]:
        p = m.predict_proba(train)
        out[name + "_shift"] = models.LevelShift().fit(p[last], y_of(train)[last])
    out["threshold"] = float(np.quantile(out["card_shift"].predict(card.predict_proba(train)), 0.8))
    return out


def score(test, fitted):
    raw = fitted["card"].predict_proba(test)
    frame = test[["id", "year", "issue_date", "Country", "Age", "Gender", "LanguageCode"]].copy()
    frame["y"] = y_of(test)
    frame["p_raw"] = raw
    frame["p"] = fitted["card_shift"].predict(raw)
    frame["p_boost"] = fitted["boost_shift"].predict(fitted["boost"].predict_proba(test))
    frame["rating"] = test.Rating.map(features.RATING).to_numpy()
    frame["interest"] = test.Interest.to_numpy()
    frame["lender_pd"] = test.ProbabilityOfDefault.clip(0, 1).to_numpy()
    return frame


def headline(f, train_rate):
    rows = []
    for label, col in [("Scorecard A, frozen (level-shifted)", "p"), ("Scorecard A, unshifted (for information)", "p_raw"),
                       ("Boosting challenger, frozen (level-shifted)", "p_boost")]:  # fmt: skip
        s = metrics.summary(f.y, f[col])
        rows.append((label, s["auc"], s["log_loss"], s["ece"], s["mean_p"], s["rate"]))
    m = f.lender_pd.notna()
    s = metrics.summary(f.y[m], f.lender_pd[m])
    rows.append(
        (
            "Lender's own probability of default",
            s["auc"],
            s["log_loss"],
            s["ece"],
            s["mean_p"],
            s["rate"],
        )
    )
    for label, col in [("Lender's rating", "rating"), ("Lender's interest rate", "interest")]:
        m = f[col].notna()
        rows.append((label, roc_auc_score(f.y[m], f[col][m]), None, None, None, None))
    const = metrics.summary(f.y, np.full(len(f), train_rate))
    rows.append(
        (
            "Constant: the training default rate",
            0.5,
            const["log_loss"],
            const["ece"],
            train_rate,
            const["rate"],
        )
    )
    fixed = models.LevelShift().fit(f.p, f.y).predict(f.p)
    s = metrics.summary(f.y, fixed)
    rows.append(
        (
            "Scorecard A, level fixed with these outcomes (diagnostic only)",
            s["auc"],
            s["log_loss"],
            s["ece"],
            s["mean_p"],
            s["rate"],
        )
    )
    return rows


def groups(f, col, minimum=200):
    key = f[col].astype(str)
    small = key.map(key.value_counts()) < minimum
    return key.where(~small, "other (small groups)")


def fairness_table(f, thr, by):
    f = f.assign(group=by, declined=f.p >= thr)
    out = []
    for g, d in f.groupby("group"):
        non = d[d.y == 0]
        approved = d[~d.declined]
        auc = roc_auc_score(d.y, d.p) if d.y.nunique() > 1 and len(d) >= 200 else np.nan
        out.append({"group": g, "n": len(d), "rate": d.y.mean(), "mean_p": d.p.mean(),
                    "declined": d.declined.mean(), "false_decline": non.declined.mean() if len(non) else np.nan,
                    "default_if_approved": approved.y.mean() if len(approved) else np.nan, "auc": auc})  # fmt: skip
    return pd.DataFrame(out)


def example_applicant():
    row = {"AppliedAmount": 3000.0, "LoanDuration": 36, "IncomeTotal": 900.0, "ExistingLiabilities": 2,
           "LiabilitiesTotal": 1200.0, "RefinanceLiabilities": 0, "DebtToIncome": 25.0, "FreeCash": 150.0,
           "NoOfPreviousLoansBeforeLoan": 0, "AmountOfPreviousLoansBeforeLoan": 0.0,
           "PreviousEarlyRepaymentsCountBeforeLoan": 0, "IncomeFromPrincipalEmployer": 900.0,
           "IncomeFromSocialWelfare": 0.0, "IncomeFromPension": 0.0, "NewCreditCustomer": True,
           "VerificationType": 4.0, "Country": "FI", "UseOfLoan": 2.0, "Education": 4.0, "EmploymentStatus": 3.0,
           "EmploymentDurationCurrentEmployer": "MoreThan5Years", "OccupationArea": 8.0, "HomeOwnershipType": 1.0}  # fmt: skip
    df = pd.DataFrame([row])
    return pd.concat([df, features.derive(df)], axis=1)


def build_report(f, fitted, train_n, year):
    thr = fitted["threshold"]
    L = [f"# Milestone 4: the {year} test (run once)", "",
         f"Trained on {train_n:,} loans issued {cfg['dev_years'][0]}-{cfg['dev_years'][1]}; tested on {len(f):,} loans "
         f"issued in {year} ({f.y.mean():.1%} defaulted within 12 months). Specification frozen beforehand "
         "(`config/model_frozen.json`).", "",
         "## Headline", "", "| Predictor | AUC | Log loss | Calibration error | Mean predicted | Actual |",
         "|---|---|---|---|---|---|"]  # fmt: skip
    fmt = lambda v, p=3: "-" if v is None else f"{v:.{p}f}"
    pct = lambda v: "-" if v is None else f"{v:.1%}"
    for label, auc, ll, ec, mp, rate in headline(f, fitted["train_rate"]):
        L.append(f"| {label} | {auc:.3f} | {fmt(ll)} | {fmt(ec)} | {pct(mp)} | {pct(rate)} |")
    L += [
        "",
        "## Differences in AUC (95% paired bootstrap)",
        "",
        "| Comparison | Gap | 95% interval |",
        "|---|---|---|",
    ]
    for label, other in [("Scorecard A minus lender's rating", "rating"), ("Scorecard A minus lender's probability of default", "lender_pd"),
                         ("Scorecard A minus lender's interest rate", "interest")]:  # fmt: skip
        m = f[other].notna()
        g = metrics.auc_gap(f.y[m], f.p[m], f[other][m])
        L.append(f"| {label} | {g[0]:+.3f} | {g[1]:+.3f} to {g[2]:+.3f} |")
    g = metrics.auc_gap(f.y, f.p_boost, f.p)
    L.append(f"| Boosting minus scorecard A | {g[0]:+.3f} | {g[1]:+.3f} to {g[2]:+.3f} |")
    L += ["", "Intervals treat loans as independent; repeat borrowers make them somewhat too narrow.", "",
          "## Probabilities against outcomes, by risk tenth (frozen scorecard)", "",
          "| Tenth | Loans | Mean predicted | Actual default rate |", "|---|---|---|---|"]  # fmt: skip
    f = f.assign(tenth=pd.qcut(f.p.rank(method="first"), 10, labels=range(1, 11)))
    for t, d in f.groupby("tenth", observed=True):
        L.append(f"| {t} | {len(d):,} | {d.p.mean():.1%} | {d.y.mean():.1%} |")
    L += [
        "",
        "## By quarter of issue",
        "",
        "| Quarter | Loans | Mean predicted | Actual | AUC |",
        "|---|---|---|---|---|",
    ]
    for q, d in f.groupby(f.issue_date.dt.to_period("Q")):
        L.append(
            f"| {q} | {len(d):,} | {d.p.mean():.1%} | {d.y.mean():.1%} | {roc_auc_score(d.y, d.p):.3f} |"
        )
    L += ["", "## Fairness checks", "",
          f"Illustration of a decision rule fixed beforehand: decline a loan if its risk is at or above {thr:.1%} "
          "(the 80th percentile of training risk). Age, gender and language were not model inputs. "
          "'False decline' is the share of loans that did not default but would have been declined. "
          "Gender and language are numeric codes whose meaning is not documented in the file. "
          "Groups under 200 loans are pooled. These are differences in outcomes, not a legal finding.", ""]  # fmt: skip
    age = pd.cut(
        f.Age, [0, 24, 34, 44, 54, 120], labels=["under 25", "25-34", "35-44", "45-54", "55+"]
    ).astype(str)
    for title, by in [("Country", groups(f, "Country")), ("Age band", age), ("Gender code", groups(f, "Gender")),
                      ("Language code", groups(f, "LanguageCode"))]:  # fmt: skip
        t = fairness_table(f, thr, by)
        L += [f"### {title}", "", "| Group | Loans | Default rate | Mean predicted | Declined | False decline | Default rate if approved | AUC |",
              "|---|---|---|---|---|---|---|---|"]  # fmt: skip
        for r in t.itertuples():
            L.append(
                f"| {r.group} | {r.n:,} | {r.rate:.1%} | {r.mean_p:.1%} | {r.declined:.1%} | {pct(r.false_decline)} | "
                f"{pct(r.default_if_approved)} | {fmt(r.auc)} |"
            )
        big = t[t.n >= 500]
        if len(big) > 1:
            L.append(
                f"\nLargest to smallest decline rate among groups of 500+ loans: {big.declined.max() / max(big.declined.min(), 1e-9):.1f}x."
            )
        L.append("")
    L += ["### Gender code within country", "",
          "Country drives most of the difference above, so the same comparison inside each country:", "",
          "| Country | Gender code | Loans | Default rate | Declined | False decline |", "|---|---|---|---|---|---|"]  # fmt: skip
    f2 = f.assign(declined=f.p >= thr, gender=f.Gender.astype(str))
    for (c, g), d in f2.groupby(["Country", "gender"]):
        if len(d) >= 200:
            non = d[d.y == 0]
            L.append(
                f"| {c} | {g} | {len(d):,} | {d.y.mean():.1%} | {d.declined.mean():.1%} | {pct(non.declined.mean())} |"
            )
    L.append("")
    ex = example_applicant()
    raw = fitted["card"].predict_proba(ex)
    risk = fitted["card_shift"].predict(raw)[0]
    L += ["## Example reason codes (an invented applicant, not a real loan)", "",
          f"Estimated 12-month default risk: **{risk:.1%}**. Inputs pushing risk up most (log-odds, against a typical applicant):", ""]  # fmt: skip
    for r in reasons.top_reasons(fitted["card"], ex)[0]:
        L.append(f"- {r['input']}: {r['band']} (+{r['effect']:.2f})")
    return "\n".join(L) + "\n"


mode = sys.argv[1]
df = features.table(cfg)
numeric, categorical, _, _ = features.inputs(df, cfg)
if mode == "dryrun":
    dev = splits.development(df, cfg)
    train, pretend = dev[dev.year <= 2016], dev[dev.year == 2017]
    fitted = fit_final(train, numeric, categorical, SPEC)
    text = build_report(score(pretend, fitted), fitted, len(train), 2017)
    print(text)
elif mode == "freeze":
    assert not LOCK.exists(), "the test has already run"
    FROZEN.write_text(json.dumps({"spec": SPEC, "sha256": hashes()}, indent=1), "utf-8")
    print("frozen")
else:
    frozen = json.loads(FROZEN.read_text("utf-8"))
    assert frozen["sha256"] == hashes(), "frozen files changed"
    dev = splits.development(df, cfg)
    if mode == "run":
        assert not LOCK.exists(), "the test has already run"
        test = df[
            df.observed & (df.year == cfg["test_year"])
        ]  # the only place the test year is read
        fitted = fit_final(dev, numeric, categorical, frozen["spec"])
        frame = score(test, fitted)
        frame.to_csv(PROC / "test_predictions.csv", index=False)
        LOCK.write_text(json.dumps({"run_at": datetime.now().isoformat(timespec="seconds")}))
    else:
        fitted = fit_final(dev, numeric, categorical, frozen["spec"])
        frame = pd.read_csv(PROC / "test_predictions.csv", parse_dates=["issue_date"])
        if mode == "check":
            again = score(df[df.observed & (df.year == cfg["test_year"])], fitted)
            assert np.allclose(again.p.to_numpy(), frame.p.to_numpy(), atol=1e-8), (
                "predictions changed"
            )
            print("check passed:", len(frame), "predictions reproduce")
            sys.exit()
    text = build_report(frame, fitted, len(dev), cfg["test_year"])
    (ROOT / "reports" / "04_test.md").write_text(text, "utf-8")
    artefact = {
        "scorecard": fitted["card"].to_dict(),
        "shift": fitted["card_shift"].delta,
        "threshold": fitted["threshold"],
    }
    (PROC / "scorecard_final.json").write_text(json.dumps(artefact), "utf-8")
    print(text)
