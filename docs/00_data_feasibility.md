# Feasibility: loan default risk and expected loss (updated 2026-12-20)

**Verdict: feasible, with a modest ceiling.** Default is predictable from application data, but a
first model only slightly beats the lender's own rating. The data is old (to January 2020) and its
public-use position is not fully clear.

## Decision history
- US mortgages (Freddie Mac, Fannie Mae) were found suitable but rejected by the user; Germany and
  India were also ruled out for now. India is wanted as a later version.
- Bondora's own site blocked access (HTTP 403). The user downloaded the **IEEE DataPort copy**
  (`Bondora_dataset.zip`, 35 MB; raw and pre-processed CSVs; uploader's label CC BY 4.0).

## The data (raw file, snapshot 2020-01-27)
- 134,529 loans, one row each, 112 columns, loans issued 2009-02 to 2020-01.
- Countries: Estonia 77,335, Finland 32,650, Spain 24,248, Slovakia 296.
- Outcome: `DefaultDate` is filled for 42,915 loans (32%). I have not confirmed Bondora's
  definition of default (believed to be 60+ days overdue); the file has no data dictionary.
- Application-time fields are mostly complete (missing: previous repayments 32%, monthly payment 5%).
- Fields describing what happened after the loan (balances, payments made, status, recovery,
  Bondora's own `ProbabilityOfDefault`/`ExpectedLoss`) must be excluded from any model.
- Loss data exists (`EAD1`, `PrincipalRecovery`, `RecoveryStage`) but median principal recovery
  among defaulted loans is 0, and recoveries may still be running at the snapshot. Loss modelling
  is therefore **unproven**.

## Default rates
Defaulted within 12 months of issue, by year of issue: 2013 12%, 2014 28%, 2015 32%, 2016 34%,
2017 36%, 2018 27%. Defaults are common (this is a high-risk lender), so the problem is not
class-imbalanced. Median time to default is 7.7 months.

## First baseline (a look, not the project's model)
Trained on loans issued 2013-2016, scored on loans issued 2017 to January 2019 (45,739 loans,
31% defaulted within 12 months). Higher AUC is better; 0.5 is chance.

| Predictor | AUC |
|---|---|
| Gradient boosting, application fields | 0.723 |
| Logistic regression, numeric fields only | 0.701 |
| Bondora's own rating | 0.713 |
| Interest rate alone | 0.717 |

By test year the boosting model scored 0.77 (2017) and 0.70 (2018), so ranking quality moved
between years. The gain over the lender's rating is about one AUC point and not yet tested for
chance. The interest rate is set by Bondora from its own rating, so it partly contains its model.

## Risks
1. **Licence:** the CC BY 4.0 label is the uploader's; Bondora's rights in the underlying data are
   unclear, and one source says raw Bondora data may not be made public. Publish aggregates and a
   scorer for typed-in values only, never loan rows, and credit Bondora and IEEE DataPort.
2. **Age:** nothing after January 2020, so the pandemic and later changes in consumer credit are
   absent.
3. **Single lender, high default level:** results do not transfer to banks or to India.
4. **Honest headline:** a first model that does about as well as the lender's rating. The project's
   value would lie in calibration, expected loss if recoveries prove usable, the cutoff and profit
   analysis, fairness checks and monitoring, not in a large accuracy gain.

## Not yet checked
Bondora's default definition, whether recoveries are complete enough for loss given default, how
well probabilities are calibrated, whether results differ by country, and fairness by age, gender
and country (age and country are used in the baseline, gender is not).
