# Milestone 1: the data (Bondora, snapshot 2020-01-27)

134,529 rows, 134,529 unique loans, 112 columns. Issued 2009-02-28 to 2020-01-27.

Countries: EE 77,335, FI 32,650, ES 24,248, SK 296.

## Column groups

| Group | Columns | Use |
|---|---|---|
| application | 43 | model inputs (Milestone 2 chooses) |
| after_issue | 32 | excluded: happened after issue |
| lender_model | 12 | benchmarks only |
| loss | 8 | loss given default only (Milestone 4) |
| not_at_decision | 6 | excluded: investor funding, after the approval decision |
| identifiers_dropped | 5 | dropped, not stored |
| protected | 2 | fairness checks |
| id | 1 | key |
| snapshot | 1 | date of the file |
| issue_date | 1 | date |
| outcome | 1 | target date |

## Loans usable for the 12-month target

| Issue year | Loans | Observed 12 months | Defaulted within 12m | Ever defaulted |
|---|---|---|---|---|
| 2009 | 665 | 665 | 27.2% | 38.9% |
| 2010 | 1,157 | 1,157 | 23.8% | 37.8% |
| 2011 | 451 | 451 | 13.7% | 27.7% |
| 2012 | 454 | 454 | 7.3% | 20.9% |
| 2013 | 2,510 | 2,510 | 11.6% | 34.9% |
| 2014 | 7,455 | 7,455 | 28.4% | 54.4% |
| 2015 | 8,046 | 8,046 | 32.2% | 58.9% |
| 2016 | 10,514 | 10,514 | 34.6% | 57.5% |
| 2017 | 17,933 | 17,933 | 36.5% | 53.7% |
| 2018 | 25,103 | 25,103 | 27.0% | 36.5% |
| 2019 | 55,836 | 2,703 | 32.4% | 13.4% |
| 2020 | 4,405 | 0 | - | 0.0% |

From 2013 with a full window: **74,264 loans**, 30.8% defaulted within 12 months. Earlier loans are kept as history only (a different Bondora platform, few loans).

## What 'default' means in this file

- For 39,854 defaulted loans with a recorded start of arrears, default was dated 49 / 77 / 79 days (25th / median / 75th percentile) after the arrears began.

Worst lateness reached against whether a default date exists:

| Worst lateness (days) | No default date | Default date |
|---|---|---|
| never late | 45,446 | 10 |
| 1-7 | 23,714 | 24 |
| 8-15 | 6,199 | 70 |
| 16-30 | 6,601 | 189 |
| 31-60 | 7,171 | 766 |
| 61-90 | 2,242 | 1,623 |
| 91-120 | 70 | 1,992 |
| 121-150 | 33 | 1,905 |
| 151-180 | 31 | 1,654 |
| 180+ | 107 | 34,682 |

Loans with a default date but status Current: 121; Repaid: 5,683 (arrears that were later cleared or settled).

A definition is **inferred, not documented**: the file has no data dictionary. The table shows what the default date separates; it is reported so the target can be judged, not assumed.

## Quality checks (counted, nothing removed)

| Check | Loans |
|---|---|
| default before issue | 0 |
| default after snapshot | 0 |
| issued after snapshot | 0 |
| age outside 18-100 | 53 |
| amount not positive | 0 |
| applied amount not positive | 0 |
| loan duration outside 1-120 months | 0 |
| monthly payment not positive | 3,627 |
| total income negative | 0 |
| debt to income above 100 | 2 |
| debt to income negative | 0 |

## Missing values by issue year (model-input fields missing over 5% in some year)

| Field | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|---|---|
| MonthlyPayment | 69% | 31% | 0% | 0% | 0% | 0% | 0% | 0% |
| NrOfDependants | 0% | 3% | 0% | 7% | 70% | 100% | 100% | 100% |
| EmploymentPosition | 2% | 1% | 0% | 0% | 70% | 100% | 100% | 100% |
| WorkExperience | 0% | 0% | 0% | 0% | 70% | 100% | 100% | 100% |
| PreviousRepaymentsBeforeLoan | 0% | 0% | 0% | 0% | 0% | 49% | 52% | 46% |
| PreviousEarlyRepaymentsBefoleLoan | 0% | 0% | 0% | 0% | 0% | 69% | 98% | 98% |
| CreditScoreEsMicroL | 98% | 78% | 73% | 75% | 27% | 0% | 0% | 0% |
| CreditScoreEsEquifaxRisk | 98% | 78% | 73% | 75% | 77% | 94% | 100% | 100% |
| CreditScoreFiAsiakasTietoRiskGrade | 94% | 82% | 70% | 82% | 86% | 74% | 71% | 72% |
| CreditScoreEeMini | 96% | 54% | 57% | 43% | 38% | 32% | 49% | 50% |
| Rating_V0 | 5% | 71% | 100% | 100% | 100% | 100% | 100% | 100% |
| Rating_V1 | 95% | 29% | 6% | 100% | 100% | 100% | 100% | 100% |
| Rating_V2 | 0% | 4% | 0% | 29% | 100% | 100% | 100% | 100% |
| EL_V0 | 5% | 71% | 100% | 100% | 100% | 100% | 100% | 100% |
| EL_V1 | 95% | 29% | 6% | 100% | 100% | 100% | 100% | 100% |

## Privacy

Identifier-like columns (LoanNumber, UserName, DateOfBirth, City, County) are not written to the processed file. The processed file stays under `data/` (not in git).
