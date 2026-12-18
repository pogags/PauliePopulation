import { api, int } from "../../lib";
export default async function Top50() {
  const rows = await api("/api/top50");
  return (<><h1>Top 50 Pokémon</h1><p className="sub">Ranked by graded sales across each Pokémon's 30 highest-priced cards.</p>
    <div className="panel"><table>
      <thead><tr><th>#</th><th>Pokémon</th><th className="num">Graded sales</th><th className="num">Cards pulled</th></tr></thead>
      <tbody>{rows.map((r) => (<tr key={r.pokemon}><td className="mute">{r.rank}</td><td>{r.pokemon}</td>
        <td className="num">{int(r.graded_sales_top_cards)}</td><td className="num">{r.cards_pulled}</td></tr>))}</tbody></table></div></>);
}
