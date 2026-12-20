# After the test: inputs that stopped carrying information

The availability rule counted empty values only. Three inputs were never empty but became the placeholder code -1 (share of loans):

| Input | 2014 | 2015 | 2016 | 2017 | 2018 |
|---|---|---|---|---|---|
| UseOfLoan | 0% | 0% | 0% | 70% | 100% |
| EmploymentStatus | 0% | 0% | 0% | 70% | 100% |
| OccupationArea | 1% | 0% | 0% | 70% | 100% |

AUC on the 2018 loans (diagnostic):

| Model | AUC |
|---|---|
| Frozen scorecard A (all inputs) | 0.698 |
| Scorecard without the three placeholder inputs | 0.696 |

Dropping the three inputs changes the 2018 AUC by -0.002, so the fall from validation (0.747) is not explained by them going blank. A model without them would be a new design chosen after seeing the outcomes, so this is not a test result.
