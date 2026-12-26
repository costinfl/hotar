// 21 February 1956 on the published data: cases in every kind of place, and the totals of the census.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, nearestTo, join } from "../site/resolve.js";
import { searcher } from "../site/search.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("census/1956.json"), DAY = "1956-02-21";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const on = (id, day = DAY) => Object.fromEntries(Object.entries(unitsOn(all, id, day)).map(([l, u]) => [l, u.map((x) => x.id.replace(/^h:/, "")).join()]));
const name = (id) => byId.get(id).names[0].name;

test("Sălciile: raionul Cricov, regiunea Ploiești", () => {
  const u = unitsOn(all, "siruta:135155", DAY);
  assert.deepEqual(u.commune.map((x) => x.id), ["siruta:135146"], "the commune of the census is today's commune");
  const cricov = u.district.find((x) => x.id === "h:raion-cricov");
  assert.ok(cricov.certain && cricov.src.includes("census1956") && cricov.src.includes("acor"));
  assert.ok(u.district.some((x) => x.id === "h:raion-mizil"), "the other sources stay");
  assert.deepEqual(u.region.map((x) => x.id), ["h:regiune-ploiesti"]);
  assert.ok(u.region[0].src.includes("census1956"));
  assert.deepEqual(u.state.map((x) => x.id), ["h:rpr"]);
});

const cases = [
  ["Cluj, a city outside the raions", "siruta:54984", { commune: "oras-cluj-regiune-cluj", region: "regiune-cluj", state: "rpr" }],
  ["Gilău", "siruta:57911", { commune: "siruta:57902", district: "raion-cluj", region: "regiune-cluj", state: "rpr" }],
  ["Bucharest", "siruta:179132", { commune: "oras-bucuresti-oras-bucuresti-republican", region: "oras-bucuresti-republican", state: "rpr" }],
];
for (const [title, id, expected] of cases) test(title, () => {
  assert.deepEqual(on(id), expected);
  const outside = byId.get(unitsOn(all, id, DAY).commune[0].id).skips?.includes("district") ?? false;
  assert.equal(outside, !expected.district);
});

test("one day only: nothing is said about the day after, but it is offered as the nearest", () => {
  assert.equal(on("siruta:57911", "1956-02-22").district, undefined);
  assert.equal(nearestTo(all, "siruta:57911", "1957-01-01").district[0].id, "h:raion-cluj");
  assert.equal(index.periods.find((p) => p.from === 1956).day, DAY);
});

test("the totals of the census: 16 regions and the capital, 192 raions and its 8, 4314 communes, 171 towns", () => {
  const count = (f) => file.entities.filter(f).length;
  assert.equal(count((e) => e.type === "regiune"), 16);
  assert.equal(count((e) => e.type === "raion"), 200);
  assert.equal(count((e) => e.type === "comună"), 4314);
  assert.equal(count((e) => e.level === "commune" && e.type === "oraș"), 171);
});

test("every place has a chain to the state, in one commune unless it is several places of the census", () => {
  const up = new Map();
  for (const c of file.claims) for (const k of c.child) up.set(k, [...(up.get(k) ?? []), c]);
  let twice = 0, places = 0;
  for (const [id, claims] of up) {
    if (id.startsWith("h:") && !id.startsWith("h:sat-")) { assert.equal(claims.length, 1, id); continue; }
    places++;
    assert.ok(all.alias.has(id) || byId.has(id), id);
    if (claims.length > 1) { twice++; assert.ok(claims.every((c) => /^Part of it/.test(c.note)), id); }
    for (let at = claims[0].parent, n = 0; at !== "h:rpr"; at = up.get(at)[0].parent) assert.ok(++n < 5, id);
  }
  assert.ok(places > 14600 && twice < 5, `${places} ${twice}`);
});

test("a place that is not found today keeps the name of the census, and can be searched", () => {
  const gone = file.entities.filter((e) => e.level === "village" && e.id.startsWith("h:sat-"));
  assert.ok(gone.length > 700 && gone.length < 800, String(gone.length));
  const find = searcher(all.entities.filter((e) => e.level === "village"));
  const one = gone.find((e) => e.names[0].name === "Bocșa-Romînă");
  assert.ok(find("Bocșa-Romînă", 10).some((r) => r.entity.id === one.id));
  assert.equal(on(one.id).district, "raion-resita");
});

test("the population figures of the census are not published", () => {
  const table = readFileSync(new URL("../builders/tables/census_1956.csv", import.meta.url), "utf8");
  assert.equal(table.split("\n")[0], "region,raion,commune,kind,village,page,today,match");
});
