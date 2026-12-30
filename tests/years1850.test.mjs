// 1839, 1850, 1857, 1863 and 1873 in Transylvania, the Banat, Crișana and Maramureș, on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const name = new Map(all.entities.map((e) => [e.id, e.names[0]?.name]));
const at = (id, day) => { const u = unitsOn(all, id, day); return ["commune", "district", "county"].map((l) => (u[l] ?? []).map((x) => name.get(x.id) + (x.certain ? "" : "?")).join(" + ")); };

test("Atid: from the military district to the seat of Odorhei", () => {
  assert.deepEqual(at("siruta:83794", "1850-10-31"), ["", "Bözödi alkörzet", "Udvarhelyi katonai kerület"]);
  assert.deepEqual(at("siruta:83794", "1857-10-31"), ["", "Makfalvi járás", "Marosvásárhelyi kerület"]);
  assert.deepEqual(at("siruta:83794", "1863-01-01"), ["", "Közép vagy Havasalyi, Etédi járás", "Udvarhelyszék"]);
  assert.deepEqual(at("siruta:83794", "1873-01-01"), ["", "Etédi járás", "Udvarhelyszék"]);
  assert.deepEqual(at("siruta:83794", "1875-01-01"), ["", "Etédi járás?", "Udvarhelyszék?"]);
});
test("Mititei: the second Romanian regiment, then the district of Năsăud; Bozovici: the regiment of the Banat until 1873", () => {
  assert.deepEqual(at("siruta:34020", "1850-10-31"), ["", "", "II. Román Ezred"]); assert.deepEqual(at("siruta:34020", "1873-01-01"), ["", "Zágrai járás", "Naszód vidéke"]);
  assert.deepEqual(at("siruta:51582", "1873-01-01"), ["", "Bosovicsi járás", "Romanen-Banater Gränzregiment Nr. 13"]); assert.equal(at("siruta:51582", "1875-01-01")[2], "Szörény vármegye");
});
test("1839: the járás inside the counties and seats, and the regiment in 1840", () => {
  assert.deepEqual(at("siruta:83794", "1839-01-01"), ["", "Etédi járás", "Udvarhelyszék"]); assert.deepEqual(at("siruta:83794", "1845-01-01"), ["", "Etédi járás?", "Udvarhelyszék"]);
  assert.deepEqual(at("siruta:54984", "1839-01-01"), ["", "Gyalui járás", "Kolozs vármegye"]); assert.equal(at("siruta:51582", "1840-01-01")[2], "Romanen-Banater Gränzregiment Nr. 13");
  const v = read("varga/1839.json"), units = new Set(v.entities.map((e) => e.id)), found = [...new Set(v.claims.flatMap((c) => c.child))].filter((i) => !units.has(i)).map((i) => unitsOn(all, i, "1839-01-01"));
  assert.ok(found.length > 3900); assert.ok(found.every((u) => (u.district ?? []).length <= 1)); assert.ok(found.filter((u) => (u.county ?? []).length > 1).length <= 150);
});
test("Cluj and Sibiu: towns outside the járás", () => {
  assert.deepEqual(at("siruta:54984", "1873-01-01"), ["Kolozsvár", "", "Kolozs vármegye"]); assert.deepEqual(at("siruta:143469", "1863-01-01"), ["Nagyszeben", "", "Hermannstädter Stuhl"]);
});
test("one district for each place, and the county is that of OpenHistoricalMap for nearly all that it has", () => {
  for (const [file, day, size, both] of [["varga/1850-1857.json", "1850-10-31", 2600, null], ["varga/1850-1857.json", "1857-10-31", 2600, 1], ["varga/1863-1873.json", "1863-01-01", 3800, 4], ["varga/1863-1873.json", "1873-01-01", 3900, 11]]) {
    const v = read(file), units = new Set(v.entities.map((e) => e.id)), src = Object.keys(v.sources)[0];
    const places = [...new Set(v.claims.flatMap((c) => c.child))].filter((i) => !units.has(i));
    const found = places.map((i) => unitsOn(all, i, day)).filter((u) => u.county?.some((c) => c.certain && c.src.includes(src)));
    assert.ok(found.length > size, `${day}: ${found.length}`);
    assert.ok(found.filter((u) => (u.district ?? []).length > 1).length <= 1, day);      // Oarda, 1850: its two halves
    if (both !== null) assert.ok(found.filter((u) => u.county.length > 1).length <= both, day);
  }
});
test("issue 10: the units of 1850 have their own land, and a point beside a border is on the side that the directory gives", () => {
  const own = (id, day) => (unitsOn(all, id, day).region ?? []).map((u) => u.id), state = (id, day) => (unitsOn(all, id, day).state ?? []).map((u) => u.id);
  for (const u of ["gyulafehervari", "kolozsvari", "nagyszebeni", "rettegi", "udvarhelyi"]) assert.deepEqual(own(`h:katonai-kerulet-${u}`, "1850-10-31"), ["h:transilvania"], u);
  for (const u of ["h:ezred-i-roman", "h:ezred-ii-roman"]) assert.deepEqual(own(u, "1850-10-31"), ["h:granita-militara-transilvania"], u);
  assert.deepEqual(state("siruta:57369", "1941-01-31"), ["h:ungaria-regat"]);
  for (const id of ["siruta:58437", "siruta:56595", "siruta:31903"]) assert.deepEqual(state(id, "1941-04-06"), ["h:regatul-romaniei"], id);
  for (const id of ["siruta:53238", "siruta:51065"]) for (const day of ["1863-01-01", "1873-01-01"]) { assert.deepEqual(own(id, day), ["h:regatul-ungariei"], id); assert.equal(at(id, day)[2], "Krassó vármegye"); }
  assert.deepEqual(own("siruta:107635", "1863-01-01"), ["h:transilvania"]); assert.deepEqual(at("siruta:107635", "1863-01-01")[2], "Kővárvidék");
  assert.deepEqual(state("siruta:24007", "1910-12-31").sort(), ["h:austro-ungaria", "h:regatul-romaniei"]);      // the sources disagree
  const claim = read("ohm/states-1913.json").claims.find((c) => c.child.includes("siruta:57369") && c.parent === "h:ungaria-regat");
  assert.deepEqual(claim.child, ["siruta:57369"]); assert.match(claim.note, /it counts as Cara/);
});
test("issue 12: the units of 1839 have their own land, and no Kreis of 1851 reaches into the Banat", () => {
  const ids = (id, day, level) => (unitsOn(all, id, day)[level] ?? []).map((u) => u.id + (u.certain ? "" : "?")).sort();
  for (const u of ["varmegye-hunyad", "varmegye-also-feher", "varmegye-torda", "szek-csik", "videk-fogaras", "distrikt-bistritz", "stuhl-hermannstadt"]) {
    assert.deepEqual(ids(`h:${u}`, "1839-01-01", "region"), ["h:transilvania"], u); assert.deepEqual(ids(`h:${u}`, "1820-01-01", "region"), ["h:transilvania?"], u);
  }
  assert.deepEqual(ids("h:varmegye-bihar", "1839-01-01", "region"), []);
  const kreis = read("histogis/1815-1918.json").claims.filter((c) => c.parent === "h:kreis-karlsburg").flatMap((c) => c.child);
  assert.ok(kreis.length > 1300); assert.ok(kreis.every((i) => !ids(i, "1853-01-01", "region").includes("h:granita-militara-banat")));
  assert.deepEqual(ids("siruta:51564", "1853-01-01", "county"), ["h:romanen-banater-granzregiment-nr-13"]);
  assert.deepEqual(ids("siruta:107029", "1839-01-01", "county"), ["h:varmegye-szatmar"]); assert.deepEqual(ids("siruta:138798", "1839-01-01", "county"), ["h:varmegye-kozep-szolnok"]);
  assert.deepEqual(ids("siruta:106791", "1839-01-01", "county"), ["h:kovarvidek"]); assert.deepEqual(ids("siruta:106791", "1880-12-31", "county"), ["h:varmegye-szatmar"]);
  for (const id of ["siruta:38170", "siruta:146334", "siruta:147795", "siruta:150515"]) assert.deepEqual(ids(id, "1910-12-31", "district"), [], id);
});
test("issue 13: Transylvania is possible as long as the units last, and no place is in a Habsburg unit and in a state across the border", () => {
  const ids = (id, day, level) => (unitsOn(all, id, day)[level] ?? []).map((u) => u.id + (u.certain ? "" : "?"));
  for (const day of ["1849-09-20", "1849-09-21", "1849-12-31"]) assert.deepEqual(ids("h:varmegye-hunyad", day, "region"), ["h:transilvania?"], day);
  const habsburg = new Set(read("histogis/1815-1918.json").claims.flatMap((c) => c.child));
  for (const day of ["1820-07-01", "1853-07-01", "1873-07-01", "1900-07-01"]) for (const id of habsburg) {
    if (!/^(siruta|katottg|rohgis):/.test(id) || !ids(id, day, "state").some((s) => /tara-|principatele|regatul-romaniei/.test(s))) continue;
    assert.ok(![...ids(id, day, "county"), ...ids(id, day, "district")].some((u) => /^h:(szek|kreis|distrikt|bezirk|varmegye)-/.test(u)), `${id} ${day}`);
  }
  for (const id of ["siruta:121377", "siruta:86160", "siruta:41015"]) assert.deepEqual(ids(id, "1853-07-01", "state"), ["h:imperiul-austriac"], id);
  for (const id of ["siruta:124607", "rohgis:008537", "siruta:146361", "katottg:UA73060430090050842", "katottg:UA73060550050080352"]) assert.deepEqual(ids(id, "1853-07-01", "state"), ["h:tara-moldovei"], id);
});
