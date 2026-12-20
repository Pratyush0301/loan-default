# Final report

## Question
How well can a loan's default within 12 months be predicted from what is known at application, and
what would an approval cutoff have meant for a lender's profit? Data: Bondora peer-to-peer loans
(Estonia, Finland, Spain, Slovakia), 134,529 loans issued 2009 to January 2020 (IEEE DataPort copy).

## Findings
1. **Default is predictable, with a modest ceiling.** Scorecard test AUC 0.698 on 2018 loans
   (`04_test.md`), against 0.689 for the lender's rating and 0.710 for the lender's own default
   estimate. The gap to the rating is small (+0.009, 95% range 0.003 to 0.014).
2. **A more flexible model was better but not adopted.** Boosting reached 0.725 on test but had not
   beaten the scorecard by the pre-set 0.01 in both validation years (`03_development.md`).
3. **Calibration drifts.** Default rates rose from 28% (2014) to 36.5% (2017) and fell to 27% (2018);
   the model predicted 32.8%. The level shift fitted on 2017 made it slightly worse on 2018 (log loss 0.544 against 0.542 unshifted).
4. **A cutoff is worth real money under assumptions.** On 2018 loans, approving everyone loses about
   21 EUR per applicant over 12 months (67% loss, 3% funding cost); declining the riskiest 34% by the
   scorecard gives +55 EUR, with the lender's rating +25 EUR (`05_business.md`). The best cutoff swings
   from 1% to 70% declined as the assumed loss goes from 40% to 100%.
5. **Fairness is not automatic.** Gender and age are not inputs, yet at one decline rule Finnish
   women are declined 63% against 33% for men at equal default rates (`04b_fairness_diagnostic.md`).
6. **Drift is visible without outcomes.** Nine of 26 inputs were already constant or placeholder in
   the first 2018 quarter (`04c_input_drift.md`, `05_business.md`).

## Decisions set before looking at the answer
| Decision | Outcome |
|---|---|
| Boosting adopted only if it beats the scorecard and the rating by 0.01 AUC in both validation years | Not met; scorecard kept |
| Loss given default modelled only if recoveries had settled (gap under 2 points between age groups) | Not met (5.0 points); scenario loss used instead |
| Test year 2018 opened once, files hashed and locked | Done; `m4_test.py check` reproduces 25,103 predictions |

## What went wrong and was fixed
- The plan said about 6,000 loans were lost to the 12-month window; the real figure is 57,500 (43%).
  Plan corrected.
- The availability rule counted empty values only and missed the placeholder -1 in three fields; the
  effect on test AUC was -0.002.
- The feasibility baseline had scored 2017 and 2018 once before the test (disclosed in the plan).
- A first M3 paragraph said recoveries kept rising after five years; they flatten.
- Recalibrating the level from the newest known outcomes made things worse (error 0.068 against 0.049
  for doing nothing).

## Not done
- No loss-given-default model; the cutoff page uses a user-set assumption.
- Default definition is inferred (no data dictionary); the default date falls a median 77 days after arrears begin.
- No fairness correction, legal or model-risk review; not for real decisions.
- No user testing. Single lender; data ends January 2020.
- The Bondora licence position is unclear beyond the uploader's label, so only aggregates are public.

## Next steps if continued
An India version (new column map), a faster recalibration signal (arrears), a loss model once
recoveries settle, bureau-style inputs, and a review of the decline rule's group effects.
