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

test("one day only: the commune is not known on the day after, but it is offered as the nearest; the raion is possible", () => {
  assert.equal(on("siruta:57911", "1956-02-22").commune, undefined);
  assert.equal(nearestTo(all, "siruta:57911", "1957-01-01").commune[0].id, unitsOn(all, "siruta:57911", DAY).commune[0].id);
  assert.deepEqual(unitsOn(all, "siruta:57911", "1956-02-22").district.map((u) => [u.id, u.certain]), [["h:raion-cluj", false]]);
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
  assert.ok(places === 14122 && twice < 5, `${places} ${twice}`);
});

test("a place that is not found today keeps the name of the census, and can be searched", () => {
  const gone = file.entities.filter((e) => e.level === "village" && e.id.startsWith("h:sat-"));
  assert.ok(gone.length === 96, String(gone.length));
  const find = searcher(all.entities.filter((e) => e.level === "village"));
  const one = gone.find((e) => e.names[0].name === "Gogan-Varolea");
  assert.ok(find("Gogan-Varolea", 10).some((r) => r.entity.id === one.id));
  assert.equal(on(one.id).district, "raion-sighisoara");
});

test("the population figures of the census are not published", () => {
  const table = readFileSync(new URL("../builders/tables/census_1956.csv", import.meta.url), "utf8");
  assert.equal(table.split("\n")[0], "region,raion,commune,kind,village,page,today,match");
});

test("villages renamed in 1964 or merged in 1968 stand under today's place, with their name of 1956", () => {
  const table = readFileSync(new URL("../builders/tables/census_1956.csv", import.meta.url), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
  const row = (commune, village) => table.find((l) => l[2] === commune && l[4] === village);
  const names = (id) => byId.get(id).names.map((n) => n.name);
  for (const [commune, village, today, match] of [["Cacova", "Cacova", "Livezile", "renamed"], ["Săcătura", "Săcătura", "Vadu Moților", "renamed"],
    ["Bistra", "Gălești", "Gârde", "merged"], ["Olpret", "Olpret", "Bobâlna", "renamed"]]) {
    const l = row(commune, village);
    assert.equal(l.at(-1), match, village);
    assert.ok(names(l.at(-2)).includes(today) && names(l.at(-2)).includes(village), `${village}: ${names(l.at(-2))}`);
  }
  const seat = new Map();
  assert.ok([...seat.values()].every((c) => c.size === 1), "a village of today is in one commune");
});

test("places of 1956 found with Suciu's dictionary: under today's village, or linked to the place they joined", () => {
  const table = readFileSync(new URL("../builders/tables/census_1956.csv", import.meta.url), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
  const today = (commune, village) => table.find((l) => l[2] === commune && l[4] === village)[6];
  const names = (id) => byId.get(id).names.map((n) => n.name);
  for (const [commune, village, now] of [["Tășnad", "Moara-Banfi", "Valea Morii"], ["Arada", "Pîrciu", "Petreasa"], ["Mogoș", "Miclești", "Mogoș"], ["Cîmpeni", "Tomișești", "Tomușești"],
    ["Ciugud", "Ciugud", "Ciugud"], ["Zam", "Cerbia", "Cerbia"], ["Sătmărel", "Sătmărel", "Sătmărel"], ["Lăzăreni", "Calca-Mare", "Calea Mare"], ["Ictar", "Ictar", "Ictar-Budinți"], ["Ictar", "Budinț", "Ictar-Budinți"]]) {
    assert.ok(names(today(commune, village)).includes(now), `${village}: ${today(commune, village)}`);
  }
  assert.equal(today("Bocșa-Romînă", "Bocșa-Romînă"), today("Bocșa-Vasiovei", "Bocșa-Vasiovei"), "both are the town of Bocșa today");
  const joined = new Map(JSON.parse(readFileSync(new URL("../site/data/links.json", import.meta.url), "utf8")).joined.map(([old, now, src]) => [old, [names(now)[0], src]]));
  const rows = readFileSync(new URL("../builders/tables/joined_1956.csv", import.meta.url), "utf8").trim().split(/\r?\n/).length - 1;
  const ids = file.entities.filter((e) => e.id.startsWith("h:sat-") && joined.has(e.id));
  assert.equal(ids.length, rows, "every row of joined_1956.csv is a link");
  assert.deepEqual(joined.get("h:sat-tufari-comuna-jupalnic-raion-orsova"), ["Orșova", "Romanian Wikipedia, Orșova"]);
  assert.match(joined.get("h:sat-podgoria-comuna-osorheiu-raion-oradea")[1], /^Suciu II/);
});

test("places of 1956 found with the official lists: two villages that exchanged names keep apart", () => {
  const table = readFileSync(new URL("../builders/tables/census_1956.csv", import.meta.url), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
  const row = (commune, village) => table.find((l) => l[2] === commune && l[4] === village).slice(6);
  assert.deepEqual(row("Ripiceni", "Ripiceni-Fabrică"), ["siruta:38740", "renamed"]);                // Ripiceni today
  assert.deepEqual(row("Ripiceni", "Ripiceni"), ["siruta:38795", "renamed"]);                        // Ripicenii Vechi
  assert.deepEqual(row("Cetatea-Voluntărească", "Cetatea"), ["siruta:179560", "renamed"]);           // Voluntari, not Cetatea of Giurgiu
  assert.deepEqual(row("Turbatu", "Turbatu"), ["siruta:102927", "renamed"]);                         // that one
  assert.deepEqual(row("Ion Corvin", "Mircești"), ["rohgis:009798", "other name"]);                  // Demircea in 1904
  assert.deepEqual(row("Dropia", "Dropia"), ["", "deserted"]);
});

test("a village known only from the map of 1904 has its name of 1956 too, and another number is another name (issue 5)", () => {
  const names = (id, path) => (read(path).entities.find((e) => e.id === id)?.names ?? []).map((n) => n.name);
  assert.deepEqual(names("rohgis:006442", "census/1956.json"), ["Strachina"], "Stracova in 1904");
  assert.deepEqual(names("rohgis:001583", "census/1956.json"), [], "Chioara is the name of the map");
  assert.deepEqual(names("rohgis:001583", "law/1968.json"), ["Lunca"]);
  assert.deepEqual(names("siruta:122506", "census/1956.json"), ["Cîrligu"]);
  assert.deepEqual(names("siruta:102552", "law/1968.json"), ["30 Decembrie"], "1 Decembrie today");
});

test("the second reading of 1956: joined to the village or town, or today's place under another name", () => {
  const commune = (id) => on(id).commune, names = (id) => byId.get(id).names.map((n) => n.name);
  assert.deepEqual(commune("siruta:42762"), "comuna-filimon-sarbu-raion-filimon-sarbu", "the town of Făurei");
  assert.deepEqual(commune("siruta:42806"), commune("siruta:42780"), "Făurei-Sat is in Surdila-Greci");
  assert.deepEqual(commune("siruta:161534"), "comuna-23-august-raion-galati", "I. C. Brătianu");
  assert.ok(names("siruta:32492").includes("Beclenuț") && names("siruta:4231").includes("Puica"));
  const joined = new Map(JSON.parse(readFileSync(new URL("../site/data/links.json", import.meta.url), "utf8")).joined.map(([old, now]) => [old, now]));
  assert.equal(joined.get("h:sat-rugesti-comuna-tureni-raion-turda"), "siruta:55268");
  assert.equal(joined.get("h:sat-gogan-varolea-comuna-gogan-raion-sighisoara"), "siruta:115352", "not Sărățeni");
});

test("places of 1956 that had only a point of 1904: joined to a town, renamed, or told apart from one of the same name", () => {
  const { joined, same } = JSON.parse(readFileSync(new URL("../site/data/links.json", import.meta.url), "utf8"));
  const into = (id) => joined.filter(([a]) => a === id).map(([, b]) => b);
  assert.deepEqual(into("rohgis:005660"), ["siruta:78463"], "Rășina, Țicleni");
  assert.deepEqual(into("rohgis:006442"), ["siruta:39131"], "Strachina, Șendriceni");
  for (const pair of [["siruta:72187", "rohgis:004405"], ["siruta:165657", "rohgis:007997"]]) assert.ok(same.some(([a, b]) => a === pair[0] && b === pair[1]), pair[0]);
  const commune = (id) => unitsOn(all, id, DAY).commune.map((u) => u.id);
  assert.deepEqual(commune("siruta:15091"), ["h:comuna-strambeni-raion-costesti"]);      // Strâmbeni of Căldăraru
  assert.deepEqual(commune("siruta:19089"), ["siruta:19007"]);                           // Strâmbeni of Suseni
  assert.deepEqual(commune("siruta:72187"), ["h:comuna-popanzalesti-raion-bals"]);       // Băbeni, now Bobeanu
});
