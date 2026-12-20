"""Plain-language reasons for a score, from the scorecard's exact contributions."""

import pandas as pd

LABELS = {
    "AppliedAmount": "Requested amount",
    "LoanDuration": "Loan term (months)",
    "IncomeTotal": "Monthly income",
    "ExistingLiabilities": "Number of existing liabilities",
    "LiabilitiesTotal": "Total liabilities",
    "RefinanceLiabilities": "Liabilities to be refinanced",
    "DebtToIncome": "Debt-to-income ratio",
    "FreeCash": "Free cash after expenses",
    "NoOfPreviousLoansBeforeLoan": "Number of earlier loans with the lender",
    "AmountOfPreviousLoansBeforeLoan": "Amount of earlier loans",
    "PreviousEarlyRepaymentsCountBeforeLoan": "Earlier loans repaid early",
    "loan_to_income": "Loan size relative to income",
    "repay_proxy": "Repayment burden (amount / term / income)",
    "liabilities_to_income": "Liabilities relative to income",
    "employer_share": "Share of income from an employer",
    "welfare_share": "Share of income from social welfare",
    "pension_share": "Share of income from a pension",
    "NewCreditCustomer": "New customer of the lender",
    "VerificationType": "How income was verified (code)",
    "Country": "Country",
    "UseOfLoan": "Purpose of the loan (code)",
    "Education": "Education (code)",
    "EmploymentStatus": "Employment status (code)",
    "EmploymentDurationCurrentEmployer": "Time with current employer",
    "OccupationArea": "Occupation area (code)",
    "HomeOwnershipType": "Home ownership (code)",
}


def top_reasons(card, df: pd.DataFrame, k: int = 4) -> list[list[dict]]:
    """For each row, the k inputs pushing risk up most: label, band and the log-odds push."""
    contrib, bands = card.contributions(df), card.bands(df)
    out = []
    for i in df.index:
        row = contrib.loc[i].sort_values(ascending=False)
        out.append(
            [
                {"input": LABELS.get(c, c), "band": bands.loc[i, c], "effect": float(v)}
                for c, v in row.head(k).items()
                if v > 0
            ]
        )
    return out
