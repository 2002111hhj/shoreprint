// Recomputes the tide check server-side from stored scene metrics.
// Input: { before, after } scene records with tide/r4/control fractions.
// Output: observed change (pp), tide delta, matched verdict, control drift.
// Labels match the browser: observed first, model estimates labelled as such.
type Scene = { id: string; date: string; tide: number; r4: number; control_marsh: number };
export const handler = async (event: { before: Scene; after: Scene }) => {
  const { before, after } = event;
  const tideDelta = +(after.tide - before.tide).toFixed(3);
  const r4ChangePp = +((after.r4 - before.r4) * 100).toFixed(1);
  const controlChangePp = +((after.control_marsh - before.control_marsh) * 100).toFixed(1);
  const matched = Math.abs(tideDelta) <= 0.15;
  return { tideDelta, r4ChangePp, controlChangePp, matched,
    verdict: matched ? 'tide-matched pair: observed change, small tide gap'
                     : 'tide mismatch: pair is not comparable without a model estimate' };
};
