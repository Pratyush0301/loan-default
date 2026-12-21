# Feasibility: India version (2026-12-20)

**Verdict: feasible only in a narrower form, with an unresolved data licence.** One real Indian
loan dataset with a data dictionary exists on Kaggle, but its rights are unclear and it cannot
support the same time-based analysis as the Bondora version.

## Candidates found
| Dataset | What it is | Verdict |
|---|---|---|
| **L&T Vehicle Loan Default Prediction** (Kaggle, from the L&T Financial Services / Analytics Vidhya "DataScience FinHack" competition) | 233,154 loans, 41 columns, data dictionary, bureau data; target is default on the **first EMI** | Best option; see below |
| openICPSR replication data, mortgage regulation in India, 1995-2010 | Over a million loans, mortgages | Not read: the site answered with a bot check (HTTP 403) and was not bypassed; access terms unknown |
| Kaggle "Loan Prediction India" and similar | Small, pre-cleaned teaching sets | Not examined further; too small for this method |

## L&T vehicle loans, what the Kaggle page shows (read 2026-12-20)
- **Licence field: "Other (specified in description)"; the description specifies none.** The data comes from a competition, whose own terms usually restrict use. Treat the rights as unclear, as with Bondora but weaker (no CC label).
- **Target:** payment default in the first EMI on its due date, not default within 12 months. Different question, short horizon.
- **Time span:** not stated on the page. From memory the loans were disbursed over about three months of 2018, to be checked on download. If so there is **no multi-year split, no drift, no calibration-under-drift story, no label-delay test**, which were the heart of the Bondora version.
- **Inputs:** loan-to-value, asset cost, bureau score and account counts, identity-document flags, employment type, branch, dealer, manufacturer, state, birth date, pincode, employee code. Birth date, pincode and employee code are personal or internal identifiers and must not be published.
- **Not present:** gender and marital status, so the Finland-style gender check is not possible; age, employment type and state can be checked.
- Downloading needs a Kaggle sign-in, which the user must do.

## What an India version could honestly show
- Origination scorecard on bureau and loan features, benchmarked against the bureau score alone.
- Reasons, calibration at one point in time, a cutoff simulator (loss and funding cost as user settings), fairness by age band, employment type and state.
- Random or by-branch splits instead of time splits, labelled as such: results would be optimistic against a true forward test.
- Same code, new column map (`config/india.yaml`), per the dataset-agnostic design.

## What it could not show
Drift and recalibration, a forward-in-time test, a 12-month default definition, gender fairness, loss given default.

## Recommendation
Go ahead with the L&T data only if the user accepts: (1) rights unclear, so publish aggregates and a typed-in scorer only; (2) a narrower question (first-EMI default, bureau-driven); (3) no time-based test. Otherwise look for a better Indian source first.
