export const pct = (v, d = 0) => (v == null ? "–" : `${(100 * v).toFixed(d)}%`);
export const eur = (v) => `${v < 0 ? "−" : v > 0 ? "+" : ""}${Math.abs(v).toFixed(0)} EUR`;
export const num = (v) => v.toLocaleString("en-GB");

// Profit of declining the riskiest `i`-th share, from stored aggregates (see simulate.py).
export function profits(curve, lgd, cost, applicants) {
  return curve.decline_share.map(
    (_, i) => (curve.income[i] - (cost / 12) * curve.balance_months[i] - lgd * curve.loss_exposure[i]) / applicants,
  );
}
export const argmax = (xs) => xs.reduce((b, v, i) => (v > xs[b] ? i : b), 0);

export const STATUS = (v) => (v == null ? "n/a" : v > 0.25 ? "significant" : v > 0.1 ? "moderate" : "stable");
