// Bessarabia in 1859 on the published data: the uezds and police sections of the official list.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("spiski/1859.json"), DAY = "1859-07-01";
const rows = readFileSync(new URL("../builders/tables/places_1859.csv", import.meta.url), "utf8").trimEnd().split("\n").slice(1).map((l) => l.split(","));
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const places = [...new Set(file.claims.flatMap((c) => c.child))].filter((k) => !/^h:(uezd|uciastoc|oblast)-/.test(k));
const ids = (u, level) => (u[level] ?? []).map((x) => x.id);

test("the 1,298 numbers of the list are complete, and each uezd has as many as the book's own table says", () => {
  assert.deepEqual(rows.map((r) => +r[2]), Array.from({ length: 1298 }, (_, i) => i + 1));
  const count = {}; for (const [uezd] of rows) count[uezd] = (count[uezd] ?? 0) + 1;
  assert.deepEqual(count, { "Chișinău": 172, Acherman: 171, Bender: 119, Orheiu: 222, Soroca: 210, Hotin: 193, "Iași": 211 });
});

test("Echimăuți: second police section of Orhei, certain in 1859; the section unknown the year before, both the year after", () => {
  const u = unitsOn(all, "cuatm:6714000", DAY);
  assert.deepEqual(["district", "county", "region", "state"].map((l) => ids(u, l)), [["h:uciastoc-2-orheiu"], ["h:uezd-orheiu"], ["h:oblast-basarabia"], ["h:imperiul-rus"]]);
  assert.ok(u.district[0].certain && u.county[0].certain);
  for (const d of ["1858-12-31", "1860-01-01"]) assert.equal(unitsOn(all, "cuatm:6714000", d).district, undefined);
  assert.deepEqual(ids(unitsOn(all, "cuatm:6714000", "1858-12-31"), "county"), ["h:uezd-orheiu"]);
  assert.equal(unitsOn(all, "cuatm:6714000", "1860-01-01").county, undefined);
});

test("Bălți: seat of the uezd of Iași, in no police section; its uezd has its own name in 1904", () => {
  const balti = unitsOn(all, "cuatm:0301000", DAY);
  assert.deepEqual(ids(balti, "county"), ["h:uezd-iasi"]); assert.equal(balti.district, undefined);
  assert.deepEqual(ids(unitsOn(all, "cuatm:0301000", "1902-07-01"), "county"), ["h:uezd-balti"]);
});

test("7 uezds and 30 police sections; every settlement has one uezd, at most one section, and one state: the Russian Empire", () => {
  const count = (l) => file.entities.filter((e) => e.level === l).length;
  assert.deepEqual([count("region"), count("county"), count("district"), count("commune")], [1, 7, 30, 0]);
  assert.ok(places.length > 1150, String(places.length));
  for (const k of places) {
    const u = unitsOn(all, k, DAY);
    assert.equal(ids(u, "county").length, 1, k); assert.ok(ids(u, "district").length <= 1, k); assert.deepEqual(ids(u, "state"), ["h:imperiul-rus"], k);
  }
});

test("the south that went to Moldavia in 1856 is not in the list", () => {
  for (const k of ["cuatm:1701000", "katottg:UA51080030010013501"].filter((k) => all.entities.some((e) => e.id === k))) {
    const u = unitsOn(all, k, DAY); assert.equal(u.county, undefined, k); assert.deepEqual(ids(u, "state"), ["h:principatele-unite"], k);
  }
});

test("a settlement without a match has a name and no point; stations, farms and monasteries are left out", () => {
  const matched = new Set(rows.flatMap((r) => r.at(-2).split("|"))), own = file.entities.filter((e) => e.level === "village" && !matched.has(e.id));
  assert.ok(own.length > 0 && own.length <= 22, String(own.length));
  for (const e of own) assert.ok(/^h:sat-[a-z0-9-]+-uezd-[a-z]+$/.test(e.id) && e.names[0].name.length > 2 && !e.coord, e.id);
  assert.ok(rows.filter((r) => r.at(-1) === "left out").every((r) => !r.at(-2) && !["г", "с", "д", "сл", "кол", "м"].includes(r[3])));
  assert.ok(index.periods.some((p) => p.area === "areaBessarabia" && p.day === DAY));
});

test("the second reading: the names of 1859 are on the places that the dictionary of 1904 gives them", () => {
  for (const [id, name, section] of [["cuatm:5337000", "Одая-Деларюлуй", "1-chisinau"], ["cuatm:4123000", "Фонтына-Ноу", "2-iasi"], ["h:sat-heredeuca-comuna-badragii-vechi-judet-hotin", "Раковец", "3-hotin"]]) {
    assert.deepEqual(ids(unitsOn(all, id, DAY), "district"), [`h:uciastoc-${section}`], id);
    assert.ok(file.entities.find((e) => e.id === id).names.some((n) => n.name === name), name);
  }
  const petricani = "h:sat-petricani-volost-siret-chisinau";
  for (const day of ["1817-07-01", DAY, "1902-07-01"]) assert.equal(ids(unitsOn(all, petricani, day), "county").length, 1, day);
});
