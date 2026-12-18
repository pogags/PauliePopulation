export default function Score({ v, flag }) {
  const cls = v >= 1.5 ? "hot" : v >= 1 ? "warm" : "cold";
  return <span className={`score ${cls}`} title={flag || ""}>{v == null ? "–" : v.toFixed(2) + "x"}</span>;
}
