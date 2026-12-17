export default function Spark({ data, w = 120, h = 36, fill = false }) {
  const min = Math.min(...data), max = Math.max(...data);
  const pts = data.map((v, i) => [(i / (data.length - 1)) * w, h - 2 - ((v - min) / (max - min || 1)) * (h - 4)]);
  const line = pts.map((p) => p.join(",")).join(" ");
  const up = data[data.length - 1] >= data[0];
  const c = up ? "var(--up)" : "var(--down)";
  return (
    <svg viewBox={`0 0 ${w} ${h}`} width={fill ? "100%" : w} height={h} preserveAspectRatio="none">
      {fill && <polygon points={`0,${h} ${line} ${w},${h}`} fill={c} opacity=".12" />}
      <polyline points={line} fill="none" stroke={c} strokeWidth="1.6" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
