import pandas as pd
import pytest

from loandefault import data

CFG = {
    "id": "id",
    "snapshot": "snap",
    "issue_date": "issued",
    "default_date": "defaulted",
    "window_months": 12,
    "groups": {
        "application": ["amount"],
        "after_issue": ["status"],
        "identifiers_dropped": ["name"],
    },
}


def frame(**extra):
    base = {
        "id": ["a", "b", "c", "c"],
        "snap": pd.to_datetime(["2020-01-31"] * 4),
        "issued": pd.to_datetime(["2018-01-01", "2018-01-01", "2019-06-01", "2019-06-01"]),
        "defaulted": pd.to_datetime(["2018-06-01", "2019-03-01", None, None]),
        "amount": [1.0, 2.0, 3.0, 3.0],
        "status": ["Late", "Late", "Current", "Current"],
        "name": ["x", "y", "z", "z"],
    }
    return pd.DataFrame(base | extra)


def test_target_window_and_observation():
    df = data.build(frame(), CFG).set_index("id")
    assert bool(df.loc["a", "default_12m"]) is True  # defaulted after 5 months
    assert bool(df.loc["b", "default_12m"]) is False  # defaulted after 14 months
    assert pd.isna(df.loc["c", "default_12m"])  # only 8 months observed
    assert df.loc["c", "observed"] == False


def test_duplicates_and_dropped_columns():
    df = data.build(frame(), CFG)
    assert len(df) == 3
    assert "name" not in df and "status" not in df and "amount" in df


def test_unassigned_and_double_assigned_columns_fail():
    with pytest.raises(ValueError, match="unassigned"):
        data.build(frame(extra=1), CFG)
    cfg = CFG | {"groups": CFG["groups"] | {"protected": ["amount"]}}
    with pytest.raises(ValueError, match="more than once"):
        data.classify(frame().columns, cfg)


def test_one_snapshot_required():
    with pytest.raises(ValueError, match="one snapshot"):
        data.build(frame(snap=pd.to_datetime(["2020-01-31", "2020-02-29"] * 2)), CFG)
