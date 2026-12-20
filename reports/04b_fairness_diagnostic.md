# After the test: why Finnish women score riskier than Finnish men

Finland, 2018 loans: 5,002 men (code 0), 1,530 women (code 1).
Default rates were almost equal (49.7% and 49.4%), yet 63% of women and 33% of men would be declined.

Average push on the log-odds of default, women minus men, by input (largest first):

| Input | Women minus men | Men's average | Women's average |
|---|---|---|---|
| Number of existing liabilities | +0.15 | +0.07 | +0.21 |
| New customer of the lender | +0.15 | +0.00 | +0.15 |
| Home ownership (code) | +0.06 | -0.06 | -0.00 |
| Number of earlier loans with the lender | +0.05 | -0.01 | +0.04 |
| Total liabilities | +0.03 | -0.02 | +0.01 |
| Amount of earlier loans | +0.02 | +0.01 | +0.03 |
| Requested amount | -0.02 | +0.02 | -0.00 |
| Loan term (months) | -0.03 | +0.04 | +0.01 |

Typical values (medians):

| Field | Men | Women |
|---|---|---|
| Monthly income | 2,300.00 | 1,960.00 |
| Total liabilities | 500.00 | 0.00 |
| Requested amount | 2,975.00 | 2,655.00 |
| Free cash after expenses | 0.00 | 0.00 |
| Debt-to-income ratio | 0.00 | 0.00 |
| Number of earlier loans with the lender | 1.00 | 0.00 |
| Liabilities relative to income | 0.22 | 0.00 |

Most common categories among women vs men:

- Employment status (code): men -1.0 (100%); women -1.0 (100%)
- Occupation area (code): men -1.0 (100%); women -1.0 (100%)
- Purpose of the loan (code): men -1 (100%); women -1 (100%)
- New customer of the lender: men True (61%), False (39%); women True (99%), False (1%)
