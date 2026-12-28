// 1930 on the published data: one case for each territory, the towns, and the areas.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, nearestTo, join } from "../site/resolve.js";
import { searcher } from "../site/search.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json");
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const find = searcher(all.entities.filter((e) => e.level === "village"));
const on = (id, day) => Object.fromEntries(Object.entries(unitsOn(all, id, day)).map(([l, u]) => [l, u.map((x) => x.id.replace(/^h:/, "")).join()]));
const romania = "regatul-romaniei";

const cases = [  // name searched, id, 1930, state today
  ["Cluj: a village", "Gyalu", "siruta:57911", { district: "plasa-gilau-cluj", county: "judet-cluj", region: "directorat-cluj", state: romania }, "romania"],
  ["Cluj: the city", "Kolozsvár", "siruta:54984", { commune: "oras-cluj-cluj", county: "judet-cluj", region: "directorat-cluj", state: romania }, "romania"],
  ["Cernăuți", "Zastavna", "katottg:UA73060190010067621", { commune: "oras-zastavna-cernauti", county: "judet-cernauti", region: "directorat-cernauti", state: romania }, "ucraina"],
  ["Cahul", "Leova", "cuatm:5701000", { commune: "oras-leova-cahul", county: "judet-cahul", region: "directorat-chisinau", state: romania }, "moldova"],
  ["Durostor", "Accadânlar", "ekatte:24030", { district: "plasa-accadanlar-durostor", county: "judet-durostor", region: "directorat-bucuresti", state: romania }, "bulgaria"],
];
for (const [title, name, id, expected, state] of cases) test(title, () => {
  assert.ok(find(name, 3).some((r) => r.entity.id === id), `${name} is not found`);
  assert.deepEqual(on(id, "1930-07-01"), expected);
  assert.equal(on(id, "2027-01-01").state, state);
  assert.equal(on(id, "1931-01-01").region, undefined, "the source is about 1930 only");
  assert.ok((unitsOn(all, id, "1931-01-01").county ?? []).every((u) => !u.certain && !u.src.includes("rohgis1930")), "the county goes on, but only as possible");
  assert.equal(nearestTo(all, id, "1932-01-01").region[0].id, "h:" + expected.region);
});

test("Sălciile: the map of 1930 agrees with the local sources", () => {
  const [plasa, ...others] = unitsOn(all, "siruta:135155", "1930-07-01").district;
  assert.equal(plasa.id, "h:plasa-draganesti-prahova");
  assert.deepEqual(others, []);
  assert.ok(plasa.src.includes("rohgis1930") && plasa.src.length > 1);
});

test("71 counties, 322 plăși, 172 towns; a town is in no plasă", () => {
  const e = read("rohgis/1930.json").entities, count = (f) => e.filter(f).length;
  assert.deepEqual([count((x) => x.level === "county"), count((x) => x.type === "plasă"), count((x) => x.type === "oraș")], [71, 322, 172]);
  for (const x of e) if (x.type === "oraș") { assert.deepEqual(x.skips, ["district"]); assert.equal(on(x.id, "1930-07-01").district, undefined); }
});

test("areas: closed rings, each line between one or two units, known ids", () => {
  const { arcs, areas } = read("rohgis/1930-areas.json"), used = arcs.map(() => []);
  for (const a of areas) {
    assert.ok(byId.has(a.unit) && byId.has(a.county), a.unit);
    for (const ring of a.rings) {
      const line = ring.map((n) => { used[n < 0 ? ~n : n].push(a.unit); return n < 0 ? [...arcs[~n]].reverse() : arcs[n]; });
      line.forEach((l, i) => assert.deepEqual(l.at(-1), line[(i + 1) % line.length][0], a.unit));
    }
  }
  assert.ok(used.every((u) => u.length === 1 || u.length === 2));
});

test("no place is twice on the map of today", () => {
  const seen = new Map();
  for (const e of all.entities) if (e.level === "village" && e.xref.wikidata) { assert.ok(!seen.has(e.xref.wikidata), `${e.id} and ${seen.get(e.xref.wikidata)}`); seen.set(e.xref.wikidata, e.id); }
  assert.equal(find("Suceava", 5).filter((r) => r.name === "Suceava").length, 1);
});
