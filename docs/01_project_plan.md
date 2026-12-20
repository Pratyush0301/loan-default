# Project plan: loan default risk, calibration and expected loss (2026-12-20)

## Goal
Show how a lender could decide which loans to approve, using default probabilities that can be
trusted, with the evidence a risk team and a regulator would ask for. Not a lending tool: a
research demonstration on one old, high-risk lender's data.

## Data and rules
Bondora loans, IEEE DataPort copy, 134,529 loans issued 2009 to January 2020 (Estonia, Finland,
Spain, Slovakia). Nothing paid. Data stays out of git. Public pages show aggregates and a scorer
for typed-in values only, never loan rows; they credit Bondora and IEEE DataPort and say the use is
non-commercial research. Licence risk is described in `00_data_feasibility.md`.

## Decisions, with alternatives and limits
| Decision | Why | Alternatives | Limit |
|---|---|---|---|
| Target: default within 12 months of issue | matches how origination risk is judged; most defaults occur by month 14 | ever-default (biased by loan age), survival model | ignores later defaults; default definition unconfirmed |
| Only loans with a full 12 months observed (issued to 2019-01-27) | avoids counting unfinished loans as good | include all | drops the 57,500 loans issued after January 2019 (43% of the file; found in Milestone 1) |
| Application-time fields only | no leakage from what happened after issue | use balances, status | excluded fields listed in M1 |
| Split by issue date | a lender scores the future, not a random sample | random split | one economic period |
| Scorecard logistic regression as benchmark | what banks trust and can explain | none | weaker fit |
| Gradient boosting as challenger | usual best performer | neural nets | harder to explain |
| Bondora's own rating as second benchmark | the model to beat in practice | none | partly built into the interest rate |
| Calibration before accuracy | a "10% risk" must mean about 10% | raw scores | needs enough loans per band |
| Expected loss only if recoveries are usable | otherwise it would be guesswork | scenario loss | see gate 2 |

## Pre-registered rules (fixed before any model is fitted)
- **Splits:** train on loans issued 2013 to 2015 and validate on 2016; then train to 2016 and
  validate on 2017 (development, repeated as needed). **Test: loans issued in 2018**, run once
  after freezing, with hashes and a lock file as in the maize project.
  *Disclosure:* the feasibility check already scored one untuned model on 2017 to January 2019, so
  the test is not pristine. It is guarded by never tuning on it.
- **Main measure:** AUC, plus log loss and calibration error. Differences get year-bootstrap
  intervals.
- **Gate 1 (ranking):** the boosting model counts as better only if its development AUC beats both
  the scorecard and Bondora's rating by at least 0.01 in both validation years. If not, the
  scorecard is the headline model and the report says so.
- **Gate 2 (loss):** loss given default is modelled only if, for loans that defaulted at least
  36 months before the snapshot, recoveries look settled (stable share of principal recovered).
  Otherwise the site shows probability of default only, with a labelled scenario loss.
- **No retuning after the test.** Weak results are reported as they are.

## Milestones (each starts on approval)
1. **Data and cleaning:** load, check ids, dates and fields, write the data dictionary I can
   support, list excluded after-the-fact fields, confirm the default definition as far as the
   data allows. Report 01.
2. **Features, splits and scorecard:** build application-time features with a per-dataset column
   map in config (so an India dataset needs only a new map), freeze the design, fit the benchmark.
3. **Development models and gates:** boosting against benchmarks, calibration (isotonic or
   Platt, chosen on development), gate 1, gate 2 check. Report 03.
4. **Freeze and test:** single locked run on 2018; reason codes for every score; fairness checks
   by age band, gender and country (differences in approval and default rates, not a legal claim);
   loss given default if gate 2 passes. Report 04.
5. **Business layer:** approval-cutoff simulator (defaults avoided against interest income lost,
   from user-set margin and loss rate, with defaults clearly labelled as assumptions), portfolio
   monitoring (stability of inputs and scores between loan years, label-free as in the earlier
   monitoring project) and a short model document: purpose, data, limits, when to retrain.
6. **API and website:** portfolio view by year and risk band, scorer for a typed-in loan with
   reasons, cutoff simulator, track record, limits and licence page. No loan rows.
7. **Deployment on free hosting:** one container, rate limit, no stored user data (proposed
   publishing only after approval, as before).
8. **README, final report, Word interview guide (with deployment points) and GitHub** (asking
   before anything is pushed).

## Corrections after Milestone 1 (2026-12-20)
- The 12-month window leaves **74,264 loans** issued 2013 to January 2019 (30.8% defaulted), not
  the larger count first assumed. 2018 (the test) has 25,103 loans, 27.0% defaulted.
- 2013 is small (2,510 loans, 11.6% default) and unlike later years, so development uses 2014 to
  2017 (validate 2016, then 2017).
- Fields that stop being filled in after 2017 (dependants, employment position, work experience)
  and the sparse credit-bureau scores cannot be inputs, since the test year would lack them.
  The old rating versions are empty in later years, so the plain `Rating` field is the benchmark.
- Bondora's default date falls a median 77 days after arrears begin, consistent with a 60+ day
  rule but not documented; the report says so.

## What would count as success
Honest evidence, not a headline: calibrated probabilities that hold on 2018 loans, a clear
statement of how much the model adds over the lender's rating, a tested monitoring check, and a
working demo a risk manager can follow. A small or zero accuracy gain is an acceptable, reported
result.

## Risks
Licence of the underlying data; data ending in January 2020; one lender; high default level;
loss data possibly unusable; the benchmark rating partly sits inside the interest rate.
