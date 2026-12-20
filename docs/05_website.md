# Milestone 6: API and website

## What exists
- `src/loandefault/api.py`: read-only FastAPI service. `GET /api/{health,meta,overview,track,simulator,monitoring,scorer/form}`, `POST /api/score`, and the built site from `web/dist`.
  Per-visitor limit (120 a minute, in memory), 20 kB request cap, security headers, strict input checks (known fields only, finite numbers, bounded term, required amount/term/income).
- `src/loandefault/scorer.py`: scores a typed-in loan in plain Python from `data/serving/scorer.json` (no pandas); checked against the fitted scorecard to 1e-6, and its reasons against `Scorecard.contributions`.
- `scripts/m6_build.py`: builds `data/serving/site.json` (aggregates only) and `scorer.json` from the frozen model; `m5_business.py` writes `business.json`. Run both before building the site.
- `web/`: React + Vite, hash routes: Overview, Score a loan, Cutoff simulator, Track record, Monitoring, Limits and licence. Cutoff profit is recomputed in the browser from stored aggregates, so the loss and funding-cost sliders need no server calls.

## Decisions
- **No loan rows are served**: only counts, rates and bands of 25+ loans (groups under 100 or 500 are omitted); the scorer takes typed-in values and stores nothing.
- **Cutoff simulator shows three rankings** (frozen scorecard, the lender's rating, random) so the value of the model is visible; the boosting challenger and the price-aware ranking are in `reports/05_business.md` only.
- **Fairness and failures are on the public pages** (Finland gender gap, country gaps, scorecard below the lender's own estimate, recalibration that did not work, unusable inputs).
- Charts are plain SVG with a hover readout and text alternatives; values are also in tables.
- Alternatives: serving the scorer with scikit-learn at request time (heavier image, no extra accuracy); a map or per-loan lookup (rejected for the licence).

## Checked
29 Python tests (incl. API and scorer), 2 web tests, ruff clean. In the browser: all six pages load, scoring works end to end, no console errors, no horizontal overflow at 375 px.

## Not done / limits
- Not deployed (M7). `data/` is gitignored, so the deployment bundle must carry `data/serving` (aggregates only).
- The scorer shows raw category codes ("code 3") because the data has no dictionary.
- Rate limiter is per process; a restart clears it.
