# Milestone 4: the 2018 test (run once)

Trained on 43,948 loans issued 2014-2017; tested on 25,103 loans issued in 2018 (27.0% defaulted within 12 months). Specification frozen beforehand (`config/model_frozen.json`).

## Headline

| Predictor | AUC | Log loss | Calibration error | Mean predicted | Actual |
|---|---|---|---|---|---|
| Scorecard A, frozen (level-shifted) | 0.698 | 0.544 | 0.058 | 32.8% | 27.0% |
| Scorecard A, unshifted (for information) | 0.698 | 0.542 | 0.050 | 32.0% | 27.0% |
| Boosting challenger, frozen (level-shifted) | 0.725 | 0.528 | 0.050 | 32.1% | 27.0% |
| Lender's own probability of default | 0.710 | 0.533 | 0.030 | 26.8% | 27.0% |
| Lender's rating | 0.689 | - | - | - | - |
| Lender's interest rate | 0.693 | - | - | - | - |
| Constant: the training default rate | 0.500 | 0.594 | 0.068 | 33.9% | 27.0% |
| Scorecard A, level fixed with these outcomes (diagnostic only) | 0.698 | 0.535 | 0.014 | 27.0% | 27.0% |

## Differences in AUC (95% paired bootstrap)

| Comparison | Gap | 95% interval |
|---|---|---|
| Scorecard A minus lender's rating | +0.009 | +0.003 to +0.014 |
| Scorecard A minus lender's probability of default | -0.012 | -0.017 to -0.006 |
| Scorecard A minus lender's interest rate | +0.005 | -0.000 to +0.010 |
| Boosting minus scorecard A | +0.027 | +0.023 to +0.030 |

Intervals treat loans as independent; repeat borrowers make them somewhat too narrow.

## Probabilities against outcomes, by risk tenth (frozen scorecard)

| Tenth | Loans | Mean predicted | Actual default rate |
|---|---|---|---|
| 1 | 2,511 | 11.9% | 11.7% |
| 2 | 2,510 | 16.2% | 13.7% |
| 3 | 2,510 | 19.3% | 14.1% |
| 4 | 2,510 | 22.5% | 18.1% |
| 5 | 2,511 | 26.3% | 19.8% |
| 6 | 2,510 | 30.9% | 24.0% |
| 7 | 2,510 | 36.8% | 30.0% |
| 8 | 2,510 | 44.1% | 38.0% |
| 9 | 2,510 | 53.8% | 46.7% |
| 10 | 2,511 | 66.5% | 54.3% |

## By quarter of issue

| Quarter | Loans | Mean predicted | Actual | AUC |
|---|---|---|---|---|
| 2018Q1 | 5,024 | 30.9% | 28.1% | 0.693 |
| 2018Q2 | 5,271 | 30.2% | 25.0% | 0.685 |
| 2018Q3 | 5,967 | 31.6% | 25.1% | 0.681 |
| 2018Q4 | 8,841 | 36.4% | 28.9% | 0.717 |

## Fairness checks

Illustration of a decision rule fixed beforehand: decline a loan if its risk is at or above 56.3% (the 80th percentile of training risk). Age, gender and language were not model inputs. 'False decline' is the share of loans that did not default but would have been declined. Gender and language are numeric codes whose meaning is not documented in the file. Groups under 200 loans are pooled. These are differences in outcomes, not a legal finding.

### Country

| Group | Loans | Default rate | Mean predicted | Declined | False decline | Default rate if approved | AUC |
|---|---|---|---|---|---|---|---|
| EE | 16,946 | 16.9% | 23.9% | 0.1% | 0.0% | 16.9% | 0.586 |
| ES | 1,625 | 41.7% | 52.4% | 33.8% | 32.8% | 40.8% | 0.538 |
| FI | 6,532 | 49.7% | 51.1% | 39.7% | 35.4% | 46.1% | 0.560 |

Largest to smallest decline rate among groups of 500+ loans: 611.8x.

### Age band

| Group | Loans | Default rate | Mean predicted | Declined | False decline | Default rate if approved | AUC |
|---|---|---|---|---|---|---|---|
| 25-34 | 6,087 | 26.1% | 30.7% | 9.5% | 5.1% | 22.5% | 0.684 |
| 35-44 | 6,881 | 25.3% | 31.4% | 10.1% | 6.3% | 22.1% | 0.706 |
| 45-54 | 5,700 | 24.7% | 33.1% | 13.3% | 9.7% | 21.6% | 0.700 |
| 55+ | 4,948 | 32.2% | 37.0% | 19.8% | 13.8% | 27.1% | 0.702 |
| under 25 | 1,487 | 31.0% | 33.3% | 9.8% | 4.8% | 27.2% | 0.628 |

Largest to smallest decline rate among groups of 500+ loans: 2.1x.

### Gender code

| Group | Loans | Default rate | Mean predicted | Declined | False decline | Default rate if approved | AUC |
|---|---|---|---|---|---|---|---|
| 0.0 | 21,504 | 25.9% | 30.6% | 9.4% | 5.9% | 23.1% | 0.693 |
| 1.0 | 3,229 | 31.9% | 45.3% | 31.5% | 21.9% | 22.3% | 0.725 |
| 2.0 | 370 | 50.0% | 52.4% | 33.5% | 36.2% | 52.0% | 0.471 |

Largest to smallest decline rate among groups of 500+ loans: 3.4x.

### Language code

| Group | Loans | Default rate | Mean predicted | Declined | False decline | Default rate if approved | AUC |
|---|---|---|---|---|---|---|---|
| 1 | 14,209 | 16.1% | 23.8% | 0.1% | 0.1% | 16.1% | 0.587 |
| 3 | 2,683 | 21.4% | 24.6% | 0.1% | 0.1% | 21.3% | 0.582 |
| 4 | 6,454 | 49.8% | 51.1% | 39.7% | 35.5% | 46.2% | 0.560 |
| 6 | 1,611 | 41.8% | 52.3% | 33.5% | 32.2% | 40.8% | 0.541 |
| other (small groups) | 146 | 30.8% | 42.7% | 26.0% | 22.8% | 27.8% | nan |

Largest to smallest decline rate among groups of 500+ loans: 513.2x.

### Gender code within country

Country drives most of the difference above, so the same comparison inside each country:

| Country | Gender code | Loans | Default rate | Declined | False decline |
|---|---|---|---|---|---|
| EE | 0.0 | 15,406 | 17.1% | 0.1% | 0.0% |
| EE | 1.0 | 1,538 | 15.1% | 0.1% | 0.1% |
| ES | 0.0 | 1,096 | 41.2% | 34.3% | 32.8% |
| ES | 2.0 | 368 | 50.3% | 33.7% | 36.6% |
| FI | 0.0 | 5,002 | 49.7% | 32.5% | 28.6% |
| FI | 1.0 | 1,530 | 49.4% | 63.2% | 57.8% |

## Example reason codes (an invented applicant, not a real loan)

Estimated 12-month default risk: **40.1%**. Inputs pushing risk up most (log-odds, against a typical applicant):

- Country: FI (+0.44)
- Liabilities relative to income: (0.915, inf] (+0.29)
- New customer of the lender: True (+0.15)
- Loan term (months): (24.0, 36.0] (+0.12)
