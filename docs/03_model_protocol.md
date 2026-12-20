# Model protocol (fixed in Milestone 2, before any challenger model is fitted)

## Inputs
- Headline set A: 17 numeric and 9 categorical application-time fields that pass the availability
  rule (at most 5% empty in every issue year 2014-2018). The list is in `reports/02_scorecard.md`.
- Not inputs: age, gender, marital status, language (kept for fairness checks), the lender's
  rating, interest rate and own risk estimates, anything after issue.
- Variant B adds the interest rate; variant S adds age, marital status and language. Both are
  reported only as labelled sensitivities, never as the headline.

## Splits
Development loans issued 2014-2017 with a full 12-month window. Folds: train 2014-15 / validate
2016, then train 2014-16 / validate 2017. The test year 2018 is unreachable in code until the
single locked run in Milestone 4. Its default rate (27.0%) appears in the Milestone 1 table, so the
fall from 36.5% in 2017 is known; no choice may be made on it.

## Benchmarks
Scorecard A (logistic regression on 8 bands per number, rare categories grouped, C chosen by log
loss) and the lender's `Rating`. Also reported, because they turned out stronger: the lender's
own probability of default and its interest rate.

## Gate 1 (unchanged from the plan)
A challenger counts as better only if its development AUC beats **both scorecard A and the Rating**
by at least 0.01 in **both** validation years. Beating the lender's probability of default is
reported but is not part of the gate.

## Calibration under drift (to settle in Milestone 3, using development years only)
Default rates rose from 28% (2014) to 36.5% (2017), so a model trained on earlier years
under-predicts: scorecard A predicted 26.8% against 34.6% in 2016. Milestone 3 compares leaving
probabilities as they are with recalibrating on the most recent training year, choosing by
validation log loss.

## Milestone 3 addendum (decisions from development years, 2026-12-20)
- **Gate 1 failed.** Boosting (100 rounds, 16 leaves) scored 0.743 in 2016 against 0.746 for scorecard
  A, and +0.010 ahead in 2017. It beat the Rating by 0.001 and 0.020. It did not lead by 0.01 over both
  benchmarks in both years, so **scorecard A is the headline model**. Boosting stays as a
  reported challenger. Its lead grew with more training data (15,000 to 26,000 loans), which is
  noted but does not change the rule.
- **Calibration: level shift.** After fitting on all training years, risks are moved on the logit
  scale so their average matches the last training year's default rate. It had the lowest
  validation log loss for both models. Platt recalibration was worse. It reduces but does not remove
  the lag in a rising-default period (2016 still under-predicted by 8 points).
- **Expected consequence for the test:** the final fit ends in 2017 (default rate 36.5%), while
  2018 loans defaulted at 27.0% (known from Milestone 1). The frozen model is therefore expected to
  over-predict 2018. This will be reported as found, not fixed; the response to drift is the
  monitoring and recalibration work in Milestone 5.
- **Gate 2 failed.** Recovery cohorts aged 36-48 and 48-60 months differ by 5.0 points (rule: at
  most 2). Loss given default is not modelled. Recovery appears to flatten near one third of
  exposure after four years, close to the lender's own loss-given-default field (0.67); the
  cutoff simulator will use a scenario loss that the user can change, defaulting to that value,
  labelled as an assumption.

## Milestone 4 addendum (the locked run, 2026-12-20)
Run once on 25,103 loans issued in 2018; hashes in `config/model_frozen.json`, lock in
`config/test_run.lock`, `check` reproduces all predictions. Results: `reports/04_test.md`; reading,
fairness and input-drift notes: `04a`, `04b`, `04c`. The model is not to be retuned or switched.
Two things found after the run that the design did not anticipate: the availability rule missed
placeholder values, and the rule for judging fairness missed a gender gap that arises inside one
country through new-customer status. Both go into the next version's checks.
