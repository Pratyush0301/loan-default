import numpy as np
import pandas as pd

from loandefault import monitor, simulate


def test_balance_months_matches_a_simple_annuity():
    # zero interest, 12 months: balance falls 1000, 916.7, ... so the sum is 1000 * (12 + 1) / 2
    assert np.isclose(simulate.balance_months([1000], [0], [12])[0], 1000 * 6.5)
    # a loan shorter than the horizon stops accruing after maturity: 6 months, no interest
    assert np.isclose(simulate.balance_months([1200], [0], [6])[0], 200 * (6 + 5 + 4 + 3 + 2 + 1))
    one = simulate.balance_months([1200], [24], [12])[0]
    assert 6.0 * 1200 < one < 7.0 * 1200


def test_curve_declines_riskiest_first_and_profit_is_additive():
    f = pd.DataFrame({"y": [0, 0, 1, 1], "p": [0.1, 0.2, 0.8, 0.9], "Amount": 1000.0,
                      "Interest": 24.0, "LoanDuration": 12})  # fmt: skip
    c = simulate.curve(f, "p", np.array([0.0, 0.5, 1.0]), exposure_share=0.9)
    assert c.approved.tolist() == [4, 2, 0] and c.defaults.tolist() == [2, 0, 0]
    pr = simulate.profit(c, lgd=0.5, cost=0.0)
    assert pr[1] > 0 > pr[0] and pr[2] == 0
    bm = simulate.balance_months([1000.0], [24.0], [12])[0]
    assert np.isclose(c.income[1], 2 * bm * 0.24 / 12) and np.isclose(c.loss_exposure[0], 2 * 900)


def test_psi_and_flags():
    a = pd.Series(["x"] * 500 + ["y"] * 500)
    assert monitor.psi(a, a) == 0
    assert monitor.psi(a, pd.Series(["x"] * 900 + ["y"] * 100)) > 0.25
    assert (
        monitor.status(0.3, 0.1, 0.25) == "significant"
        and monitor.status(0.05, 0.1, 0.25) == "stable"
    )
    new = pd.DataFrame({"a": [-1.0] * 10, "b": ["u"] * 10, "c": list("abcdefghij")})
    assert monitor.flags(new, ["a", "b", "c"], 0.5, 0.95) == ["a: placeholder", "b: constant"]
