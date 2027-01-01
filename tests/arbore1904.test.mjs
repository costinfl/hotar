// Bessarabia about 1902 on the published data: the volosts and județe of Arbore's dictionary.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("arbore/1904.json"), DAY = "1902-07-01";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const places = [...new Set(file.claims.flatMap((c) => c.child))].filter((k) => !/^h:(uezd|volost|gubernia)-/.test(k));
const ids = (u, level) => (u[level] ?? []).map((x) => x.id);

test("Echimăuți: volost Cinișăuți, județ Orheiu, Bessarabia, the Russian Empire; undated, so only possible", () => {
  const u = unitsOn(all, "cuatm:6714000", DAY);
  assert.deepEqual(ids(u, "district"), ["h:volost-cinisauti-orheiu"]); assert.deepEqual(ids(u, "county"), ["h:uezd-orheiu"]);
  assert.deepEqual(ids(u, "region"), ["h:gubernia-basarabia"]); assert.deepEqual(ids(u, "state"), ["h:imperiul-rus"]);
  assert.ok(!u.district[0].certain && !u.county[0].certain);
  assert.equal(unitsOn(all, "cuatm:6714000", "1890-07-01").county, undefined); assert.equal(unitsOn(all, "cuatm:6714000", "1910-07-01").county, undefined);
});

test("8 județe and 100 volosts; Izmail had communes and no volost", () => {
  const count = (l) => file.entities.filter((e) => e.level === l).length;
  assert.deepEqual([count("region"), count("county"), count("district"), count("commune")], [1, 8, 100, 0]);
  const izmail = file.claims.filter((c) => c.parent === "h:uezd-izmail");
  assert.ok(izmail.length && izmail.every((c) => /had no volosts/.test(c.note) && c.child.every((k) => !k.startsWith("h:volost"))));
  assert.deepEqual(ids(unitsOn(all, "cuatm:1701000", DAY), "county"), ["h:uezd-izmail"], "Cahul");
});

test("every settlement has one județ, at most one volost of the dictionary, and was in the Russian Empire", () => {
  assert.ok(places.length > 1300, String(places.length));
  for (const k of places) {
    const u = unitsOn(all, k, DAY);
    assert.equal(ids(u, "county").length, 1, k); assert.ok(ids(u, "district").filter((x) => x.startsWith("h:volost")).length <= 1, k);
    assert.ok(ids(u, "state").includes("h:imperiul-rus"), k);
  }
});

test("a settlement without a match has a name and no point", () => {
  const own = file.entities.filter((e) => /^h:sat-.*-(volost|uezd)-/.test(e.id));
  assert.ok(own.length > 50 && own.length <= 107, String(own.length));
  for (const e of own) assert.ok(e.names[0].name.length > 2 && !e.coord, e.id);
  assert.ok(index.periods.some((p) => p.area === "areaBessarabia" && p.day === DAY));
});

test("the second reading: other names, neighbours, and two misprints of the book", () => {
  const at = (id) => { const u = unitsOn(all, id, DAY); return [ids(u, "district")[0], ids(u, "county")[0]]; };
  assert.deepEqual(at("cuatm:9613000"), ["h:volost-ceadir-lunga-bender", "h:uezd-bender"], "Beșghioz, then Copcui");
  assert.deepEqual(at("cuatm:6423002"), ["h:volost-susleni-orheiu", "h:uezd-orheiu"], "Furceni, printed under Bender");
  assert.deepEqual(at("cuatm:7835000"), ["h:volost-arionesti-soroca", "h:uezd-soroca"], "Tătărăuca Veche, printed under Acherman");
  assert.deepEqual(at("cuatm:1424000"), ["h:volost-edinet-hotin", "h:uezd-hotin"], "Halahora de Sus, then Halahora-Veche");
  // Ciorești is in the Russian list of 1859, so it was not given to Moldavia in 1856
  assert.deepEqual(ids(unitsOn(all, "cuatm:6018000", "1858-07-01"), "county"), ["h:uezd-chisinau"]);
});
