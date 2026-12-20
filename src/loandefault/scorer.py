"""Score a typed-in loan from the exported scorecard. Plain Python (no pandas), for the web service."""

import math
from bisect import bisect_left, bisect_right

RAW = [
    "AppliedAmount", "LoanDuration", "IncomeTotal", "ExistingLiabilities", "LiabilitiesTotal",
    "RefinanceLiabilities", "DebtToIncome", "FreeCash", "NoOfPreviousLoansBeforeLoan",
    "AmountOfPreviousLoansBeforeLoan", "PreviousEarlyRepaymentsCountBeforeLoan",
    "IncomeFromPrincipalEmployer", "IncomeFromSocialWelfare", "IncomeFromPension",
]  # fmt: skip


def derive(row: dict) -> dict:
    """Ratios against total income, as in training: zero or missing income gives a missing ratio."""
    income = row.get("IncomeTotal")
    income = income if income is not None and income > 0 else None
    months = row.get("LoanDuration")
    months = months if months is not None and months > 0 else None

    def ratio(a, b):
        if a is None or b is None:
            return None
        return a / b

    amount = row.get("AppliedAmount")
    return {
        "loan_to_income": ratio(amount, income),
        "repay_proxy": ratio(ratio(amount, months), income),
        "liabilities_to_income": ratio(row.get("LiabilitiesTotal"), income),
        "employer_share": ratio(row.get("IncomeFromPrincipalEmployer"), income),
        "welfare_share": ratio(row.get("IncomeFromSocialWelfare"), income),
        "pension_share": ratio(row.get("IncomeFromPension"), income),
    }


def pretty(label: str) -> str:
    """'(24.0, 36.0]' -> '24 to 36' and so on; other labels unchanged."""
    if label == "missing":
        return "not given"
    if not (label.startswith("(") and label.endswith("]") and ", " in label):
        return label
    lo, hi = label[1:-1].split(", ")
    num = lambda v: f"{float(v):,.4g}"
    if lo == "-inf":
        return f"{num(hi)} or less"
    if hi == "inf":
        return f"above {num(lo)}"
    return f"{num(lo)} to {num(hi)}"


class Scorer:
    def __init__(self, spec: dict):
        self.spec = spec
        self.edges = {
            c: [e for e in v["edges"] if e is not None] for c, v in spec["numeric"].items()
        }
        self.labels = {c: v["labels"] for c, v in spec["numeric"].items()}
        self.levels = {c: set(v) for c, v in spec["categorical"].items()}
        self.coef, self.reference = spec["coef"], spec["reference"]
        self.intercept, self.shift = spec["intercept"], spec["shift"]
        self.percentiles = spec["percentiles"]

    def band(self, name: str, value) -> str:
        if name in self.edges:
            if value is None or (isinstance(value, float) and math.isnan(value)):
                return "missing"
            return self.labels[name][bisect_left(self.edges[name], float(value))]
        if value is None:
            return "missing"
        text = str(value)
        return text if text in self.levels[name] else "other"

    def effects(self, inputs: dict) -> tuple[dict, dict]:
        """Band and coefficient of every input for one loan."""
        row = {**inputs, **derive(inputs)}
        bands = {n: self.band(n, row.get(n)) for n in [*self.edges, *self.levels]}
        return bands, {n: self.coef.get(f"{n}={b}", 0.0) for n, b in bands.items()}

    def score(self, inputs: dict, reasons: int = 4) -> dict:
        bands, effects = self.effects(inputs)
        logit = self.intercept + sum(effects.values())
        risk = 1 / (1 + math.exp(-(logit + self.shift)))
        push = {n: effects[n] - self.reference[n] for n in effects}
        ordered = sorted(push, key=push.get, reverse=True)
        item = lambda n: {
            "input": self.spec["names"].get(n, n),
            "band": pretty(bands[n]),
            "effect": round(push[n], 3),
        }
        return {
            "risk": risk,
            "percentile": bisect_right(self.percentiles, risk) / len(self.percentiles),
            "raises": [item(n) for n in ordered[:reasons] if push[n] > 0],
            "lowers": [item(n) for n in reversed(ordered[-2:]) if push[n] < 0],
        }
