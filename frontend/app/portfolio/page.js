import { api, usd } from "../../lib";
import Change from "../../components/Change";
export default async function Portfolio() {
  const rows = await api("/api/portfolio");
  const v = rows.reduce((a, r) => a + r.value, 0), c = rows.reduce((a, r) => a + r.cost, 0);
  return (<><h1>Portfolio</h1><p className="sub">Sample holdings.</p>
    <div className="grid g3">
      <div className="panel"><h2>Value</h2><div className="big">{usd(v)}</div></div>
      <div className="panel"><h2>Cost</h2><div className="big">{usd(c)}</div></div>
      <div className="panel"><h2>P&amp;L</h2><div className="big"><Change v={(v / c - 1) * 100} /></div></div></div>
    <div className="panel" style={{ marginTop: 16 }}><table>
      <thead><tr><th>Card</th><th className="num">Qty</th><th className="num">Cost</th><th className="num">Value</th><th className="num">P&amp;L</th></tr></thead>
      <tbody>{rows.map((r) => (<tr key={r.card_id}><td>{r.name}</td><td className="num">{r.qty}</td><td className="num">{usd(r.cost)}</td>
        <td className="num">{usd(r.value)}</td><td className="num"><Change v={r.pnl_pct} /></td></tr>))}</tbody></table></div></>);
}
