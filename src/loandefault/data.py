"""Load a loan file described by a column map, check it, and derive the default target."""

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
KEPT = ["protected", "application", "lender_model", "loss"]


def config(name: str = "bondora") -> dict:
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text("utf-8"))


def classify(columns, cfg: dict) -> dict[str, str]:
    """Group of every column; fails if a column is unassigned or a name is mapped twice."""
    special = {cfg["id"]: "id", cfg["snapshot"]: "snapshot"}
    special |= {cfg["issue_date"]: "issue_date", cfg["default_date"]: "outcome"}
    out, seen = dict(special), set(special)
    for group, names in cfg["groups"].items():
        for name in names:
            if name in seen:
                raise ValueError(f"{name} is assigned more than once")
            seen.add(name)
            out[name] = group
    missing = [c for c in columns if c not in out]
    if missing:
        raise ValueError(f"unassigned columns: {missing}")
    unknown = [c for c in out if c not in set(columns)]
    if unknown:
        raise ValueError(f"mapped but not in the file: {unknown}")
    return out


def load(cfg: dict, path: Path | None = None) -> pd.DataFrame:
    path = path or ROOT / cfg["raw_file"]
    dates = [cfg["snapshot"], cfg["issue_date"], cfg["default_date"]]
    return pd.read_csv(path, low_memory=False, parse_dates=dates)


def build(raw: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """One row per loan: id, dates, kept groups, and the default target within the window."""
    groups = classify(raw.columns, cfg)
    snapshots = raw[cfg["snapshot"]].dropna().unique()
    if len(snapshots) != 1:
        raise ValueError(f"expected one snapshot date, found {len(snapshots)}")
    snapshot = pd.Timestamp(snapshots[0])
    keep = [c for c, g in groups.items() if g in ("id", "issue_date", "outcome", *KEPT)]
    df = (
        raw[keep]
        .drop_duplicates(cfg["id"])
        .rename(
            columns={
                cfg["id"]: "id",
                cfg["issue_date"]: "issue_date",
                cfg["default_date"]: "default_date",
            }
        )
    )
    window = cfg["window_months"]
    df["year"] = df.issue_date.dt.year
    df["months_to_default"] = (df.default_date - df.issue_date).dt.days / 30.4
    df["observed"] = df.issue_date <= snapshot - pd.DateOffset(months=window)
    hit = df.default_date.notna() & (
        df.default_date <= df.issue_date + pd.DateOffset(months=window)
    )
    df["default_12m"] = pd.array(hit.where(df.observed), dtype="boolean")
    df.attrs["snapshot"] = snapshot
    return df


def quality(df: pd.DataFrame, snapshot: pd.Timestamp) -> dict[str, int]:
    """Counts of suspicious values; nothing is removed here, rules come with the features."""
    return {
        "default before issue": int((df.default_date < df.issue_date).sum()),
        "default after snapshot": int((df.default_date > snapshot).sum()),
        "issued after snapshot": int((df.issue_date > snapshot).sum()),
        "age outside 18-100": int(((df.Age < 18) | (df.Age > 100)).sum()),
        "amount not positive": int((df.Amount <= 0).sum()),
        "applied amount not positive": int((df.AppliedAmount <= 0).sum()),
        "loan duration outside 1-120 months": int(
            ((df.LoanDuration < 1) | (df.LoanDuration > 120)).sum()
        ),
        "monthly payment not positive": int((df.MonthlyPayment <= 0).sum()),
        "total income negative": int((df.IncomeTotal < 0).sum()),
        "debt to income above 100": int((df.DebtToIncome > 100).sum()),
        "debt to income negative": int((df.DebtToIncome < 0).sum()),
    }
