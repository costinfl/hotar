// How much is known, for site/status.html → site/status.json. Run it after a build that changes the data (tests/status.test.mjs asks for it):
//   node tools/status.mjs
// For each period and level it counts today's places: `some` = the level is known on one date of the period at least,
// `all` = the share of the period's sample years (every fifth) with a certain answer. Every third place is asked.
import { readFileSync, writeFileSync } from "node:fs";
import { join, unitsOn } from "../site/resolve.js";

const root = new URL("../site/data/", import.meta.url), read = (p) => JSON.parse(readFileSync(new URL(p, root), "utf8"));
const LEVELS = ["state", "county", "district", "commune"];
// Communes exist since 1864; no district between county and commune since 1968; the regions of 1950-1968 stand for the counties.
// Places outside today's Romania are counted until 1939: later only their states are in the plan.
export const PERIODS = [
  { from: 1775, to: 1863, levels: ["state", "county", "district"] },
  { from: 1864, to: 1918, levels: LEVELS },
  { from: 1919, to: 1939, levels: LEVELS },
  { from: 1940, to: 1949, levels: LEVELS, romania: true },
  { from: 1950, to: 1967, levels: LEVELS, romania: true, region: true },
  { from: 1968, to: 1989, levels: ["state", "county", "commune"], romania: true },
  { from: 1990, to: new Date().getUTCFullYear(), levels: ["state", "county", "commune"], romania: true },
];

const index = read("index.json"), all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const present = new Set(all.entities.filter((e) => e.level === "village").map((e) => e.id));
const places = [...present].filter((id) => /^(siruta|cuatm|katottg|ekatte):/.test(id)).sort().filter((_, i) => i % 3 === 0);
const special = [...new Set(index.periods.map((p) => p.day).filter(Boolean))];
const rows = PERIODS.map((p) => {
  const ask = p.romania ? places.filter((id) => id.startsWith("siruta:")) : places;
  const years = []; for (let y = p.from + 2; y <= p.to; y += 5) years.push(`${y}-07-01`);
  const extra = special.filter((d) => +d.slice(0, 4) >= p.from && +d.slice(0, 4) <= p.to);
  const some = Object.fromEntries(p.levels.map((l) => [l, 0])), every = { ...some };
  for (const id of ask) {
    const seen = new Set();
    for (const [i, day] of [...years, ...extra].entries()) {
      const units = unitsOn(all, id, day);
      for (const l of p.levels) {
        const found = units[l === "county" && p.region ? "region" : l];
        if (!found) continue;
        seen.add(l);
        if (i < years.length && found.some((u) => u.certain)) every[l]++;
      }
    }
    for (const l of seen) some[l]++;
  }
  const share = (n, of) => Math.floor(n / of * 100);
  return { from: p.from, to: p.to, levels: Object.fromEntries(p.levels.map((l) => [l, { some: share(some[l], ask.length), all: share(every[l], ask.length * years.length) }])) };
});
const mean = (pick) => Math.round(rows.reduce((n, r) => { const v = Object.values(r.levels); return n + v.reduce((m, x) => m + x[pick], 0) / v.length; }, 0) / rows.length);
// Places of the lists that have neither a match today nor an explanation: the last columns but `unit` are today, match
const open = Object.fromEntries([[1817, "census_1817"], [1820, "catagrafie_1820"], [1831, "catagrafie_1831"], [1832, "catagrafie_1832"], [1859, "places_1859"], [1896, "grigorovitza_1896"], [1904, "arbore_1904"], [1907, "togan_1907"], [1931, "communes_1931"], [1941, "communes_1941"], [1956, "census_1956"]].map(([year, file]) => {
  const [head, ...lines] = readFileSync(new URL(`../builders/tables/${file}.csv`, import.meta.url), "utf8").trimEnd().split("\n").map((l) => l.split(","));
  const at = head.indexOf("today") - head.length;
  return [year, lines.filter((l) => !l.at(at) && !["merged", "deserted", "left out", "abroad"].includes(l.at(at + 1))).length];
}));
const out = { format: 1, data: index.generated_at, open, overall: { some: mean("some"), all: mean("all") }, periods: rows };
writeFileSync(new URL("../status.json", root), JSON.stringify(out, null, 1) + "\n");
console.log(places.length, "places;", JSON.stringify(out));
