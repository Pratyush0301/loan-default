import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from loandefault import export
from loandefault.api import RateLimiter, create_app
from tests.test_scorer import fitted


@pytest.fixture
def client(tmp_path):
    card, df = fitted()
    risk = card.predict_proba(df)
    (tmp_path / "scorer.json").write_text(json.dumps(export.spec(card, 0.0, risk)))
    form = [
        {"key": "AppliedAmount", "type": "number", "label": "Requested amount"},
        {"key": "LoanDuration", "type": "number", "label": "Loan term"},
        {"key": "IncomeTotal", "type": "number", "label": "Income"},
        {"key": "Country", "type": "choice", "label": "Country"},
        {"key": "NewCreditCustomer", "type": "choice", "label": "New"},
    ]
    site = {"meta": {"data_through": "2020-01-27"}, "overview": {}, "track": {"threshold": 0.5},
            "simulator": {}, "monitoring": [], "form": form}  # fmt: skip
    (tmp_path / "site.json").write_text(json.dumps(site))
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "index.html").write_text("hi", encoding="utf-8")
    return TestClient(create_app(tmp_path, web=tmp_path / "web", limit=1000))


GOOD = {
    "AppliedAmount": 3000,
    "LoanDuration": 24,
    "IncomeTotal": 900,
    "Country": "FI",
    "NewCreditCustomer": "True",
}


def test_health_sections_and_page(client):
    assert client.get("/api/health").json()["data_through"] == "2020-01-27"
    assert client.get("/api/track").json()["threshold"] == 0.5
    assert client.get("/").text == "hi"


def test_score_returns_risk_and_reasons(client):
    out = client.post("/api/score", json=GOOD).json()
    assert 0 < out["risk"] < 1 and 0 <= out["percentile"] <= 1
    assert isinstance(out["raises"], list) and "declined_by_example_rule" in out


@pytest.mark.parametrize("change,fragment", [
    ({"Bogus": 1}, "Unknown"), ({"AppliedAmount": "abc"}, "must be a number"),
    ({"AppliedAmount": float("inf")}, "number"), ({"LoanDuration": 500}, "between"),
    ({"AppliedAmount": True}, "number"), ({"Country": 5}, "listed choices"), ({"IncomeTotal": None}, "required"),
])  # fmt: skip
def test_bad_input_is_rejected(client, change, fragment):
    r = client.post(
        "/api/score",
        content=json.dumps(GOOD | change, allow_nan=True),
        headers={"content-type": "application/json"},
    )
    assert r.status_code == 422 and fragment in r.json()["detail"], r.text


def test_limit_and_size_and_headers(tmp_path, client):
    assert client.get("/").headers["x-frame-options"] == "DENY"
    big = client.post(
        "/api/score",
        content=b"{" + b" " * 30000 + b"}",
        headers={"content-type": "application/json"},
    )
    assert big.status_code == 413
    limiter = RateLimiter(1)
    assert (
        limiter.allow("a", 0)
        and not limiter.allow("a", 1)
        and limiter.allow("b", 1)
        and limiter.allow("a", 100)
    )
    assert np is not None and pd is not None
