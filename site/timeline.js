// The history of a place as steps in time, made from the same claims that answer for one day (resolve.js).
import { changeRange, unitsOn } from "./resolve.js";

const DAY = 864e5, move = (day, n) => new Date(Date.parse(`${day}T00:00:00Z`) + n * DAY).toISOString().slice(0, 10);
const YEAR = 367;                                          // a change on an unknown day of a year is no step of its own
const days = (s) => (Date.parse(s.to) - Date.parse(s.from)) / DAY + 1;
/** The units that count at a level: the certain ones if there are any. */
const best = (units = []) => { const sure = units.filter((u) => u.certain); return sure.length ? sure : units; };
const key = (units, levels) => levels.map((l) => best(units[l]).map((u) => u.id).sort().join("+")).join("|");
const BELOW = ["commune", "district", "county", "region"];

/**
 * The history from the day `first` to `today`, oldest first:
 * [{ from, to, open, now, state: [unit], steps: [{ from, to, open, now, sometime, units: { level: [unit] }, names, notes, src }] }].
 * One entry for each state (or none: a gap). A step without `units` is a time for which no source gives more than the state.
 * `from` and `to` are the first and last day; `open`: it began earlier; `now`: it still holds;
 * `attested`: known on `from`, and the day on which it began is not; `sometime`: the source speaks
 * about one unknown time between them. `names` are the names that the sources of the step give the place itself; `notes` are what a list of one day says about it (part of a village, later joined to another).
 */
export function timeline(data, id, first, today) {
  const byChild = timeline.index.get(data) ?? new Map();
  if (!timeline.index.has(data)) { for (const c of data.claims) byChild.has(c.child) ? byChild.get(c.child).push(c) : byChild.set(c.child, [c]); timeline.index.set(data, byChild); timeline.names.set(data, new Map(data.entities.map((e) => [e.id, e.names]))); }
  const cuts = new Set([first]), changes = new Set([first]), seen = new Set(), queue = [id];
  while (queue.length) {
    const child = queue.pop();
    if (seen.has(child)) continue;
    seen.add(child);
    for (const c of byChild.get(child) ?? []) {
      queue.push(c.parent);
      if (c.from) for (const d of changeRange(c.from)) { cuts.add(d); if (!c.fromAttested) changes.add(d); }
      if (c.to) { const [a, b] = changeRange(c.to); for (const d of a === b ? [a] : [a, move(b, 1)]) { cuts.add(d); if (!c.toAttested) changes.add(d); } }
    }
  }
  const at = [...cuts].filter((d) => d >= first && d <= today).sort();
  let slices = at.map((from, i) => ({ from, to: at[i + 1] ? move(at[i + 1], -1) : today, units: unitsOn(data, id, from) }));
  const all = [...BELOW, "state"], merge = (list, same) => list.reduce((out, s) => { const last = out.at(-1); if (last && same(last, s)) { last.to = s.to; last.parts.push(s); } else out.push({ ...s, parts: [s] }); return out; }, []);
  /** The units of a step: certain when they are so in a part of it; `partly` when it is only possible for more than a year of it. */
  const unitsOf = (parts, level) => {
    const out = new Map();
    for (const u of parts.flatMap((p) => best(p.units[level]).map((u) => ({ ...u, partly: !!u.partly || (!u.certain && days(p) > YEAR) })))) { const old = out.get(u.id); out.set(u.id, old ? { ...old, certain: old.certain || u.certain, partly: old.partly || u.partly, preferred: old.preferred || u.preferred, src: [...new Set([...old.src, ...u.src])] } : u); }
    return [...out.values()];
  };
  slices = merge(slices, (a, b) => key(a.units, all) === key(b.units, all)).map(({ parts, ...s }) => ({ ...s, units: Object.fromEntries(all.filter((l) => s.units[l]).map((l) => [l, unitsOf(parts, l)])) }));
  // the year in which one unit followed another, on a day that the source does not give, belongs to both of them
  slices = slices.filter((s, i) => {
    const before = slices[i - 1], after = slices[i + 1];
    if (!before || !after || days(s) > YEAR || !all.some((l) => s.units[l]?.some((u) => !u.certain))) return true;
    const around = new Set([before, after].flatMap((x) => all.flatMap((l) => (x.units[l] ?? []).map((u) => u.id))));
    if (!all.every((l) => (s.units[l] ?? []).every((u) => around.has(u.id) && (!u.certain || [before, after].every((x) => x.units[l]?.some((o) => o.id === u.id)))))) return true;
    before.to = s.to; after.from = s.from;
    return false;
  });
  const named = timeline.names.get(data).get(id) ?? [], own = byChild.get(id) ?? [];
  const during = (c, s) => (!c.from || changeRange(c.from)[0] <= s.to) && (!c.to || changeRange(c.to)[1] >= s.from) && !(c.to?.length === 10 && c.to <= s.from);
  const namesIn = (step, claims) => {
    const dated = named.filter((n) => n.from && n.to && during(n, step));
    if (dated.length) return dated;
    const src = new Set(claims.flatMap((c) => c.src));
    const old = named.filter((n) => n.lang === "ro" && n.src?.some((x) => x !== "wikidata" && src.has(x)));
    return old.length || !src.has("wikidata") ? old : named.filter((n) => n.lang === "ro" && n.src?.includes("wikidata")).slice(0, 1);      // its other names there have no date
  };
  const ends = (s) => ({ from: s.from, to: s.to, open: s.from === first, now: s.to === today, attested: !changes.has(s.from) });
  const eras = merge(slices, (a, b) => key(a.units, ["state"]) === key(b.units, ["state"]));
  return eras.map((era) => {
    const steps = merge(era.parts, (a, b) => key(a.units, BELOW) === key(b.units, BELOW)).map((s) => {
      const units = Object.fromEntries(BELOW.filter((l) => s.units[l]).map((l) => [l, unitsOf(s.parts, l)])), all = Object.values(units).flat(), step = ends(s);
      if (!all.length) return step;
      const claims = own.filter((c) => during(c, s));
      return {
        ...step, units, names: namesIn(s, claims), notes: [...new Set(claims.filter((c) => c.note && c.fromAttested && c.toAttested && units.commune?.some((u) => u.id === c.parent)).map((c) => c.note))], src: [...new Set(all.flatMap((u) => u.src))],
        sometime: all.every((u) => !u.certain) && own.some((c) => c.from?.includes("..") && c.from === c.to && changeRange(c.from).join() === [s.from, s.to].join()),
      };
    });
    // a few months without a source between two known dates are seen from the dates
    return { ...ends(era), state: unitsOf(era.parts, "state"), steps: steps.filter((s) => s.units || steps.length === 1 || days(s) > YEAR) };
  }).filter((era, i, list) => era.state.length || days(era) > YEAR || !i || i === list.length - 1);
}
timeline.index = new WeakMap(); timeline.names = new WeakMap();
