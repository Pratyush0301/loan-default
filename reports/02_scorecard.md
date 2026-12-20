# Milestone 2: scorecard benchmark (development years only)

Development loans 2014-2017: 43,948. The 2018 test year was not read (the code cannot reach it).

## Input availability rule

A field must be at most 5% empty in every issue year 2014-2018 (a property of the inputs, decided without looking at outcomes).

| Field | Worst year's empty share | Result |
|---|---|---|
| AppliedAmount | 0% (year 2014) | used |
| LoanDuration | 0% (year 2014) | used |
| IncomeTotal | 0% (year 2014) | used |
| ExistingLiabilities | 0% (year 2014) | used |
| LiabilitiesTotal | 0% (year 2014) | used |
| RefinanceLiabilities | 0% (year 2014) | used |
| DebtToIncome | 0% (year 2014) | used |
| FreeCash | 0% (year 2014) | used |
| NrOfDependants | 100% (year 2018) | dropped |
| NoOfPreviousLoansBeforeLoan | 0% (year 2014) | used |
| AmountOfPreviousLoansBeforeLoan | 0% (year 2014) | used |
| PreviousRepaymentsBeforeLoan | 49% (year 2018) | dropped |
| PreviousEarlyRepaymentsBefoleLoan | 69% (year 2018) | dropped |
| PreviousEarlyRepaymentsCountBeforeLoan | 0% (year 2014) | used |
| CreditScoreEeMini | 57% (year 2015) | dropped |
| NewCreditCustomer | 0% (year 2014) | used |
| VerificationType | 0% (year 2014) | used |
| Country | 0% (year 2014) | used |
| UseOfLoan | 0% (year 2014) | used |
| Education | 0% (year 2014) | used |
| EmploymentStatus | 0% (year 2014) | used |
| EmploymentDurationCurrentEmployer | 3% (year 2014) | used |
| EmploymentPosition | 100% (year 2018) | dropped |
| WorkExperience | 100% (year 2018) | dropped |
| OccupationArea | 0% (year 2014) | used |
| HomeOwnershipType | 0% (year 2014) | used |
| CreditScoreEsMicroL | 78% (year 2014) | dropped |
| CreditScoreEsEquifaxRisk | 94% (year 2018) | dropped |
| CreditScoreFiAsiakasTietoRiskGrade | 86% (year 2017) | dropped |
| loan_to_income | 0% (year 2018) | used |
| repay_proxy | 0% (year 2018) | used |
| liabilities_to_income | 0% (year 2018) | used |
| employer_share | 0% (year 2018) | used |
| welfare_share | 0% (year 2018) | used |
| pension_share | 0% (year 2018) | used |

**Inputs used (17 numeric, 9 categorical):** AppliedAmount, LoanDuration, IncomeTotal, ExistingLiabilities, LiabilitiesTotal, RefinanceLiabilities, DebtToIncome, FreeCash, NoOfPreviousLoansBeforeLoan, AmountOfPreviousLoansBeforeLoan, PreviousEarlyRepaymentsCountBeforeLoan, loan_to_income, repay_proxy, liabilities_to_income, employer_share, welfare_share, pension_share, NewCreditCustomer, VerificationType, Country, UseOfLoan, Education, EmploymentStatus, EmploymentDurationCurrentEmployer, OccupationArea, HomeOwnershipType.

Fields excluded by judgement, with reasons, are in `config/bondora.yaml`. Age and gender are not inputs in the headline model.

## Scorecard results (validation years)

Bins per number: 8; rare categories (under 1%) grouped as 'other'; penalty strength C chosen by mean validation log loss over the two folds (chosen and reported on the same folds, so slightly optimistic).

### A: application fields only (headline)

Chosen C = 0.3 (mean log loss by C: 0.003: 0.5742, 0.01: 0.5707, 0.03: 0.5699, 0.1: 0.5683, 0.3: 0.5680)

| Valid year | Loans | Default rate | AUC | Log loss | Brier | Calibration error | Mean predicted |
|---|---|---|---|---|---|---|---|
| 2016 | 10,514 | 34.6% | 0.746 | 0.571 | 0.192 | 0.078 | 26.8% |
| 2017 | 17,933 | 36.5% | 0.747 | 0.565 | 0.190 | 0.028 | 33.7% |

### B: A plus the lender's interest rate

Chosen C = 0.01 (mean log loss by C: 0.003: 0.5625, 0.01: 0.5612, 0.03: 0.5619, 0.1: 0.5618, 0.3: 0.5619)

| Valid year | Loans | Default rate | AUC | Log loss | Brier | Calibration error | Mean predicted |
|---|---|---|---|---|---|---|---|
| 2016 | 10,514 | 34.6% | 0.758 | 0.556 | 0.186 | 0.060 | 28.5% |
| 2017 | 17,933 | 36.5% | 0.755 | 0.566 | 0.189 | 0.055 | 31.0% |

### S: A plus age, marital status, language (sensitivity)

Chosen C = 0.3 (mean log loss by C: 0.003: 0.5700, 0.01: 0.5687, 0.03: 0.5679, 0.1: 0.5670, 0.3: 0.5668)

| Valid year | Loans | Default rate | AUC | Log loss | Brier | Calibration error | Mean predicted |
|---|---|---|---|---|---|---|---|
| 2016 | 10,514 | 34.6% | 0.748 | 0.569 | 0.191 | 0.076 | 27.0% |
| 2017 | 17,933 | 36.5% | 0.748 | 0.565 | 0.190 | 0.032 | 33.3% |

## The lender's own scores on the same loans

| Valid year | Predictor | Loans | AUC | Log loss | Calibration error | Mean predicted |
|---|---|---|---|---|---|---|
| 2016 | Rating (AA best to HR worst) | 10,514 | 0.742 | - | - | - |
| 2016 | Interest rate | 10,514 | 0.759 | - | - | - |
| 2016 | Lender's probability of default | 10,514 | 0.753 | 0.554 | 0.049 | 29.7% (actual 34.6%) |
| 2017 | Rating (AA best to HR worst) | 17,933 | 0.737 | - | - | - |
| 2017 | Interest rate | 17,933 | 0.746 | - | - | - |
| 2017 | Lender's probability of default | 17,933 | 0.750 | 0.571 | 0.067 | 29.8% (actual 36.5%) |

## Scorecard A against the lender's rating (same loans, 95% paired bootstrap interval)

| Valid year | Loans rated | A | Rating | Gap (A - Rating) | 95% interval |
|---|---|---|---|---|---|
| 2016 | 10,514 | 0.746 | 0.742 | +0.004 | -0.004 to +0.012 |
| 2017 | 17,933 | 0.747 | 0.737 | +0.009 | +0.005 to +0.014 |

Intervals treat loans as independent; repeat borrowers make them somewhat too narrow.
