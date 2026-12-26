// Which units a place belonged to on a day. Pure, no imports: used by the site and copied by Meridian.
// The rules are in docs/data-format.md; tests/fixtures/salciile.json is the shared fixture.

export const LEVELS = ["village", "commune", "district", "county", "region", "state"];
const ABOUT_YEARS = 2;   // "1844~" = 1842..1846, as Meridian's ABOUT_SPAN_YEARS

const pad = (n, w) => String(n).padStart(w, "0");
const lastDay = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();

function period(text) {
  const m = /^(\d{4})(?:-(\d\d)(?:-(\d\d))?)?$/.exec(text);
  if (!m) throw new Error(`not a date: ${text}`);
  const [, y, mo, d] = m;
  if (mo && (+mo < 1 || +mo > 12)) throw new Error(`not a date: ${text}`);
  if (d && (+d < 1 || +d > lastDay(+y, +mo))) throw new Error(`not a date: ${text}`);
  return [`${y}-${mo ?? "01"}-${d ?? "01"}`, `${y}-${mo ?? "12"}-${d ?? pad(lastDay(+y, +(mo ?? 12)), 2)}`];
}

/** A written date → the first and last day on which the change can have happened. */
export function changeRange(text) {
  if (text.includes("..")) {
    const [a, b] = text.split("..");
    const range = [period(a)[0], period(b)[1]];
    if (range[0] > range[1]) throw new Error(`range ends before it starts: ${text}`);
    return range;
  }
  if (text.endsWith("~")) {
    const y = /^(\d{4})~$/.exec(text)?.[1];
    if (!y) throw new Error(`"~" needs a year: ${text}`);
    return [`${pad(+y - ABOUT_YEARS, 4)}-01-01`, `${pad(+y + ABOUT_YEARS, 4)}-12-31`];
  }
  return period(text);
}

/** "certain", "possible" or null: does the claim hold on this day (YYYY-MM-DD)? `to` is the day of the change. */
export function holds(claim, day) {
  const [start0, start1] = claim.from ? changeRange(claim.from) : ["", ""];
  const [end0, end1] = claim.to ? changeRange(claim.to) : ["9999-99", "9999-99"];
  // an exact end is the first day out of force; an uncertain end may still fall on its last possible day
  if (day < start0 || (end0 === end1 ? day >= end1 : day > end1)) return null;
  return day >= start1 && day < end0 ? "certain" : "possible";
}

/**
 * The units above a place on a day, by level: { commune: [{ id, certain, preferred, src }], … }.
 * A level that is absent is a gap in the data.
 */
export function unitsOn(data, placeId, day) {
  const level = new Map(data.entities.map((e) => [e.id, e.level]));
  const byChild = Map.groupBy ? Map.groupBy(data.claims, (c) => c.child) : data.claims.reduce((m, c) => m.set(c.child, [...(m.get(c.child) ?? []), c]), new Map());
  const found = new Map();
  const walk = (id, certain, path) => {
    for (const claim of byChild.get(id) ?? []) {
      if (path.includes(claim.parent)) continue;
      const how = holds(claim, day);
      if (!how) continue;
      const sure = certain && how === "certain";
      const old = found.get(claim.parent);
      found.set(claim.parent, {
        id: claim.parent, certain: sure || !!old?.certain, preferred: !!claim.preferred || !!old?.preferred,
        src: [...new Set([...(old?.src ?? []), ...claim.src])],
      });
      walk(claim.parent, sure, [...path, claim.parent]);
    }
  };
  walk(placeId, true, [placeId]);
  const out = {};
  for (const l of LEVELS) {
    const units = [...found.values()].filter((u) => level.get(u.id) === l);
    if (units.length) out[l] = units.sort((a, b) => b.preferred - a.preferred || b.certain - a.certain || a.id.localeCompare(b.id));
  }
  return out;
}

/** Problems in a data set, as sentences; [] when it is sound. */
export function check(data) {
  const out = [], byId = new Map();
  for (const e of data.entities) {
    if (byId.has(e.id)) out.push(`${e.id}: used twice`);
    if (!LEVELS.includes(e.level)) out.push(`${e.id}: unknown level ${e.level}`);
    if (!e.names?.length) out.push(`${e.id}: no name`);
    byId.set(e.id, e);
  }
  data.claims.forEach((c, i) => {
    const at = `claim ${i} (${c.child} in ${c.parent})`;
    const child = byId.get(c.child), parent = byId.get(c.parent);
    if (!child || !parent) out.push(`${at}: unknown entity`);
    else if (LEVELS.indexOf(parent.level) <= LEVELS.indexOf(child.level)) out.push(`${at}: the parent is not at a higher level`);
    if (!c.src?.length) out.push(`${at}: no source`);
    for (const s of c.src ?? []) if (!data.sources[s]) out.push(`${at}: unknown source ${s}`);
    if (c.preferred && !c.note) out.push(`${at}: preferred without a reason`);
    try {
      const a = c.from && changeRange(c.from), b = c.to && changeRange(c.to);
      if (a && b && a[0] > b[1]) out.push(`${at}: ends before it starts`);
    } catch (e) { out.push(`${at}: ${e.message}`); }
  });
  return out;
}
