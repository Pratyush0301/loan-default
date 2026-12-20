import { useState } from "react";
import { Status, post, useApi } from "../App.jsx";
import { pct } from "../format.js";

export default function Scorer() {
  const f = useApi("/scorer/form");
  const [values, setValues] = useState({});
  const [out, setOut] = useState(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  if (!f.data) return <Status {...f} />;
  const get = (x) => values[x.key] ?? x.default;
  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setErr("");
    const body = Object.fromEntries(f.data.map((x) => [x.key, x.type === "number" ? (get(x) === "" ? null : Number(get(x))) : get(x)]));
    try { setOut(await post("/score", body)); } catch (ex) { setErr(ex.message); setOut(null); }
    setBusy(false);
  };
  const groups = [...new Set(f.data.map((x) => x.group))];
  return (
    <>
      <h1>Score a loan application</h1>
      <p className="lead">
        Type in an invented applicant to see the model's predicted chance of default within 12 months and the
        reasons behind it. Values start at typical ones. Nothing is stored. <strong>This is a demonstration, not for
        decisions about real people.</strong>
      </p>
      <div className="split">
        <form onSubmit={submit}>
          {groups.map((g) => (
            <fieldset key={g}><legend>{g}</legend>
              {f.data.filter((x) => x.group === g).map((x) => (
                <label key={x.key}><span>{x.label}</span>
                  {x.type === "number"
                    ? <input type="number" step="any" value={get(x)} onChange={(e) => setValues({ ...values, [x.key]: e.target.value })} />
                    : <select value={get(x)} onChange={(e) => setValues({ ...values, [x.key]: e.target.value })}>{x.options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}</select>}
                </label>
              ))}
            </fieldset>
          ))}
          <button disabled={busy}>{busy ? "Scoring…" : "Score this applicant"}</button>
          {err && <p className="error" role="alert">{err}</p>}
        </form>
        <aside className="card result" aria-live="polite">
          {!out ? <p className="muted">The result appears here.</p> : (
            <>
              <div className="label">Chance of default within 12 months</div>
              <div className="value big">{pct(out.risk, 0)}</div>
              <p>Riskier than about {pct(out.percentile)} of 2018 loans. {out.declined_by_example_rule ? "An example rule that declines the riskiest 56% would decline this applicant." : "An example rule that declines the riskiest 56% would approve this applicant."}</p>
              <h2>What pushes the risk up</h2>
              <Reasons rows={out.raises} none="Nothing stands out." form={f.data} />
              <h2>What pulls it down</h2>
              <Reasons rows={out.lowers} none="Nothing stands out." form={f.data} />
              <p className="muted">Effects are changes in log-odds against a typical applicant; they add up exactly to the score. The overall level reflects 2017–2018 default rates and was too high in 2018 (32.8% predicted, 27.0% actual).</p>
            </>
          )}
        </aside>
      </div>
    </>
  );
}

function shown(r, form) {
  const field = form.find((x) => x.label === r.input);
  return field?.options?.find((o) => o.value === r.band)?.label ?? r.band;
}

function Reasons({ rows, none, form }) {
  if (!rows.length) return <p className="muted">{none}</p>;
  return <ul className="reasons">{rows.map((r) => <li key={r.input}><strong>{r.input}</strong>: {shown(r, form)} <span className="pill">{r.effect > 0 ? "+" : ""}{r.effect.toFixed(2)}</span></li>)}</ul>;
}
