# Model document: 12-month default risk scorecard (research demonstration)

Version: Bondora data to 27 January 2020; model frozen 2026-12-20 (`config/model_frozen.json`).

## Purpose and intended use
Rank loan applications by the chance of default within 12 months and show, under stated assumptions,
what an approval cutoff would have meant for profit. A research demonstration of method, not a lending
tool. **Not for decisions about real people or real credit.**

## Data
Bondora peer-to-peer loans (Estonia, Finland, Spain, Slovakia), IEEE DataPort copy, 134,529 loans issued
2009-2020. Used: 43,948 loans issued 2014-2017 for development, 25,103 loans issued in 2018 for the one
locked test. Only loans with a full 12-month window are used. Licence position is unclear beyond the
uploader's CC BY 4.0 label; only aggregates and a scorer are published. Credit: Bondora; IEEE DataPort.

## Target
Default within 12 months of issue. Bondora gives no definition; the default date falls a median
77 days after arrears begin, consistent with a 60+ day rule.

## Model
Logistic regression on 26 application-time inputs, numbers cut into 8 bands, rare categories grouped,
plus a shift of the overall level to the last training year's default rate. Age, gender, language and
marital status are not inputs. Each score comes with additive reasons (log-odds against a typical
applicant). A boosting model was built as a challenger and is not the headline.

## Performance (2018 test, higher AUC is better)
Scorecard 0.698; lender's rating 0.689; lender's interest rate 0.693; lender's own probability of
default 0.710; boosting challenger 0.725. Predicted risk averaged 32.8% against 27.0% actual: the
ranking held but the level was too high, because default rates fell after the training years.

## Fairness
Gender and age are not inputs, yet at one decline rule Finnish women would be declined 63% of the time and
Finnish men 33%, with equal default rates, through new-customer status and existing liabilities.
Declines differ strongly by country, following real default differences. Documented, not corrected.

## Known limits
Old data (to January 2020); one lender with high default rates; weak ranking inside a country;
probabilities need recalibrating as default rates move; loss given default not modelled (recoveries
still arriving after five years), so profit figures rest on a user-set assumption; ten inputs carried
no information from 2018 on; results do not transfer to banks or other countries.

## Monitoring and when to retrain (proposed thresholds, not validated)
- Any input constant or a placeholder for over half (or 95%) of a quarter's loans: investigate.
- Score PSI against the previous quarter above 0.10 in two quarters running: review the loan mix.
- Calibration error above 0.03 on the newest cohort with known outcomes: recalibrate.
- Five or more inputs flagged: retrain or drop the inputs before using the model.
Outcomes arrive 12 months late, so recalibration lags; a faster signal is worth testing.

## Reproducing
`scripts/m1_report.py` to `m5_business.py`; `scripts/m4_test.py check` verifies hashes and predictions.
