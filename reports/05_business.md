# Milestone 5: cutoff economics, monitoring and recalibration

## Approval cutoff, 2018 loans

25,103 loans issued in 2018 (0 dropped for a missing amount, rate or term), 27.0% defaulted within 12 months. The riskiest share by each ranking is declined; the rest are approved. Profit over the first 12 months uses the scheduled balance, the loan's interest rate, a funding cost of 3% and a loss of 67% of the exposure on a default (exposure at default averages 89% of the amount in the data). Interest earned before a default and anything after month 12 are ignored. **The loss and funding cost are assumptions**, not model output.

| Decline share | Loans approved | Default rate among approved | Defaults avoided | Good loans declined | Profit per applicant |
|---|---|---|---|---|---|
| 0% | 25,103 | 27.0% | 0% | 0% | -21 EUR |
| 10% | 22,593 | 24.0% | 20% | 6% | +19 EUR |
| 20% | 20,082 | 21.2% | 37% | 14% | +34 EUR |
| 30% | 17,572 | 18.8% | 51% | 22% | +42 EUR |
| 40% | 15,062 | 16.9% | 62% | 32% | +49 EUR |
| 50% | 12,551 | 15.5% | 71% | 42% | +42 EUR |

Best decline share and profit per applicant by ranking (same assumptions):

| Ranking | Best decline share | Profit per applicant at best | Profit per applicant, approve all |
|---|---|---|---|
| Frozen scorecard | 34% | +55 EUR | -21 EUR |
| Scorecard risk plus price (expected profit) | 27% | +49 EUR | -21 EUR |
| Boosting challenger | 32% | +72 EUR | -21 EUR |
| Lender's rating | 24% | +25 EUR | -21 EUR |
| Lender's probability of default | 34% | +33 EUR | -21 EUR |
| Random order | 69% | +4 EUR | -21 EUR |

How the best decline share (frozen scorecard) moves with the assumed loss and funding cost:

| Loss given default | funding 0% | funding 2% | funding 4% | funding 6% | funding 8% |
|---|---|---|---|---|---|
| 40% | 1% | 1% | 1% | 1% | 9% |
| 50% | 9% | 10% | 15% | 15% | 34% |
| 60% | 34% | 34% | 34% | 34% | 34% |
| 67% | 34% | 34% | 34% | 34% | 49% |
| 75% | 34% | 34% | 34% | 49% | 63% |
| 85% | 34% | 49% | 49% | 65% | 70% |
| 100% | 49% | 63% | 70% | 70% | 70% |

## Drift monitoring (no outcomes needed)

Each quarter of new loans is compared with the 2014-2017 loans the scorecard learned from, using population stability index (PSI): under 0.1 stable, 0.1-0.25 moderate, over 0.25 significant (conventional rules of thumb). Loans issued in 2019 have no 12-month outcome yet; they can still be monitored.

| Quarter | Loans | Mean predicted risk | Score PSI vs training | Score PSI vs previous quarter | Inputs significant | Inputs moderate | Input flags |
|---|---|---|---|---|---|---|---|
| 2018Q1 | 5,024 | 30.9% | 0.28 (significant) | nan | 18 | 6 | 9 |
| 2018Q2 | 5,271 | 30.2% | 0.31 (significant) | 0.00 | 16 | 7 | 9 |
| 2018Q3 | 5,967 | 31.6% | 0.31 (significant) | 0.01 | 16 | 4 | 9 |
| 2018Q4 | 8,841 | 36.4% | 0.16 (moderate) | 0.11 | 15 | 6 | 10 |
| 2019Q1 | 9,090 | 37.1% | 0.17 (moderate) | 0.00 | 15 | 6 | 10 |
| 2019Q2 | 10,832 | 38.9% | 0.15 (moderate) | 0.02 | 17 | 4 | 10 |
| 2019Q3 | 16,856 | 46.4% | 0.36 (significant) | 0.15 | 16 | 3 | 10 |
| 2019Q4 | 19,058 | 42.3% | 0.22 (moderate) | 0.09 | 16 | 2 | 10 |
| 2020Q1 | 4,405 | 39.6% | 0.22 (moderate) | 0.06 | 16 | 3 | 10 |

Inputs flagged in 2018Q4: RefinanceLiabilities: constant, DebtToIncome: constant, FreeCash: constant, PreviousEarlyRepaymentsCountBeforeLoan: constant, employer_share: constant, welfare_share: constant, pension_share: constant, UseOfLoan: placeholder, EmploymentStatus: placeholder, OccupationArea: placeholder.

Inputs flagged in 2019Q4: RefinanceLiabilities: constant, DebtToIncome: constant, FreeCash: constant, PreviousEarlyRepaymentsCountBeforeLoan: constant, employer_share: constant, welfare_share: constant, pension_share: constant, UseOfLoan: placeholder, EmploymentStatus: placeholder, OccupationArea: placeholder.

Largest input shifts in 2019Q4: EmploymentStatus 6.70, employer_share 6.13, DebtToIncome 5.94, FreeCash 5.94, UseOfLoan 5.87. Flags in that quarter: RefinanceLiabilities: constant, DebtToIncome: constant, FreeCash: constant, PreviousEarlyRepaymentsCountBeforeLoan: constant, employer_share: constant, welfare_share: constant, pension_share: constant, UseOfLoan: placeholder, EmploymentStatus: placeholder, OccupationArea: placeholder.

## Recalibrating when outcomes arrive late

A 12-month default is only known 12 months after issue. At the start of each 2018 quarter the newest usable outcomes are from loans issued 4 to 7 quarters earlier. 'Lagged shift' moves risks so their average matches the default rate of that cohort; 'oracle' uses the quarter's own outcomes (not available in practice).

| Quarter | Actual | Frozen model | Lagged shift | Unshifted | Oracle | 
|---|---|---|---|---|---|
| 2018Q1 | 28.1% | 30.9% | 32.8% | 30.1% | 28.1% |
| 2018Q2 | 25.0% | 30.2% | 32.0% | 29.4% | 25.0% |
| 2018Q3 | 25.1% | 31.6% | 33.0% | 30.8% | 25.1% |
| 2018Q4 | 28.9% | 36.4% | 36.4% | 35.5% | 28.9% |

Calibration error over the four quarters (mean): frozen 0.056, lagged 0.068, raw 0.049, oracle 0.017.
