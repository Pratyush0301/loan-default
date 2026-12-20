import { useEffect, useState } from "react";
import About from "./pages/About.jsx";
import Monitoring from "./pages/Monitoring.jsx";
import Overview from "./pages/Overview.jsx";
import Scorer from "./pages/Scorer.jsx";
import Simulator from "./pages/Simulator.jsx";
import Track from "./pages/Track.jsx";

const LINKS = [
  ["", "Overview"], ["score", "Score a loan"], ["cutoff", "Cutoff simulator"],
  ["track", "Track record"], ["monitor", "Monitoring"], ["about", "Limits and licence"],
];
const route = () => window.location.hash.replace(/^#\/?/, "").split("/")[0];
const API = import.meta.env.VITE_API_URL ?? "";

export function useApi(path) {
  const [state, setState] = useState({ loading: true });
  useEffect(() => {
    const abort = new AbortController();
    setState({ loading: true });
    fetch(`${API}/api${path}`, { signal: abort.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status === 429 ? "Too many requests, try again in a minute." : "The service did not answer."))))
      .then((data) => setState({ data }))
      .catch((e) => e.name !== "AbortError" && setState({ error: e.message }));
    return () => abort.abort();
  }, [path]);
  return state;
}

export async function post(path, body) {
  const r = await fetch(`${API}/api${path}`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  const out = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof out.detail === "string" ? out.detail : "That was not accepted.");
  return out;
}

export function Status({ loading, error }) {
  if (error) return <p className="error" role="alert">{error}</p>;
  return loading ? <p className="muted">Loading…</p> : null;
}

export default function App() {
  const [page, setPage] = useState(route);
  useEffect(() => {
    const change = () => { setPage(route()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  const view = { score: Scorer, cutoff: Simulator, track: Track, monitor: Monitoring, about: About }[page] ?? Overview;
  const View = view;
  return (
    <>
      <header>
        <div className="wrap">
          <a className="brand" href="#/"><i aria-hidden="true" />Loan Default Lab</a>
          <nav>
            {LINKS.map(([to, name]) => (
              <a key={to} href={`#/${to}`} aria-current={page === to ? "page" : undefined}>{name}</a>
            ))}
          </nav>
        </div>
      </header>
      <main className="wrap"><View /></main>
      <footer>
        <div className="wrap">
          Research demonstration on historical peer-to-peer loans (Bondora, IEEE DataPort copy). Not a
          lending tool and not financial advice. Only aggregates are shown; no individual loans.
          Non-commercial.
        </div>
      </footer>
    </>
  );
}
