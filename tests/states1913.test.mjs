// The states since 1913 on the published data: who had a place after each change of a border, and what stays open.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";
import { timeline } from "../site/timeline.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const state = (id, day) => (unitsOn(all, id, day).state ?? []).map((u) => u.id.slice(2) + (u.certain ? "" : "?")).join("+");
const K = "regatul-romaniei", H = "ungaria-regat", S = "urss", B = "bulgaria-tarat";
const days = ["1939-07-01", "1940-07-15", "1940-08-31", "1940-09-08", "1942-07-01", "1944-06-01", "1945-02-01", "1946-01-01", "1950-07-01", "1970-07-01", "1995-07-01"];
const cases = [
  ["București", "siruta:179132", [K, K, K, K, K, `${K}?`, `${K}?`, K, "rpr", "rsr", "romania"]],
  ["Cluj-Napoca", "siruta:54984", [K, K, H, H, H, `${H}?`, "", K, "rpr", "rsr", "romania"]],
  ["Chișinău", "cuatm:0101000", [K, S, S, S, `${K}+${S}`, S, S, S, S, S, "moldova"]],
  ["Cernăuți", "katottg:UA73060610010033137", [K, S, S, S, `${K}+${S}`, S, S, S, S, S, "ucraina"]],
  ["Accadânlar", "ekatte:24030", [K, K, K, B, B, B, B, B, "bulgaria-populara", "bulgaria-populara", "bulgaria"]],
];
for (const [name, id, wanted] of cases) test(name, () => assert.deepEqual(days.map((d) => state(id, d)), wanted));

test("the Soviet republics are regions of the Soviet Union", () => {
  assert.equal(unitsOn(all, "cuatm:0101000", "1960-01-01").region[0].id, "h:rss-moldoveneasca");
  assert.equal(unitsOn(all, "katottg:UA73060610010033137", "1960-01-01").region[0].id, "h:rss-ucraineana");
  const step = timeline(all, "cuatm:0101000", "1775-01-01", "2100-01-01").flatMap((e) => e.steps).findLast((s) => s.units?.region?.[0].id === "h:rss-moldoveneasca");
  assert.ok(step.units.region[0].certain, "only its first year is uncertain");
});
test("every place is in the state of its register today, and has one on every day but in the open months", () => {
  const today = { siruta: "h:romania", cuatm: "h:moldova", katottg: "h:ucraina", ekatte: "h:bulgaria" };
  for (const p of all.entities) if (p.level === "village" && p.coord) {
    const now = unitsOn(all, p.id, "2100-01-01").state ?? [], own = today[p.id.split(":")[0]];
    if (own) assert.deepEqual(now.map((u) => u.id), [own], p.id);
    for (const day of ["1940-12-01", "1941-08-01", "1950-01-01", "1980-01-01", "1991-10-01"]) assert.ok(unitsOn(all, p.id, day).state, `${p.id} ${day}`);
  }
});
test("a state's name on the map belongs to a known state", () => {
  for (const l of read("ohm/borders-1913.json").labels) assert.equal(byId.get(l.unit)?.level, "state", l.unit);
});

test("the villages of the Banat that came to Romania in 1924", () => {
  const Y = "regatul-sarbilor-croatilor-si-slovenilor", on = (id) => ["1918-12-05", "1920-12-31", "1924-01-01", "1924-04-11", "1930-06-01"].map((d) => state(id, d));
  for (const id of ["siruta:155500", "siruta:155733", "siruta:155742", "siruta:51403"]) assert.deepEqual(on(id), [Y, Y, Y, K, K], id);
  for (const id of ["siruta:156286", "siruta:159151", "siruta:159188", "siruta:156455", "siruta:155653", "siruta:157415", "siruta:157371"]) {
    const [a, b, c, d, e] = on(id); assert.deepEqual([a, b, c.split("+").sort(), d, e], [Y, Y, [`${K}?`, `${Y}?`], K, K], id);
  }
  assert.deepEqual(state("siruta:54591", "1920-12-31").split("+").sort(), [K, `${Y}?`]);
  assert.equal(state("siruta:156302", "1920-12-31"), K);      // Checea: only its Croatian half was on the other side
});
