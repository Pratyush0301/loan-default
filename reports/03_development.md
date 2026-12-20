# Milestone 3: challenger, gates and calibration (development years only)

Development loans 2014-2017; the 2018 test year was not read.

## Boosting settings (mean validation log loss over both folds)

| Rounds | Leaves | Log loss |
|---|---|---|
| 100 | 8 | 0.5711 |
| 100 | 16 | 0.5707 (chosen) |
| 200 | 8 | 0.5751 |
| 200 | 16 | 0.5756 |
| 400 | 8 | 0.5751 |
| 400 | 16 | 0.5756 |

Chosen and reported on the same two folds, so slightly optimistic. Scorecard A uses C = 0.3 (as in Milestone 2).

## Gate 1: ranking

Boosting must beat both scorecard A and the lender's Rating by 0.01 AUC in both years.

| Year | Boosting | Scorecard A | Rating | Lender PD | Gap vs scorecard (95%) | Gap vs Rating (95%) | Gap vs lender PD |
|---|---|---|---|---|---|---|---|
| 2016 | 0.743 | 0.746 | 0.742 | 0.753 | -0.003 (-0.006 to +0.000) | +0.001 (-0.007 to +0.009) | -0.009 |
| 2017 | 0.757 | 0.747 | 0.737 | 0.750 | +0.010 (+0.007 to +0.013) | +0.020 (+0.015 to +0.024) | +0.006 |

**Gate 1: FAILED**: the scorecard is the headline model; boosting is reported as a challenger that did not clear the margin.

## Calibration under drift

Raw: fitted on all training years. Platt: model fitted on the earlier training years, then its risks recalibrated on the last training year. Level shift: model fitted on all training years, then all risks moved up or down so the average matches the last training year's default rate. Chosen by lowest mean validation log loss.

### Scorecard A

| Method | Year | AUC | Log loss | Calibration error | Mean predicted | Actual rate |
|---|---|---|---|---|---|---|
| raw | 2016 | 0.746 | 0.571 | 0.078 | 26.8% | 34.6% |
| raw | 2017 | 0.747 | 0.565 | 0.028 | 33.7% | 36.5% |
| platt | 2016 | 0.736 | 0.581 | 0.083 | 26.3% | 34.6% |
| platt | 2017 | 0.736 | 0.572 | 0.022 | 36.2% | 36.5% |
| shift | 2016 | 0.746 | 0.572 | 0.080 | 26.6% | 34.6% |
| shift | 2017 | 0.747 | 0.563 | 0.013 | 36.3% | 36.5% |

Mean log loss: raw 0.5680, platt 0.5765, shift 0.5675. **Chosen: shift.**

### Boosting

| Method | Year | AUC | Log loss | Calibration error | Mean predicted | Actual rate |
|---|---|---|---|---|---|---|
| raw | 2016 | 0.743 | 0.576 | 0.083 | 26.3% | 34.6% |
| raw | 2017 | 0.757 | 0.565 | 0.063 | 30.2% | 36.5% |
| platt | 2016 | 0.730 | 0.588 | 0.084 | 26.2% | 34.6% |
| platt | 2017 | 0.742 | 0.572 | 0.041 | 33.1% | 36.5% |
| shift | 2016 | 0.743 | 0.576 | 0.083 | 26.3% | 34.6% |
| shift | 2017 | 0.757 | 0.558 | 0.040 | 32.6% | 36.5% |

Mean log loss: raw 0.5707, platt 0.5796, shift 0.5672. **Chosen: shift.**

## Gate 2: is loss given default usable?

Defaulted development loans (issued up to 2017), principal recovered so far as a share of the exposure at default, by months since default at the snapshot:

| Months since default | Loans | Mean share recovered | Nothing recovered |
|---|---|---|---|
| 0-12 | 2,313 | 8.6% | 55% |
| 12-24 | 6,180 | 18.2% | 40% |
| 24-36 | 7,359 | 19.8% | 51% |
| 36-48 | 4,385 | 28.7% | 40% |
| 48-60 | 3,245 | 33.7% | 38% |
| 60-120 | 959 | 33.2% | 43% |

Rule: settled if the 36-48 and 48-60 month cohorts differ by at most 2% points. They differ by +5.0% points. **Gate 2: FAILED.**

Older cohorts also come from earlier loan years, so age and loan year are mixed. Recovery rises quickly in the first four years and then flattens (48-60 months 33.7%, 60-120 months 33.2%), but that was not the pre-set rule. Loss given default will therefore not be modelled: the site shows default probability, with a clearly labelled scenario loss the user can set.

For context only: the lender's own recorded loss-given-default field averages 0.67 on these loans (43,943 filled).
