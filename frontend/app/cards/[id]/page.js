import { api, usd } from "../../../lib";
import Spark from "../../../components/Spark";
import Change from "../../../components/Change";
export default async function Card({ params }) {
  const { id } = await params;
  const c = await api("/api/cards/" + id);
  return (<><h1>{c.name}</h1><p className="sub">{c.set} · {c.rarity}</p>
    <div className="grid g3">
      <div className="panel"><h2>Price</h2><div className="big">{usd(c.price)}</div></div>
      <div className="panel"><h2>30d change</h2><div className="big"><Change v={c.change_30d} /></div></div>
      <div className="panel"><h2>7d volume</h2><div className="big">{c.volume_7d}</div></div>
    </div>
    <div className="panel" style={{ marginTop: 16 }}><h2>30-day price</h2><Spark data={c.history} w={800} h={220} fill /></div></>);
}
