import { useState } from "react";

const W = 640, H = 300, M = { l: 70, r: 16, t: 14, b: 34 };

/** Simple line chart. series: [{name, color, points:[[x,y]], dashed?}]. Hover shows the nearest x. */
export default function Chart({ series, xFmt, yFmt, xLabel, yLabel, marks = [], zero = false, title }) {
  const [hover, setHover] = useState(null);
  const xs = series.flatMap((s) => s.points.map((p) => p[0]));
  const ys = series.flatMap((s) => s.points.map((p) => p[1])).filter((v) => v != null);
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = Math.min(...ys, zero ? 0 : Infinity), y1 = Math.max(...ys, zero ? 0 : -Infinity);
  const pad = (y1 - y0) * 0.08 || 1;
  y0 -= zero && y0 === 0 ? 0 : pad; y1 += pad;
  const X = (v) => M.l + ((v - x0) / (x1 - x0 || 1)) * (W - M.l - M.r);
  const Y = (v) => H - M.b - ((v - y0) / (y1 - y0 || 1)) * (H - M.t - M.b);
  const ticks = (a, b) => Array.from({ length: 5 }, (_, i) => a + ((b - a) * i) / 4);
  const move = (e) => {
    const box = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - box.left) / box.width) * W;
    const v = x0 + ((px - M.l) / (W - M.l - M.r)) * (x1 - x0);
    const base = series[0].points;
    setHover(base.reduce((b, p, i) => (Math.abs(p[0] - v) < Math.abs(base[b][0] - v) ? i : b, 0), 0));
  };
  const at = hover == null ? null : series[0].points[hover][0];
  return (
    <figure>
      {title && <figcaption>{title}</figcaption>}
      <ul className="legend">
        {series.map((s) => (
          <li key={s.name}><span className="swatch" style={{ "--c": s.color }} />{s.name}</li>
        ))}
      </ul>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={title} onMouseMove={move} onMouseLeave={() => setHover(null)}>
        {ticks(y0, y1).map((v) => (
          <g key={v}><line className="grid" x1={M.l} x2={W - M.r} y1={Y(v)} y2={Y(v)} /><text x={M.l - 6} y={Y(v) + 4} textAnchor="end">{yFmt(v)}</text></g>
        ))}
        {ticks(x0, x1).map((v) => <text key={v} x={X(v)} y={H - M.b + 18} textAnchor="middle">{xFmt(v)}</text>)}
        {zero && y0 < 0 && <line className="axis" x1={M.l} x2={W - M.r} y1={Y(0)} y2={Y(0)} />}
        {series.map((s) => (
          <polyline key={s.name} className="line" style={{ "--c": s.color }} strokeDasharray={s.dashed ? "6 4" : undefined}
            points={s.points.filter((p) => p[1] != null).map((p) => `${X(p[0])},${Y(p[1])}`).join(" ")} />
        ))}
        {marks.map((m) => <circle key={m.label} className="mark" cx={X(m.x)} cy={Y(m.y)} r="5" style={{ "--c": m.color }}><title>{m.label}</title></circle>)}
        {at != null && <line className="cursor" x1={X(at)} x2={X(at)} y1={M.t} y2={H - M.b} />}
        {at != null && series.map((s) => s.points[hover]?.[1] != null && <circle key={s.name} className="mark" cx={X(at)} cy={Y(s.points[hover][1])} r="4" style={{ "--c": s.color }} />)}
        <text x={(W + M.l) / 2} y={H - 2} textAnchor="middle">{xLabel}</text>
        <text transform={`rotate(-90 11 ${H / 2})`} x="11" y={H / 2} textAnchor="middle">{yLabel}</text>
      </svg>
      <p className="readout" aria-live="polite">
        {at == null ? "Move over the chart to read values." : `${xFmt(at)}: ` + series.map((s) => `${s.name} ${s.points[hover]?.[1] == null ? "n/a" : yFmt(s.points[hover][1])}`).join(" · ")}
      </p>
    </figure>
  );
}
