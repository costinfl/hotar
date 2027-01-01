// Moldavia in 1820 on the published data: the units of the census, the three ținuturi that are lost, and one place for both censuses.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("istrati/1820.json"), later = read("istrati/1832.json"), DAY = "1820-07-01";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const on = (id, day = DAY) => { const u = unitsOn(all, id, day); return ["district", "county", "state"].map((l) => (u[l] ?? []).filter((x) => x.certain).map((x) => x.id).join("+")); };

test("13 ținuturi and 59 ocoale, all of them also in 1832", () => {
  const ids = (f, level) => f.entities.filter((e) => e.level === level).map((e) => e.id);
  assert.equal(ids(file, "county").length, 13);
  assert.equal(ids(file, "district").length, 59);
  for (const level of ["county", "district"]) for (const id of ids(file, level)) assert.ok(ids(later, level).includes(id), id);
  for (const n of ["tecuci", "covurlui", "tutova"]) assert.ok(!ids(file, "county").includes(`h:tinut-${n}-moldova`), n);
  assert.ok(index.periods.some((p) => p.area === "areaMoldavia" && p.day === DAY));
});

test("a village, a town, Herța, a place whose ținut changed, and a place of a lost register", () => {
  assert.deepEqual(on("siruta:96487"), ["h:ocol-bahluiul-harlau-moldova", "h:tinut-harlau-moldova", "h:tara-moldovei"]);     // Cotnari
  assert.deepEqual(on("siruta:174753"), ["", "h:tinut-putna-moldova", "h:tara-moldovei"]);     // Focșani
  assert.deepEqual(on("katottg:UA73060130010067568"), ["", "h:tinut-herta-moldova", "h:tara-moldovei"]);
  assert.equal(on("siruta:121974")[1], "h:tinut-neamt-moldova");     // Orțăști
  assert.equal(on("siruta:121974", "1832-07-01")[1], "h:tinut-suceava-moldova");
  assert.deepEqual(on("siruta:76120"), ["", "", "h:tara-moldovei"], "Covurlui is a gap");     // Costache Negri
  assert.deepEqual(on("siruta:96487", "1825-07-01"), ["", "", "h:tara-moldovei"], "nothing about another year");
});

test("every place has one parent, but for four that the census lists in two ocoale, and is in Moldavia in every source", () => {
  const twice = ["rohgis:008120", "siruta:37128", "siruta:95300", "siruta:97250"];     // Trestiana, Bivolari, Tomești, Grajduri
  const up = new Map();
  for (const c of file.claims) { assert.deepEqual([c.from, c.to], ["1820-01-01", "1821-01-01"]); for (const k of c.child) up.set(k, [...(up.get(k) ?? []), c.parent]); }
  let found = 0;
  for (const [id, parents] of up) if (!/^h:(tinut|ocol)-/.test(id)) {
    assert.equal(parents.length, twice.includes(id) ? 2 : 1, id);
    if (!id.startsWith("h:")) { found++; assert.deepEqual(unitsOn(all, id, DAY).state.map((x) => x.id), ["h:tara-moldovei"], id); }
  }
  assert.ok(found > 1100, String(found));
});

test("a place that only the two censuses have is one place, and parts are named in the note", () => {
  const only = (f) => new Set(f.entities.filter((e) => e.level === "village").map((e) => e.id)), both = file.claims.flatMap((c) => c.child).filter((id) => only(later).has(id));
  assert.ok(both.length > 80, String(both.length));
  assert.ok(file.claims.some((c) => c.note === "Part of it: the census lists Criveștii and Criveștii lui Borș."));
});

test("the second reading: another name by the census or a dictionary, and one place for two lists", () => {
  const names = (id) => [file, later].flatMap((f) => f.entities.filter((e) => e.id === id).flatMap((e) => e.names.map((n) => n.name))), links = read("links.json");
  assert.ok(names("siruta:38170").includes("Târgul Nou"), "Mihăileni");
  assert.ok(names("siruta:37271").includes("Budeștii"), "Guranda");
  assert.equal(on("siruta:38170", "1832-07-01")[1], "h:tinut-dorohoi-moldova");
  assert.equal(on("siruta:150515")[0], "h:ocol-muntele-suceava-moldova", "Șaru, in the entry of Dorna");
  assert.ok(links.same.some(([now, old]) => now === "siruta:95248" && old === "rohgis:007306"), "Rediul lui Tătar is Rediu");
});
