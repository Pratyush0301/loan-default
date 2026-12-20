# Reading the 2018 result (written after the run; nothing was changed)

## Ranking
- The frozen scorecard scored AUC 0.698. It beat the lender's rating (+0.009, interval +0.003 to
  +0.014), was level with the lender's interest rate (+0.005, interval includes zero) and was
  clearly behind the lender's own probability of default (-0.012).
- The boosting challenger scored 0.725: +0.027 over the scorecard (interval +0.023 to +0.030) and
  +0.015 over the lender's probability of default. The pre-set rule made the scorecard the
  headline model, and it stays so: it is the explainable one, and choosing boosting now, after
  seeing this, would need a fresh test year that the data does not offer (only 2,703 loans issued in
  January 2019 have a full window). Boosting's lead is nevertheless a real finding.
- Every predictor fell against 2017: scorecard -0.049, rating -0.048, lender's probability of
  default -0.040, interest rate -0.053, boosting -0.032. So 2018 was harder to rank for all, not a
  failure specific to this model. Inside single countries ranking is weak (Estonia 0.59, Finland
  0.56, Spain 0.54); most of the AUC comes from telling countries apart.

## Probabilities
- Predicted risk averaged 32.8% against 27.0% actual: over-prediction by about 6 points, as expected
  because the model learned from years when 34-37% defaulted. Risk was over-predicted in every
  quarter and in nine of ten risk tenths, though the ordering held (tenth 1: 11.7%, tenth 10: 54.3%).
- The pre-set level shift made things slightly worse (calibration error 0.058, against 0.050
  unshifted), because it carried 2017's high rate into 2018. Fixing the level with the 2018
  outcomes brings the error to 0.014 with the same ranking: the model orders loans well enough, and
  needs recalibrating on recent outcomes. That diagnostic is not a model.
- The lender's own probability of default was well calibrated (26.8% predicted); it is re-estimated
  by the lender as it goes.

## Fairness (outcome differences, not a legal finding)
- At one decline rule, almost no Estonian loans are declined (0.1%) against 33.8% of Spanish and
  39.7% of Finnish loans. That follows real differences in default rates (17%, 42%, 50%).
- Within Finland, women (gender code 1) would be declined 63.2% of the time and men 32.5%, while
  their default rates were nearly equal (49.4% and 49.7%). Gender is not an input; the gap comes
  from new-customer status (99% of Finnish women against 61% of men) and number of existing
  liabilities (`04b_fairness_diagnostic.md`). This is a proxy effect and is the main fairness
  risk found. It is documented, not fixed.
- Age bands differ by 2.1x in decline rate; the oldest band is declined most (19.8%).

## Inputs
Use of loan, employment status and occupation area became the placeholder -1 for 70% of 2017
loans and all 2018 loans. The availability rule counted empty values only and missed this.
Dropping them changes the 2018 AUC by -0.002 (`04c_input_drift.md`), so they do not explain the
fall. Monitoring in Milestone 5 should check for constant or placeholder values.

## What this means for the project
A modest, honest model: it ranks better than the lender's rating, not better than the lender's own
probability of default, and needs recalibration to stay accurate as default rates move. That is
the case for the monitoring and recalibration work next.
