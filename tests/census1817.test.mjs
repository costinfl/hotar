// Bessarabia from 1812 to 1818 on the published data: the census of 1817 and the dates of the ținuturi.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), census = read("trudy/1817.json"), dates = read("tyragetia/1812.json");
const rows = readFileSync(new URL("../builders/tables/census_1817.csv", import.meta.url), "utf8").trimEnd().split("\n").slice(1).map((l) => l.split(","));
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const places = [...new Set(census.claims.flatMap((c) => c.child))].filter((k) => !/^h:(tinut|ocol|oblast)-/.test(k));
const ids = (u, level) => (u[level] ?? []).map((x) => x.id);
const county = (id, day) => (unitsOn(all, id, day).county ?? []).map((x) => [x.id, x.certain]);

test("each ocol of the census has all its numbers, and the ținuturi have the ocoale that the book has", () => {
  const lists = {}, ocoale = {};
  for (const [tinut, ocol, no, kind] of rows) { (lists[`${tinut}/${ocol}/${kind === "б"}`] ??= new Set()).add(+no); if (ocol) (ocoale[tinut] ??= new Set()).add(ocol); }
  for (const [k, numbers] of Object.entries(lists)) assert.deepEqual([...numbers], Array.from({ length: numbers.size }, (_, i) => i + 1), k);
  assert.deepEqual(Object.fromEntries(Object.entries(ocoale).map(([t, o]) => [t, o.size])), { Hotin: 8, Soroca: 7, "Iași": 6, Orheiu: 12, Bender: 4, Codru: 2, Ismail: 4, Greceni: 2 });
});

test("Echimăuți in 1817: ocol, ținut, region and state, all certain; the ținut possible from 1812, and Orhei still after 1818", () => {
  const u = unitsOn(all, "cuatm:6714000", "1817-07-01");
  assert.deepEqual(["district", "county", "region", "state"].map((l) => ids(u, l)), [["h:ocol-nistrul-de-sus-orheiu"], ["h:tinut-orheiu"], ["h:oblast-basarabia"], ["h:imperiul-rus"]]);
  assert.ok(u.district[0].certain && u.county[0].certain);
  assert.deepEqual(county("cuatm:6714000", "1812-07-04"), []);
  assert.deepEqual(county("cuatm:6714000", "1813-01-01"), [["h:tinut-orheiu", false]]);
  assert.deepEqual(county("cuatm:6714000", "1818-05-10"), [["h:tinut-orheiu", true]]);
  assert.deepEqual(county("cuatm:6714000", "1818-07-01"), [["h:tinut-orheiu", false]]);
  assert.deepEqual(county("cuatm:6714000", "1818-11-12"), [["h:tinut-orheiu", true]]);
});

test("the order of 24 July 1816 (Julian): Hotărniceni to Codru, Tomarova renamed Ismail, Chilia's ocol from Bender", () => {
  for (const [id, before, after] of [["cuatm:5333000", "hotarniceni", "codru"], ["cuatm:1722000", "tomarova", "ismail"], ["katottg:UA51080010010086017", "bender", "ismail"]]) {
    assert.deepEqual(county(id, "1816-08-04"), [[`h:tinut-${before}`, false]], id);
    assert.deepEqual(county(id, "1816-08-05"), [[`h:tinut-${after}`, true]], id);
  }
  assert.deepEqual(dates.entities.filter((e) => e.level === "county").length, 10);
});

test("in 1817 every place has one ținut, but for two whose halves the border divided, at most one ocol, and is in the Russian Empire alone", () => {
  assert.ok(places.length > 950, String(places.length));
  const twice = ["cuatm:6215000", "cuatm:6001000"];     // Dîngeni; Nisporeni with Tînjalești
  for (const k of places) {
    const u = unitsOn(all, k, "1817-07-01");
    const n = twice.includes(k) ? 2 : 1;
    assert.equal(ids(u, "county").length, n, k); assert.ok(ids(u, "district").length <= n, k); assert.deepEqual(ids(u, "state"), ["h:imperiul-rus"], k);
  }
});

test("a place without a match has a name and no point; farms, stations and monasteries are left out", () => {
  const matched = new Set(rows.flatMap((r) => r.at(-2).split("|"))), own = census.entities.filter((e) => e.level === "village" && !matched.has(e.id));
  assert.ok(own.length > 0 && own.length <= 39, String(own.length));
  for (const e of own) assert.ok(/^h:sat-[a-z0-9-]+-tinut-[a-z]+$/.test(e.id) && e.names[0].name.length > 2 && !e.coord, e.id);
  assert.ok(rows.filter((r) => r.at(-1) === "left out").every((r) => !r.at(-2) && !["т", "с", "б"].includes(r[3])));
  assert.ok(index.periods.some((p) => p.area === "areaBessarabia" && p.day === "1817-07-01"));
});

test("the second reading: places known by the census's own words, and the ocol they had", () => {
  for (const [id, name, ocol] of [["katottg:UA73040170250041549", "Жаботиница", "nistrul-de-jos-hotin"], ["cuatm:1032000", "Лицены", "hotarniceni-codru"], ["cuatm:9622000", "Каназа", "bugeac-bender"]]) {
    assert.deepEqual(ids(unitsOn(all, id, "1817-07-01"), "district"), [`h:ocol-${ocol}`], id);
    assert.ok(census.entities.find((e) => e.id === id).names.some((n) => n.name === name), name);
  }
  assert.deepEqual(county("cuatm:6215000", "1817-07-01").map(([id]) => id).sort(), ["h:tinut-hotin", "h:tinut-iasi"], "Dîngeni");
});
