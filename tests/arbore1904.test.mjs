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
  assert.ok(own.length > 50 && own.length <= 81, String(own.length));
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

test("the third reading: one village then and two today, a village in two județe, quarters of a town, and one that was gone by 1813", () => {
  const links = read("links.json"), at = (id, day = DAY) => { const u = unitsOn(all, id, day); return [ids(u, "district")[0], ids(u, "county")[0]]; };
  const noteOf = (id) => file.claims.find((c) => c.child.includes(id)).note;
  for (const id of ["cuatm:8912001", "cuatm:8912000"]) {
    assert.deepEqual(at(id), ["h:volost-cazanesti-orheiu", "h:uezd-orheiu"], "Brînzenii Vechi and Noi");
    assert.match(noteOf(id), /Brînzeni, one village/);
    assert.deepEqual(ids(unitsOn(all, id, "1859-07-01"), "county"), ["h:uezd-orheiu"]); assert.deepEqual(ids(unitsOn(all, id, "1817-07-01"), "county"), ["h:tinut-soroca"]);
  }
  assert.deepEqual(at("cuatm:6217000"), ["h:volost-climauti-soroca", "h:uezd-soroca"], "Grinăuți-Moldova");
  assert.deepEqual(at("cuatm:6217001"), ["h:volost-secureni-hotin", "h:uezd-hotin"], "Grinăuți-Raia");
  assert.deepEqual(at("cuatm:4512000"), ["h:uezd-soroca", "h:uezd-soroca"].map((x, k) => (k ? x : undefined)), "Cașunca, then Casovca");
  const petricani = "h:sat-petricani-volost-siret-chisinau";
  assert.ok(links.joined.some(([old, today]) => old === petricani && today === "cuatm:0101000")); assert.equal(at("cuatm:0101000")[0], undefined, "Chișinău was in no volost");
  assert.match(noteOf(petricani), /Later joined to Chișinău/);
  const beresti = "h:sat-beresti-comuna-ungheni-judet-balti";      // a quarter of Ungheni, not the Berești across the Prut
  assert.deepEqual(at(beresti), ["h:volost-ungheni-balti", "h:uezd-balti"]); assert.deepEqual(ids(unitsOn(all, "rohgis:007223", DAY), "state"), ["h:regatul-romaniei"]);
  assert.ok(links.joined.some(([old, today]) => old === beresti && today === "cuatm:9201000"));
  assert.equal(unitsOn(all, "h:sat-radoe-uezd-acherman", DAY).county, undefined);
});

test("the articles that the first reading missed: seats of volosts, and villages of one name on one page", () => {
  const at = (id) => { const u = unitsOn(all, id, DAY); return [ids(u, "district")[0], ids(u, "county")[0]]; };
  for (const [id, volost, uezd] of [["cuatm:6438000", "susleni", "orheiu"], ["katottg:UA73040090080028450", "stalinesti", "hotin"], ["cuatm:3414000", "climauti", "soroca"], ["cuatm:8531000", "volontirovca", "acherman"],
    ["cuatm:3411000", "copaceanca", "balti"], ["cuatm:8511000", "ivanovca-ruseasca", "acherman"], ["katottg:UA51040230150013333", "ivanovca-ruseasca", "acherman"], ["cuatm:3611000", "nadusita", "soroca"], ["cuatm:6015001", "bolduresti", "chisinau"]])
    assert.deepEqual(at(id), [`h:volost-${volost}-${uezd}`, `h:uezd-${uezd}`], id);
  for (const id of ["cuatm:1734000", "cuatm:1722000", "cuatm:5330000", "cuatm:1721000", "cuatm:9603000"]) assert.deepEqual(ids(unitsOn(all, id, DAY), "county"), ["h:uezd-izmail"], id);
});
