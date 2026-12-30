// The communes of Bukovina about 1896 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("grigorovitza/1896.json"), DAY = "1896-12-31";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(file.entities.map((e) => [e.id, e])), places = [...new Set(file.claims.flatMap((c) => c.child))].filter((id) => (byId.get(id)?.level ?? "village") === "village");
const sure = (id, level, day = DAY) => (unitsOn(all, id, day)[level] ?? []).filter((x) => x.certain).map((x) => x.id).sort();
const on = (id) => ["commune", "district", "region", "state"].map((l) => sure(id, l).join("+"));

test("the numbers of communes and towns, and the period of the slider", () => {
  const count = (type) => file.entities.filter((e) => e.type === type).length;
  assert.deepEqual([count("comună rurală"), count("târg"), count("oraș")], [280, 19, 4]);
  assert.deepEqual(index.periods.find((p) => p.area === "areaBukovina").levels, ["commune", "district", "region", "state"]);
});

test("a commune, a hamlet, the city of Cernăuți, a village without a point", () => {
  assert.deepEqual(on("siruta:150301"), ["h:gemeinde-straja-radautz", "h:bezirk-radautz", "h:bucovina", "h:austro-ungaria"]);
  assert.deepEqual(on("siruta:149566"), ["h:gemeinde-rusii-moldovitei-kimpolung", "h:bezirk-kimpolung", "h:bucovina", "h:austro-ungaria"]);     // Demacușa
  assert.deepEqual(on("katottg:UA73060610010033137"), ["h:stadt-czernowitz", "", "h:bucovina", "h:austro-ungaria"]);
  assert.deepEqual(on("h:sat-luca-comuna-luca-judet-cernauti"), ["h:gemeinde-luca-kotzmann", "h:bezirk-kotzmann", "h:bucovina", "h:austro-ungaria"]);
});

test("certain on one day, possible until 1918, unknown before October 1893", () => {
  const commune = (day) => (unitsOn(all, "siruta:150301", day).commune ?? []).map((u) => [u.id, u.certain]);
  assert.deepEqual(commune("1895-01-01"), [["h:gemeinde-straja-radautz", false]]); assert.deepEqual(commune("1914-01-01"), [["h:gemeinde-straja-radautz", false]]);
  assert.deepEqual(commune("1893-09-30"), []); assert.deepEqual(commune("1918-12-31"), []);
});

test("every place is in Bukovina and Austria-Hungary; both sources are shown where they disagree", () => {
  const two = [], states = [];
  for (const id of places) {
    assert.ok(sure(id, "region").includes("h:bucovina"), id); assert.ok(sure(id, "state").includes("h:austro-ungaria"), id); assert.ok(sure(id, "commune").length, id);
    if (sure(id, "district").length > 1) two.push(id); if (sure(id, "state").length > 1) states.push(id);
  }
  assert.equal(places.length, 357); assert.equal(two.length, 10); assert.deepEqual(states.sort(), ["katottg:UA73060090060029768", "siruta:146334", "siruta:38198"]);
  assert.deepEqual(sure("siruta:149469", "district"), ["h:bezirk-gurahumora", "h:bezirk-suczawa"]);     // Liteni
});

test("two communes that are one village today", () => {
  assert.deepEqual(sure("siruta:148701", "commune"), ["h:gemeinde-fratautul-vechiu-nemtesc-radautz", "h:gemeinde-fratautul-vechiu-rominesc-radautz"]);
  assert.ok(file.claims.some((c) => c.note === "Part of it: the book lists Mămăeștii-de-Jos and Mămăeștii-de-Sus."));
});
