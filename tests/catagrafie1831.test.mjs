// Wallachia in 1831 on the published data: Sălciile, a village in each kind of match, and the units of the census.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("catagrafie/1831.json"), DAY = "1831-07-01";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const count = (f) => file.entities.filter(f).length;

test("Sălciile: plasa Jilava, Ialomița, in both sources; from autumn plasa Câmpu is possible too", () => {
  const u = unitsOn(all, "siruta:135155", DAY);
  const jilava = u.district.find((x) => x.id === "h:plasa-jilava-ialomita");
  assert.ok(jilava.certain && jilava.src.includes("catagrafie1831") && jilava.src.includes("acor"));
  assert.deepEqual(u.county.map((x) => x.id), ["h:judet-ialomita"]);
  assert.deepEqual(u.state.map((x) => x.id), ["h:tara-romaneasca"]);
  assert.ok(u.district.some((x) => x.id === "h:plasa-campu-ialomita" && !x.certain), "the other source stays");
});

test("18 counties, 151 plăși and 9 plaiuri; no commune", () => {
  assert.equal(count((e) => e.level === "county"), 18);
  assert.equal(count((e) => e.type === "plasă"), 151);
  assert.equal(count((e) => e.type === "plai"), 9);
  assert.equal(count((e) => e.level === "commune" || e.level === "region"), 0);
  assert.equal(index.periods.find((p) => p.from === 1831).day, DAY);
});

test("the counties of 1831 are those of the other files, with both names", () => {
  for (const [id, name] of [["h:judet-sacuieni", "Saac"], ["h:judet-ramnicu-sarat", "Slam Râmnic"]]) assert.ok(byId.get(id).names.some((n) => n.name === name), id);
  assert.equal(byId.get("h:judet-ramnicu-sarat").names[0].name, "Râmnicu Sărat");
});

test("every place has a plasă, a county and the state, and nothing is said about another year", () => {
  const up = new Map();
  for (const c of file.claims) { assert.deepEqual([c.from, c.to], ["1831-01-01", "1832-01-01"]); for (const k of c.child) up.set(k, [...(up.get(k) ?? []), c.parent]); }
  let places = 0;
  for (const [id, parents] of up) if (!/^h:(judet|plasa|plai)-/.test(id)) {
    places++; assert.ok(all.alias.has(id) || byId.has(id), id); assert.equal(parents.length, 1, id);
    assert.equal(up.get(up.get(parents[0])[0])[0], "h:tara-romaneasca", id);
  }
  assert.ok(places > 3400, String(places));
  const found = [...up.keys()].filter((k) => !k.startsWith("h:"));
  assert.ok(found.length > 2700, String(found.length));
});

test("the rows that were missing are there, and the three ids made from a misreading lead to the new ones", () => {
  const links = read("links.json"), up = (id) => file.claims.filter((c) => c.child.includes(id)).map((c) => c.parent);
  for (const [id, parent] of [["siruta:130133", "h:plasa-oltetului-de-sus-romanati"], ["rohgis:001580", "h:plasa-stelnica-ialomita"], ["rohgis:001492", "h:plasa-stelnica-ialomita"]]) assert.deepEqual(up(id), [parent], id);
  for (const [old, now] of [["h:sat-ralesti-plasa-gherghitei-de-jos-ilfov", "h:sat-ratesti-plasa-gherghitei-de-jos-ilfov"], ["h:sat-sarata-plasa-baltii-de-jos-dolj", "siruta:73004"],
    ["h:sat-adunatii-ot-malul-buzaului-si-lanca-plasa-gradistea-ramnicu-sarat", "h:sat-adunatii-ot-malul-buzaului-si-ianca-plasa-gradistea-ramnicu-sarat"]]) {
    assert.deepEqual(up(old), [], old); assert.equal(up(now).length, 1, now); assert.equal(links.moved.find((m) => m[0] === old)?.[1], now);
  }
});

test("a place without a match has a name and no point; several villages that are one today are named in the note", () => {
  for (const e of file.entities) if (e.id.startsWith("h:sat-")) assert.ok(e.names[0].name.length > 2 && !e.coord, e.id);
  assert.ok(file.claims.some((c) => c.note === "Part of it: the census lists Murta de Jos and Murta de Sus."));
});

test("the villages matched by hand: both Căciulații of Ilfov, a village with another name and one that was joined to another", () => {
  const links = read("links.json"), to = (list, id) => links[list].find((l) => l[0] === id)?.[1];
  const note = (id) => file.claims.find((c) => c.child.includes(id))?.note;
  assert.equal(to("moved", "h:sat-caciulatii-banului-plasa-znagov-ilfov"), "rohgis:001783");
  assert.equal(to("moved", "h:sat-caciulatii-episcopului-plasa-znagov-ilfov"), "siruta:104261");
  assert.equal(note("rohgis:001783"), "The census lists Căciulații Banului: another name of it, by a dictionary of 1892–1902.");
  assert.ok(byId.get("siruta:73077").names.some((n) => n.name === "Ciulnița"));
  assert.equal(to("absorbed", "h:sat-giuresti-plasa-dridu-ialomita"), "siruta:102259");
  assert.match(note("siruta:102259"), /Giurești, which later became a part of it/);
});

test("one village of 1831 that is three today gives its plasă to each; villages named by an article of the Romanian Wikipedia", () => {
  const of = (id) => file.claims.filter((c) => c.child.includes(id)).map((c) => [c.parent, c.note]);
  for (const id of ["siruta:102758", "siruta:102767", "siruta:102776"])
    assert.deepEqual(of(id), [["h:plasa-gherghitei-de-jos-ilfov", "The census lists Fierbinți, one village where there are 3 today."]], id);
  assert.deepEqual(of("siruta:42851").map((c) => c[0]), ["h:plasa-baltii-ramnicu-sarat"], "Berteștii de Jos");
  assert.deepEqual(of("siruta:42860").map((c) => c[0]), ["h:plasa-orasului-ialomita"], "Berteștii de Sus");
  assert.equal(of("siruta:43215")[0][1], "The census lists Slobozia lui Bagdat: another name of it, by the Romanian Wikipedia.");
  assert.ok(file.claims.every((c) => c.child.every((id) => !id.includes("|"))));
});
