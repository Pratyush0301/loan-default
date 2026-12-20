import { useState } from "react";
import { Status, useApi } from "../App.jsx";
import Chart from "../Chart.jsx";
import { argmax, eur, pct, profits } from "../format.js";

const COLORS = { "Frozen scorecard": "var(--s1)", "Lender's rating": "var(--s2)", "Random order": "var(--s3)" };

export default function Simulator() {
  const s = useApi("/simulator");
  const [lgd, setLgd] = useState(0.67), [cost, setCost] = useState(0.03), [share, setShare] = useState(0.3);
  if (!s.data) return <Status {...s} />;
  const { curves, applicants, defaults, assumptions } = s.data;
  const names = Object.keys(curves);
  const series = names.map((n) => ({ name: n, color: COLORS[n], dashed: n === "Random order",
    points: profits(curves[n], lgd, cost, applicants).map((p, i) => [curves[n].decline_share[i], p]) }));
  const card = curves["Frozen scorecard"], pc = series[0].points.map((p) => p[1]);
  const best = argmax(pc), i = Math.round(share / 0.01);
  const approved = card.approved[i], bad = card.defaults[i];
  const rows = names.map((n) => ({ n, p: profits(curves[n], lgd, cost, applicants) }));
  return (
    <>
      <h1>Where should the approval cutoff go?</h1>
      <p className="lead">
        Declining the riskiest applicants avoids losses but also gives up good loans. Using the 2018 loans
        ({applicants.toLocaleString("en-GB")} of them, {pct(defaults / applicants, 1)} defaulted), this shows the 12-month profit
        per applicant at each cutoff. <strong>The loss on a default and the funding cost are assumptions you set</strong>;
        the data could not settle the loss.
      </p>
      <div className="controls">
        <label>Loss when a loan defaults: <strong>{pct(lgd)}</strong> of the outstanding amount
          <input type="range" min="0.3" max="1" step="0.01" value={lgd} onChange={(e) => setLgd(+e.target.value)} /></label>
        <label>Funding cost: <strong>{pct(cost)}</strong> a year
          <input type="range" min="0" max="0.1" step="0.005" value={cost} onChange={(e) => setCost(+e.target.value)} /></label>
        <label>Decline the riskiest: <strong>{pct(share)}</strong> of applicants
          <input type="range" min="0" max="0.7" step="0.01" value={share} onChange={(e) => setShare(+e.target.value)} /></label>
      </div>
      <div className="stats">
        <div className="stat"><div className="label">Profit per applicant at your cutoff</div><div className="value">{eur(pc[i])}</div><div className="muted">approve everyone: {eur(pc[0])}</div></div>
        <div className="stat"><div className="label">Defaults among approved</div><div className="value">{pct(bad / approved, 1)}</div><div className="muted">{pct(defaults / applicants, 1)} if everyone is approved</div></div>
        <div className="stat"><div className="label">Best cutoff for these assumptions</div><div className="value">{pct(best * 0.01)}</div><div className="muted">declined, {eur(pc[best])} per applicant</div></div>
      </div>
      <Chart title="Profit per applicant, by share declined" series={series} zero xFmt={(v) => pct(v)} yFmt={(v) => eur(v)}
        xLabel="Share of applicants declined (riskiest first)" yLabel="12-month profit per applicant"
        marks={[{ x: best * 0.01, y: pc[best], label: "Best for the scorecard", color: "var(--s1)" }]} />
      <table>
        <thead><tr><th>Ranking used</th><th className="right">Best cutoff</th><th className="right">Profit at best</th></tr></thead>
        <tbody>{rows.map((r) => { const b = argmax(r.p); return <tr key={r.n}><td>{r.n}</td><td className="right">{pct(b * 0.01)}</td><td className="right">{eur(r.p[b])}</td></tr>; })}</tbody>
      </table>
      <h2>How this is calculated</h2>
      <ul className="text">
        <li>Each approved loan earns its interest rate on the balance still owed, for up to {assumptions.horizon_months} months, minus the funding cost.</li>
        <li>A loan that defaults costs the loss percentage × the outstanding amount (on average {pct(assumptions.exposure_share)} of the original amount in this data). Interest paid before a default and anything after month {assumptions.horizon_months} are ignored.</li>
        <li>The scorecard's lead over the lender's own rating is real in this test but modest; the best cutoff moves a lot with the loss assumption, which is the main thing to take from this page.</li>
      </ul>
    </>
  );
}
