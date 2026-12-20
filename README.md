# Loan Default Lab

Which loans go bad within a year, how well can that be predicted from what is known at application,
and where should a lender set its approval cutoff? A working website and a tested scorecard on
**134,529 real peer-to-peer loans** (Bondora: Estonia, Finland, Spain, Slovakia; 2009 to January 2020).

Everything uses free tools and open data. This is a **research demonstration**, not a lending tool
and not financial advice.

**Live site:** https://loan-default-lab.onrender.com (free hosting; the first visit can take about a minute).

![Overview](docs/images/overview.jpg)

## What it does
- **Score a loan:** type in an invented applicant, get the chance of default within 12 months and the reasons (they add up exactly to the score).
- **Cutoff simulator:** set the loss on a default and the funding cost, see profit per applicant at every approval cutoff on the 2018 loans.
- **Track record:** the one locked test, fairness checks and where the model fails.
- **Monitoring:** how drift shows up without outcomes, and why recalibrating with late outcomes did not work.

![Cutoff simulator](docs/images/cutoff.jpg)

## Results
Test on the 25,103 loans issued in 2018, run once with everything frozen beforehand
([report](reports/04_test.md)). AUC: higher is better, 0.5 is a coin flip.

| Predictor | AUC |
|---|---|
| Scorecard (the headline model) | 0.698 |
| Lender's rating | 0.689 |
| Lender's interest rate | 0.693 |
| Lender's own default estimate | 0.710 |
| Boosting challenger (not adopted) | 0.725 |

The honest summary:
- The scorecard ranks slightly better than the lender's rating (+0.009, 95% range 0.003 to 0.014) and **worse than the lender's own default estimate**.
- Its level was too high (32.8% predicted, 27.0% actual) because default rates fell after the training years.
- A flexible boosting model was better in 2018 but failed the pre-set rule (it had to win by 0.01 in both validation years), so it was not adopted.
- Under stated assumptions (67% loss on a default, 3% funding cost) approving everyone loses about 21 EUR per applicant over 12 months; declining the riskiest 34% by the scorecard gives about +55 EUR, against +25 EUR with the lender's rating. The best cutoff moves a lot with the loss assumption, which the data could not settle.
- At one decline rule, Finnish women are declined about twice as often as Finnish men at equal default rates. Documented, not corrected.
- Ten of 26 inputs carried no information from 2018 on; a label-free monitor flagged this in the first 2018 quarter.

## How it works

```
Bondora CSV -> classified columns -> 12-month default label -> time split
  -> scorecard (bands + logistic regression) -> frozen, hashed, one test run
  -> reason codes, cutoff backtest, drift monitor -> aggregates -> FastAPI -> React site
```

- **No leakage:** every input must be known at application; a column-by-column map assigns each of the 112 fields to input, lender estimate, loss, or after-issue. Splits are by issue date; only loans with a full 12-month window are labelled.
- **Pre-registered gates:** a challenger had to beat the scorecard by a set margin; loss given default was modelled only if recoveries had settled. Both failed, so the site uses a scorecard and a user-set loss.
- **Frozen before testing:** model, configuration and code hashes are locked (`scripts/m4_test.py check` verifies them and reproduces the 25,103 predictions).
- **Privacy and licence:** the site serves aggregates and a typed-in scorer, never loan records. Raw data is not in this repository.

Details: [feasibility](docs/00_data_feasibility.md), [plan](docs/01_project_plan.md), [columns](docs/02_columns.md), [model protocol](docs/03_model_protocol.md), [model document](docs/04_model_document.md), [website](docs/05_website.md), [deployment](docs/06_deployment.md), [final report](reports/06_final_report.md).

## Run it
Needs Python 3.12 and Node. The data is not included: it is a copy of Bondora's public loan data on IEEE DataPort, to be placed in `data/raw/bondora/` (see the feasibility note).

```
pip install -r requirements-dev.txt
pytest -q                                   # tests use synthetic data only
python scripts/m1_report.py                 # then m2 ... m6 in order; m4_test.py has its own modes
cd web && npm ci && npm run build && cd ..
uvicorn loandefault.api:app --app-dir src
```

## Data and credit
Loan data published by Bondora, read from a copy on IEEE DataPort (labelled CC BY 4.0 by the uploader; Bondora's own rights are not clear), which is why only aggregates are published. Non-commercial research demonstration. An India version using a different column map is planned.

MIT licence for the code.
