import { api, usd } from "../../lib";
import Spark from "../../components/Spark";
import Change from "../../components/Change";
import Link from "next/link";
function Index({ title, data }) {
  const ch = (data.at(-1) / data[0] - 1) * 100;
  return (<div className="panel"><h2>{title}</h2>
    <div className="big">{data.at(-1).toFixed(1)} <Change v={ch} /></div>
    <Spark data={data} w={400} h={90} fill /></div>);
}
function Movers({ title, rows }) {
  return (<div className="panel"><h2>{title}</h2><table><tbody>
    {rows.map((c) => (<tr key={c.id}><td><Link href={`/cards/${c.id}`}>{c.name}</Link><div className="tag">{c.set}</div></td>
      <td className="num">{usd(c.price)}</td><td className="num"><Change v={c.change_30d} /></td></tr>))}
  </tbody></table></div>);
}
export default async function Market() {
  const m = await api("/api/market");
  return (<>
    <h1>Market overview</h1><p className="sub">Index levels, rebased to 100 over the last 30 days.</p>
    <div className="grid g2"><Index title="Card index" data={m.card_index} /><Index title="Sealed index" data={m.sealed_index} /></div>
    <div className="grid g2" style={{ marginTop: 16 }}><Movers title="Top gainers" rows={m.gainers} /><Movers title="Top losers" rows={m.losers} /></div>
  </>);
}
