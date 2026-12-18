import Link from "next/link";
import { api, usd, int } from "../lib";
import Score from "./Score";

export default async function ScoreScreen({ model, basePath, title, sub, sp }) {
  const m = model === "charizard" ? "charizard" : "main";
  const qs = new URLSearchParams({ model_name: m });
  const f = { grade: sp.grade ?? "10", segment: sp.segment ?? "", flag: sp.flag ?? "underrated", q: sp.q ?? "",
              min_score: sp.min_score ?? "", max_price: sp.max_price ?? "", clean_only: sp.clean_only ?? "", sort: sp.sort ?? "score" };
  for (const [k, v] of Object.entries(f)) if (v) qs.set(k, v);
  qs.set("limit", "300");
  const [data, sum] = await Promise.all([api("/api/scores?" + qs), api("/api/summary?model_name=" + m)]);
  const fit = (g) => Object.entries(sum.fits).filter(([k]) => k.endsWith("PSA " + g) && (!f.segment || k.startsWith(f.segment)));
  return (<>
    <h1>{title}</h1><p className="sub">{sub}</p>
    <div className="grid g3" style={{ marginBottom: 16 }}>
      <div className="panel"><h2>Cards scored</h2><div className="big">{int(sum.cards)}</div></div>
      <div className="panel"><h2>Flagged underrated</h2><div className="big up">{int(sum.underrated)}</div></div>
      <div className="panel"><h2>Flagged, check data</h2><div className="big warn">{int(sum.to_check)}</div></div>
    </div>
    <form className="filters">
      <label>Grade<select name="grade" defaultValue={f.grade}><option value="10">PSA 10</option><option value="9">PSA 9</option><option value="">Both</option></select></label>
      {m === "main" && <label>Segment<select name="segment" defaultValue={f.segment}><option value="">All</option>{sum.segments.map((s) => <option key={s}>{s}</option>)}</select></label>}
      <label>Show<select name="flag" defaultValue={f.flag}><option value="underrated">Underrated</option><option value="any">Underrated + check data</option><option value="">Everything</option></select></label>
      <label>Min score<input name="min_score" type="number" step="0.1" defaultValue={f.min_score} placeholder="1.5" /></label>
      <label>Max price<input name="max_price" type="number" defaultValue={f.max_price} /></label>
      <label>Search<input name="q" defaultValue={f.q} placeholder="card or set" /></label>
      <label>Sort<select name="sort" defaultValue={f.sort}><option value="score">Score</option><option value="price">Price</option><option value="pop">PSA 10 pop</option><option value="gem">Gem rate</option><option value="sales">Sales</option></select></label>
      <label className="chk"><input name="clean_only" type="checkbox" value="true" defaultChecked={!!f.clean_only} /> Clean data only</label>
      <button>Apply</button>
    </form>
    <p className="tag">{data.total} results{data.total > data.rows.length ? `, showing top ${data.rows.length}` : ""}
      {" · "}fit quality: {[...fit("10"), ...fit("9")].map(([k, v]) => `${k.replace("-only model", "")} R² ${v.r2}`).join("; ")}</p>
    <div className="panel scroll"><table>
      <thead><tr><th>Card</th><th>Set</th><th>Grade</th><th className="num">Price</th><th className="num">Model price</th><th className="num">Score</th>
        <th className="num">PSA 10 pop</th><th className="num">Gem %</th><th className="num">Sales</th></tr></thead>
      <tbody>{data.rows.map((r) => (
        <tr key={r.id + r.grade}>
          <td><Link href={`/cards/${r.id}?model=${m}`}>{r.card}</Link>{r.flag === "underrated? check data" && <span className="chip">check data</span>}</td>
          <td className="mute">{r.set}</td><td>{r.grade.replace("PSA ", "")}</td>
          <td className="num">{usd(r.price_usd)}</td><td className="num mute">{usd(r.predicted_usd)}</td>
          <td className="num"><Score v={r.underrated_score} flag={r.flag} /></td>
          <td className="num">{int(r.pop_psa10)}</td><td className="num">{r.gem_rate_pct ?? "–"}</td><td className="num">{int(r.sales)}</td>
        </tr>))}</tbody></table></div>
  </>);
}
