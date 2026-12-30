// 1931-1950 and the censuses of 1910, 1941 and 1966 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const varga = read("varga/1941-1966.json"), counties = read("rowiki/counties.json");
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const name = new Map(all.entities.map((e) => [e.id, e.names[0]?.name]));
const at = (id, day) => Object.fromEntries(Object.entries(unitsOn(all, id, day)).map(([l, us]) => [l, us.map((u) => name.get(u.id) + (u.certain ? "" : "?")).join(" + ")]));
const county = (id, days) => days.map((d) => at(id, d).county);

test("Cluj: Hungarian county in the war, then Cluj again until 1950", () => {
  assert.deepEqual(county("siruta:54984", ["1935-01-01", "1941-01-31", "1943-01-01", "1948-01-01", "1950-09-06"]), ["Cluj?", "Kolozs vármegye", "Kolozs vármegye?", "Cluj?", undefined]);
  assert.equal(at("siruta:54984", "1941-01-31").commune, "Kolozsvár");
});
test("Turda: Cluj-Turda from 1940 to 1946", () => {
  assert.deepEqual(county("siruta:55268", ["1935-01-01", "1941-04-06", "1948-01-01"]), ["Turda?", "Cluj-Turda", "Turda?"]);
});
test("a ținut has its counties from August 1938 to September 1940", () => {
  const region = (id, d) => at(id, d).region;
  assert.equal(region("siruta:95079", "1938-08-13"), undefined); assert.equal(region("siruta:95079", "1939-07-01"), "Prut?"); assert.equal(region("siruta:95079", "1940-09-22"), undefined);
  const had = (d) => new Set(counties.claims.filter((c) => c.parent.startsWith("h:tinut-") && c.from <= d && d < c.to).flatMap((c) => c.child));
  assert.equal(had("1939-07-01").size, 71);
  for (const c of had("1939-07-01")) assert.equal(counties.claims.filter((x) => x.parent.startsWith("h:tinut-") && x.child.includes(c) && x.from <= "1939-07-01" && x.to > "1939-07-01").length, 1, c);
});
test("the lands ceded in 1940 leave their county on that day; Bessarabia has it again until 1944", () => {
  assert.deepEqual(county("cuatm:5701000", ["1940-06-27", "1941-01-01", "1943-01-01", "1945-01-01"]), ["Cahul?", undefined, "Cahul?", undefined]);
  assert.deepEqual(county("ekatte:24030", ["1940-09-06", "1941-01-01"]), ["Durostor?", undefined]);
});
test("the units of Varga's directory are certain only on the days of the three censuses", () => {
  for (const c of varga.claims) assert.match(`${c.from} ${c.to}`, /\.\.(1941-01-31 1941-02-01|1941-04-06 1941-04-07|1966-03-15 1966-03-16)\.\./);
});
test("its regions of 1966 are those of the law of 1960", () => {
  assert.deepEqual(varga.entities.filter((e) => e.level === "region").map((e) => e.names[0].name).sort((a, b) => a.localeCompare(b, "ro")),
    ["Bacău", "Banat", "Brașov", "Cluj", "Crișana", "Hunedoara", "Maramureș", "Regiunea Mureș-Autonomă Maghiară", "Suceava"]);
});
test("each raion of 1966 is in one region, each commune in one raion", () => {
  const level = new Map(varga.entities.map((e) => [e.id, e.level])), up = new Map();
  for (const c of varga.claims) for (const k of c.child) if (["commune", "district"].includes(level.get(k)) && c.from.startsWith("1960")) up.set(k, [...(up.get(k) ?? []), c.parent]);
  for (const [k, ps] of up) assert.equal(ps.length, 1, `${k}: ${ps}`);
});
test("a village moved to another raion is not in both on the day of the census of 1966", () => {
  let n = 0;
  for (const e of all.entities) if (e.id.startsWith("siruta:") && e.level === "village") {
    const d = (unitsOn(all, e.id, "1966-03-15").district ?? []).filter((u) => u.src.includes("varga") || u.src.includes("rowikiregions"));
    if (d.length > 1) n++;
  }
  assert.ok(n <= 4, String(n));      // around Ceica, the directory itself gives the commune's villages to Beiuș and to Oradea
});
test("no name has a piece of the directory's text", () => {
  for (const e of varga.entities) for (const n of e.names) { assert.doesNotMatch(n.name.replace("Dr. ", ""), /[.,;:•()\d]/, e.id); assert.ok(n.name.length <= 32, n.name); }
});
test("1910: the járás of a village, a town outside the járás; certain on the day of the census only", () => {
  assert.deepEqual(at("siruta:34020", "1910-12-31"), { commune: "Mititei?", district: "Naszódi járás", county: "Beszterce-Naszód vármegye", region: at("siruta:34020", "1900-01-01").region, state: at("siruta:34020", "1900-01-01").state });
  assert.equal(at("siruta:34020", "1905-01-01").district, "Naszódi járás?"); assert.equal(at("siruta:34020", "1918-12-01").district, "Năsăud?");
  assert.equal(at("siruta:54984", "1910-12-31").commune, "Kolozsvár"); assert.equal(at("siruta:54984", "1910-12-31").district, undefined);
});
test("1910: the county is the one that OpenHistoricalMap has, but for a few villages at a limit", () => {
  const v = read("varga/1910.json"), units = new Set(v.entities.map((e) => e.id)), places = new Set(v.claims.flatMap((c) => c.child).filter((i) => !units.has(i)));
  assert.ok(places.size > 4200);
  assert.ok([...places].filter((i) => unitsOn(all, i, "1910-12-31").county.length > 1).length <= 14);
  assert.equal(v.entities.filter((e) => e.type === "járás").length, 164);
});
test("no village has the units of the next entry of the directory", () => {
  assert.equal(at("siruta:136884", "1966-03-15").commune, "Gerăușa"); assert.equal(at("siruta:136884", "1941-01-31").county, "Szatmár vármegye");
  assert.equal(at("siruta:34020", "1966-03-15").commune, "Nimigea"); assert.equal(at("siruta:158993", "1941-01-31").county, "Timiș-Torontal?");
  assert.equal(at("siruta:117792", "1941-01-31").district, "Régeni felső járás");
});

test("1880-1920: járás and vármegye, then plasă and județ, certain on one day of each year", () => {
  const units = (id, day) => { const u = at(id, day); return [u.district ?? u.commune, u.county]; };
  for (const day of ["1880-12-31", "1890-12-31", "1900-12-31"]) assert.deepEqual(units("siruta:34020", day), ["Naszódi járás", "Beszterce-Naszód vármegye"]);
  assert.deepEqual(units("siruta:34020", "1920-12-31"), ["Năsăud", "Bistrița-Năsăud"]);
  assert.deepEqual(units("siruta:54984", "1880-12-31"), ["Kolozsvár", "Kolozs vármegye"]);
  assert.deepEqual(units("siruta:54984", "1920-12-31"), ["Cluj", "Cojocna"]);
  assert.equal(at("siruta:50807", "1880-12-31").county, "Krassó vármegye"); assert.equal(at("siruta:50807", "1882-01-01").county, "Krassó-Szörény vármegye");
});
test("1880-1920: no village has two járás or plăși, and few have two counties", () => {
  for (const [file, days] of [["varga/1880-1900.json", ["1880-12-31", "1890-12-31", "1900-12-31"]], ["varga/1920.json", ["1920-12-31"]]]) {
    const v = read(file), units = new Set(v.entities.map((e) => e.id)), places = [...new Set(v.claims.flatMap((c) => c.child))].filter((i) => !units.has(i));
    assert.ok(places.length > 3900);
    for (const day of days) {
      const found = places.map((i) => unitsOn(all, i, day));
      assert.ok(found.every((u) => (u.district ?? []).length <= 1), day);
      assert.ok(found.filter((u) => (u.county ?? []).length > 1).length <= (day < "1920" ? 12 : 0), day);
    }
  }
});
