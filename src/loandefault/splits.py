"""Development rows and folds. The test year is deliberately unreachable from here."""

import pandas as pd


def development(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    first, last = cfg["dev_years"]
    if last >= cfg["test_year"]:
        raise ValueError("development years must end before the test year")
    return df[df.observed & df.year.between(first, last)]


def folds(dev: pd.DataFrame, cfg: dict):
    for f in cfg["folds"]:
        yield dev[dev.year.isin(f["train"])], dev[dev.year == f["valid"]]
