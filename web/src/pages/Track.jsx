import { Status, useApi } from "../App.jsx";
import Chart from "../Chart.jsx";
import { num, pct } from "../format.js";

const GAP = { rating: "the lender's rating", lender_pd: "the lender's own default estimate", interest: "the lender's interest rate" };

function Fair({ title, rows, note }) {
  return (
    <>
      <h3>{title}</h3>
      <div className="scroll"><table>
        <thead><tr><th>Group</th><th className="right">Loans</th><th className="right">Actually defaulted</th><th className="right">Declined</th><th className="right">Good loans declined</th></tr></thead>
        <tbody>{rows.map((r) => <tr key={r.group}><td>{r.group}</td><td className="right">{num(r.loans)}</td><td className="right">{pct(r.default_rate, 1)}</td><td className="right">{pct(r.declined)}</td><td className="right">{pct(r.false_decline)}</td></tr>)}</tbody>
      </table></div>
      {note && <p className="muted">{note}</p>}
    </>
  );
}

export default function Track() {
  const t = useApi("/track");
  if (!t.data) return <Status {...t} />;
  const d = t.data, head = d.headline;
  const tenths = d.tenths, labels = d.quarters.map((q) => q.quarter);
  return (
    <>
      <h1>Track record on the 2018 loans</h1>
      <p className="lead">All settings were frozen and the test was run once, on {num(d.loans)} loans issued in 2018 (they were never used for training or tuning). Higher AUC means better ranking of who defaults: 0.5 is a coin flip.</p>
      <div className="scroll"><table>
        <thead><tr><th>Predictor</th><th className="right">AUC</th><th className="right">Average predicted</th><th className="right">Actual</th></tr></thead>
        <tbody>{head.map((r) => <tr key={r.name}><td>{r.name}</td><td className="right">{r.auc}</td><td className="right">{pct(r.mean_predicted, 1)}</td><td className="right">{pct(r.actual, 1)}</td></tr>)}</tbody>
      </table></div>
      <h2>What this says</h2>
      <ul className="text">
        <li>The scorecard ranks borrowers a little better than the lender's rating (+{d.gaps[0].gap}, 95% range {d.gaps[0].low} to {d.gaps[0].high}) and the interest rate (+{d.gaps[2].gap}, a range that touches zero). It ranks <strong>worse than the lender's own default estimate</strong> ({d.gaps[1].gap}), which uses information the scorecard was not given.</li>
        <li>A boosting model (a more flexible method) was 0.027 AUC better, but it had to beat the scorecard by 0.01 in both earlier validation years and did not, so it is shown, not used.</li>
        <li>Everything got worse from 2017 to 2018 by 0.03 to 0.05 AUC. Within a single country the ranking is weak (about 0.54–0.59).</li>
        <li>The level was too high: {pct(head[0].mean_predicted, 1)} predicted against {pct(head[0].actual, 1)} actual. Default rates fell after the training years.</li>
      </ul>
      <Chart title="Predicted and actual default rate, by tenth of applicants (riskiest on the right)" xLabel="Tenth of 2018 loans, lowest to highest predicted risk" yLabel="Default rate"
        series={[{ name: "Predicted", color: "var(--s1)", points: tenths.map((x) => [x.tenth, x.predicted]) }, { name: "Actual", color: "var(--s2)", points: tenths.map((x) => [x.tenth, x.actual]) }]}
        xFmt={(v) => Math.round(v)} yFmt={(v) => pct(v)} />
      <Chart title="Ranking quality by quarter of 2018 (AUC)" xLabel="Quarter" yLabel="AUC" series={[{ name: "AUC", color: "var(--s1)", points: d.quarters.map((q, i) => [i, q.auc]) }]}
        xFmt={(v) => labels[Math.round(v)] ?? ""} yFmt={(v) => v.toFixed(2)} />
      <h2>Who gets declined: a fairness check</h2>
      <p>Gender and age are not inputs to the model, but other inputs can stand in for them. Using one rule that declines every applicant at or above {pct(d.threshold, 0)} predicted risk:</p>
      <Fair title="By country" rows={d.fairness.country} note="Differences follow real differences in default rates, but also mean one cutoff declines almost no Estonians." />
      <Fair title="By age" rows={d.fairness.age} />
      <Fair title="Finland only, by gender" rows={d.fairness.finland_by_gender} note="Women and men defaulted equally often, yet women are declined about twice as often, mainly through being new customers and through existing liabilities. This is documented, not corrected." />
    </>
  );
}
