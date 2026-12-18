import { api } from "../../lib";
export default async function Model({ searchParams }) {
  const { model = "main" } = await searchParams;
  const m = await api("/api/model?model_name=" + model);
  const groups = {};
  for (const c of m.coefs) (groups[`${c.segment} · ${c.grade}`] ??= []).push(c);
  return (<>
    <h1>Model</h1>
    <p className="sub">Robust (Huber) regression of log price on pop, gem rate, 10-to-9 ratio, era, card type and Pokémon demand.
      {" "}<a href="?model=main">Top 50</a> · <a href="?model=charizard">Charizard-only</a></p>
    <div className="grid g2">{Object.entries(groups).map(([k, rows]) => {
      const fit = m.fits[k.replace(" · ", " | ")];
      return (<div className="panel" key={k}><h2>{k}</h2>
        <p className="tag">{fit ? `${fit.n} cards in fit, R² ${fit.r2}` : ""}</p>
        <table><tbody>{rows.map((r) => (<tr key={r.feature}><td>{r.feature}</td><td className="num mute">{r.effect}</td>
          <td className="num">{r.coefficient.toFixed(3)}</td></tr>))}</tbody></table></div>);
    })}</div>
  </>);
}
