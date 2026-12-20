# Reading the Milestone 5 results (written after the run)

## Cutoff economics
- On the 2018 loans, approving everyone loses about 21 EUR per applicant over the first 12 months under
  the stated assumptions. Declining the riskiest 34% by the frozen scorecard gives +55 EUR; the same
  exercise with the lender's rating gives +25 EUR (best at 24% declined), the lender's own probability
  of default +33 EUR, the boosting challenger +72 EUR, and random order +4 EUR. So the scorecard is worth
  roughly 30 EUR per applicant more than the lender's rating, and the challenger about 17 more again.
- The best decline share depends heavily on the loss assumption, which the data could not settle
  (Gate 2): from 1% declined at a 40% loss to 49-70% at a 100% loss. The simulator therefore lets the
  user set it; the default (67%) comes from the lender's own field and the flattening recovery curve.
- Ranking by expected profit (risk plus the loan's price) was not better than ranking by risk
  (+49 against +55 EUR), probably because the model's probabilities were too high in 2018.
- This is a stylised 12-month calculation: interest earned before a default and anything after month 12
  are ignored. It shows how a lender could weigh the trade-off; it does not forecast Bondora's profit.

## Monitoring
- No outcomes were needed to see trouble. In the first 2018 quarter nine of 26 inputs were flagged as
  constant or placeholder, and the score distribution was already far from the training one (PSI 0.28);
  the outcome data showed the effect on probabilities only a year later. By 2019 ten inputs were
  flagged (debt-to-income, free cash, refinance liabilities, income shares, previous early repayments,
  and the three placeholder fields). More than a third of the model's inputs carried no information
  from 2018 on. Retraining on fresh data, or dropping those inputs, is what the monitor would have
  prompted.
- PSI against the training period stays "moderate" or "significant" in every later quarter, so on its
  own it is a poor alarm; the quarter-to-quarter change is more useful (0.11 in 2018Q4, 0.15 in 2019Q3,
  when the average predicted risk jumped to 46%). PSI also reads very high where categories vanish
  completely, so the exact values matter less than the flags.

## Recalibrating with late outcomes
Moving the level using the newest cohort whose 12-month outcome is known made calibration worse
(error 0.068) than doing nothing (0.049) or the frozen shift (0.056), because the default rate fell
about nine points faster than outcomes arrive. Only knowing the quarter's own outcomes works (0.017),
and that is unavailable in practice. A faster signal (for example arrears after 90 days) might help;
it was not tested here.
