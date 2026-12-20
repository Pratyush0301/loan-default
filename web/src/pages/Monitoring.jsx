import { Status, useApi } from "../App.jsx";
import Chart from "../Chart.jsx";
import { STATUS, num, pct } from "../format.js";

export default function Monitoring() {
  const m = useApi("/monitoring");
  if (!m.data) return <Status {...m} />;
  const rows = m.data, labels = rows.map((r) => r.quarter);
  return (
    <>
      <h1>Watching a model after launch</h1>
      <p className="lead">Outcomes arrive 12 months late, so a lender needs signs of trouble that need no outcomes. Each quarter of new loans is compared with the loans the model learned from (2014–2017).</p>
      <Chart title="Population stability of the score (change vs the previous quarter)" xLabel="Quarter" yLabel="Index" zero
        series={[{ name: "vs previous quarter", color: "var(--s1)", points: rows.map((r, i) => [i, r.score_psi_prev]) }, { name: "vs training period", color: "var(--s2)", points: rows.map((r, i) => [i, r.score_psi]) }]}
        xFmt={(v) => labels[Math.round(v)] ?? ""} yFmt={(v) => v.toFixed(2)} />
      <p className="muted">Rule of thumb: under 0.10 stable, 0.10–0.25 moderate, over 0.25 significant. Against the training period the score never looks stable after 2017, so the change from one quarter to the next is the more useful alarm (0.11 in 2018Q4, 0.15 in 2019Q3).</p>
      <div className="scroll"><table>
        <thead><tr><th>Quarter</th><th className="right">Loans</th><th className="right">Avg predicted risk</th><th className="right">Score index vs training</th><th className="right">Inputs shifted a lot</th><th className="right">Inputs unusable</th></tr></thead>
        <tbody>{rows.map((r) => <tr key={r.quarter}><td>{r.quarter}</td><td className="right">{num(r.loans)}</td><td className="right">{pct(r.mean_risk, 1)}</td><td className="right">{r.score_psi.toFixed(2)} ({STATUS(r.score_psi)})</td><td className="right">{r.inputs_significant}</td><td className="right"><span className="pill">{r.n_flags}</span></td></tr>)}</tbody>
      </table></div>
      <h2>The clearest warning</h2>
      <p>Already in the first quarter of 2018, {rows[0].n_flags} of the model's 26 inputs were flagged as <strong>constant or placeholder</strong> (one value for over 95% of loans, or a "not given" code for over half). These included debt-to-income, free cash and income shares. By 2019 it was 10. They carried no information after 2017, and the monitor sees this long before any outcome arrives. Flagged in 2018Q1:</p>
      <ul className="text">{rows[0].flag_list.map((f) => <li key={f}>{f}</li>)}</ul>
      <h2>Recalibrating with late outcomes did not work</h2>
      <p>Moving the overall level using the newest outcomes that were known made calibration worse than doing nothing (error 0.068 against 0.049), because the default rate fell faster than outcomes arrived. Only the quarter's own outcomes fixed it (0.017) and those are not available in time. A faster signal such as 90-day arrears might help; it was not tested.</p>
      <h2>Proposed triggers (not validated)</h2>
      <ul className="text">
        <li>An input constant or a placeholder for over half the loans of a quarter: investigate.</li>
        <li>Score index vs the previous quarter above 0.10 two quarters running: review the loan mix.</li>
        <li>Five or more inputs flagged: retrain or drop them before further use.</li>
      </ul>
    </>
  );
}
