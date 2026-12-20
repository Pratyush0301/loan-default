import { Status, useApi } from "../App.jsx";
import Chart from "../Chart.jsx";
import { num, pct } from "../format.js";

const NAMES = { EE: "Estonia", FI: "Finland", ES: "Spain", SK: "Slovakia" };

export default function Overview() {
  const o = useApi("/overview"), m = useApi("/meta");
  if (!o.data || !m.data) return <Status loading={o.loading || m.loading} error={o.error || m.error} />;
  const q = o.data.quarters.map((r, i) => [i, r.default_12m]);
  const labels = o.data.quarters.map((r) => r.quarter);
  const countries = ["EE", "FI", "ES"];
  const years = [...new Set(o.data.by_country.map((r) => r.year))];
  return (
    <>
      <section className="hero">
        <div>
          <div className="kicker">A worked example in credit risk</div>
          <h1>Which loans go bad, and what would a lender do about it?</h1>
          <p className="lead">
            {num(m.data.loans_in_file)} real peer-to-peer loans from Estonia, Finland, Spain and Slovakia. A scoring
            model built on 2014–2017, tested once on 2018, turned into an approve/decline cutoff with its profit
            and its blind spots in plain sight. <strong>Default</strong> means the loan went bad within 12 months of being issued.
          </p>
          <p><a href="#/cutoff"><strong>Try the cutoff simulator →</strong></a></p>
        </div>
        <div className="bignum" aria-label="27 percent of 2018 loans defaulted within 12 months">
          <b>27%</b>
          <span>of 2018 loans defaulted within a year. Decline the right third and a losing book turns profitable. Decline the wrong third and it does not.</span>
        </div>
      </section>
      <div className="stats">
        <div className="stat"><div className="label">Trained on</div><div className="value">{num(m.data.training_loans)}</div><div className="muted">loans issued 2014–2017</div></div>
        <div className="stat"><div className="label">Tested on</div><div className="value">2018</div><div className="muted">one run, settings frozen before</div></div>
        <div className="stat"><div className="label">Data ends</div><div className="value">{m.data.data_through}</div><div className="muted">outcomes for 2019 loans are not yet known</div></div>
      </div>
      <Chart title="Share of loans that defaulted within 12 months, by issue quarter" series={[{ name: "All countries", color: "var(--s1)", points: q }]}
        xFmt={(v) => labels[Math.round(v)] ?? ""} yFmt={(v) => pct(v)} xLabel="Quarter loan was issued" yLabel="Defaulted in 12 months" />
      <p className="muted">Quarters with fewer than 200 loans with a known 12-month outcome are left out. The rate drifts up until 2017 and then falls, which is why the model's probabilities needed care.</p>
      <h2>By country</h2>
      <div className="scroll">
        <table>
          <thead><tr><th>Year</th>{countries.map((c) => <th key={c} className="right">{NAMES[c]}</th>)}</tr></thead>
          <tbody>
            {years.map((y) => (
              <tr key={y}><td>{y}</td>{countries.map((c) => {
                const r = o.data.by_country.find((x) => x.year === y && x.country === c);
                return <td key={c} className="right">{r ? `${pct(r.default_12m, 1)} (${num(r.loans)} loans)` : "–"}</td>;
              })}</tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted">Share of loans defaulting within 12 months. Slovakia is too small to show. Estonia's low rate is part of why one cutoff treats the countries so differently (see Track record).</p>
    </>
  );
}
