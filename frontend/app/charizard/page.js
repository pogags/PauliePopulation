import ScoreScreen from "../../components/ScoreScreen";
export default async function Page({ searchParams }) {
  return <ScoreScreen model="charizard" title="Charizard"
    sub="Every Charizard with pop data, scored by a Charizard-only model, so each card is compared with other Charizards."
    sp={await searchParams} />;
}
