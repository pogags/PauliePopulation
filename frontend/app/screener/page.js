import ScoreScreen from "../../components/ScoreScreen";
export default async function Page({ searchParams }) {
  return <ScoreScreen model="main" title="Underrated screener"
    sub="PSA 9 and PSA 10 cards priced below what the model expects for their pop, gem rate, era and type. Score is model price divided by actual price."
    sp={await searchParams} />;
}
