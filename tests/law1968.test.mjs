// Communes and counties of 20 December 1968 and 27 July 1981 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const files = { 1968: read("law/1968.json"), 1981: read("law/1981.json") };
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const DAYS = ["1968-12-20", "1975-01-01", "1981-07-27", "1990-01-01"];
const at = (id, day, level) => (unitsOn(all, id, day)[level] ?? []).map((u) => `${byId.get(u.id).type} ${byId.get(u.id).names[0].name}${u.certain ? "" : "?"}`).join(" + ");
const row = (id, level) => DAYS.map((d) => at(id, d, level));

test("the totals are those of the law", () => {
  for (const [year, wanted] of [[1968, { comună: 2706, oraș: 189, municipiu: 47, județ: 39 }], [1981, { comună: 2705, oraș: 180, municipiu: 56, județ: 40 }]]) {
    const count = {};
    for (const e of files[year].entities) if (["commune", "county"].includes(e.level) && e.id !== "h:municipiul-bucuresti-suburban" && e.type !== "sector") count[e.type] = (count[e.type] ?? 0) + 1;
    assert.deepEqual(count, wanted, year);
  }
});
test("Gilău: one commune and county all the time, certain until 25 April 1989, then possible", () => {
  assert.deepEqual(row("siruta:57911", "commune"), ["comună Gilău", "comună Gilău", "comună Gilău", "comună Gilău?"]);
  assert.deepEqual(row("siruta:57911", "county"), ["județ Cluj", "județ Cluj", "județ Cluj", "județ Cluj?"]);
});
test("certain until the day before law 2/1989, from which on changes are not known", () => {
  assert.deepEqual(["1989-04-24", "1989-04-25"].map((d) => at("siruta:57911", d, "commune")), ["comună Gilău", "comună Gilău?"]);
  const places = files[1981].claims.flatMap((c) => c.child).filter((id) => byId.get(all.alias.get(id) ?? id)?.level === "village");
  assert.ok(places.length > 12000);
  for (let i = 0; i < places.length; i += 7) for (const day of ["1982-01-01", "1989-04-24"]) for (const level of ["commune", "county"]) {
    const u = unitsOn(all, places[i], day)[level];
    assert.ok(u?.length === 1 && u[0].certain, `${places[i]} ${day} ${level}`);
  }
});
test("Rudăria became Eftimie Murgu in 1970, by decree 249", () => {
  const id = files[1968].entities.find((e) => e.level === "village" && e.names[0].name === "Rudăria").id;
  assert.deepEqual(row(id, "commune").slice(0, 3), ["comună Rudăria", "comună Eftimie Murgu", "comună Eftimie Murgu"]);
});
test("Voluntari: under Bucharest in 1968, in Sectorul agricol Ilfov in 1981", () => {
  const id = files[1968].claims.find((c) => c.parent.startsWith("h:comuna-voluntari-")).child[0];
  assert.deepEqual([at(id, DAYS[0], "county"), at(id, DAYS[2], "county")], ["municipiu București", "sector Ilfov"]);
});
test("a place is in two communes only where the list says so", () => {
  for (const [year, wanted] of [[1968, 5], [1981, 0]]) {
    const up = new Map(); let twice = 0;
    const level = new Map(files[year].entities.map((e) => [e.id, e.level]));
    for (const c of files[year].claims) if (level.get(c.parent) === "commune") for (const k of c.child) up.set(k, (up.get(k) ?? 0) + 1);
    for (const n of up.values()) if (n > 1) twice++;
    assert.equal(twice, wanted, year);
  }
});
test("decree 194/1974: Cluj became Cluj-Napoca on 18 October 1974", () => {
  assert.deepEqual(["1974-10-17", "1974-10-18", "1974-10-19"].map((d) => at("siruta:54984", d, "commune")), ["municipiu Cluj", "municipiu Cluj-Napoca", "municipiu Cluj-Napoca"]);
});
test("decree 15/1981: Ilfov and Ialomița were divided on 23 January 1981", () => {
  const days = ["1981-01-22", "1981-01-23", "1981-01-24", "1981-07-27"], county = (id) => days.map((d) => at(id, d, "county"));
  assert.deepEqual(county("siruta:179560"), ["municipiu București", "sector Ilfov", "sector Ilfov", "sector Ilfov"], "Voluntari");
  assert.deepEqual(county("siruta:101573"), ["județ Ilfov", "județ Dâmbovița", "județ Dâmbovița", "județ Dâmbovița"], "Butimanu");
  assert.deepEqual(county("siruta:154718"), ["județ Teleorman", "județ Giurgiu", "județ Giurgiu", "județ Giurgiu"], "Toporu, in Teleorman until that day");
});
test("Gălățui: its commune was still called Nicolae Bălcescu in January 1981", () => {
  assert.deepEqual(["1975-01-01", "1981-01-23", "1981-03-01", "1981-07-27"].map((d) => at("siruta:94152", d, "commune")), ["comună Nicolae Bălcescu", "comună Nicolae Bălcescu", "comună Nicolae Bălcescu", "comună Alexandru Odobescu"]);
});
test("decrees of 1970-1981: the day a commune or town got its new name or rank", () => {
  const around = (id, before, day) => [before, day].map((d) => at(id, d, "commune"));
  assert.deepEqual(around("siruta:94143", "1981-03-23", "1981-03-24"), ["comună Nicolae Bălcescu", "comună Alexandru Odobescu"], "decree 60/1981");
  assert.deepEqual(around("siruta:51895", "1973-09-26", "1973-09-27"), ["comună Căvăran", "comună Constantin Daicoviciu"], "decree 519/1973");
  assert.deepEqual(around("siruta:112931", "1977-10-28", "1977-10-29"), ["comună Plavișevița", "comună Dubova"], "decree 393/1977");
  assert.deepEqual(around("siruta:151807", "1979-06-30", "1979-07-01"), ["oraș Alexandria", "municipiu Alexandria"], "decree 281/1979");
});
test("decrees 233 and 287/1977: villages abolished, and Nicolae Bălcescu joined the commune Flămînzi", () => {
  // the name shown is the first one read: the list of 1931 prints "Flamanzi"
  const on = (id, ...days) => days.map((d) => at(id, d, "commune")), [boanca, varbilau] = ["rohgis:001762", "h:sat-varbilau-comuna-hagiesti-raion-branesti"];
  assert.deepEqual(on(boanca, "1970-01-01", "1977-07-25", "1977-07-26"), ["comună Fundulea", "comună Fundulea", ""]);
  assert.deepEqual(on(varbilau, "1977-07-25", "1977-07-26"), ["comună Sinești", ""]);
  assert.deepEqual(on("siruta:38410", "1977-08-19", "1977-08-20", "1980-01-01", "1981-07-27"), ["comună Nicolae Bălcescu", "comună Flamanzi", "comună Flamanzi", "comună Flamanzi"]);
  assert.deepEqual(on("siruta:37299", "1970-01-01", "1977-08-20", "1981-07-27"), ["comună Flamanzi", "comună Flamanzi", "comună Flamanzi"], "the commune it joined goes on");
  assert.deepEqual(on("rohgis:006659", "1977-08-19", "1977-08-20"), ["comună Nicolae Bălcescu", ""], "Bosînceni");
});
test("decree 393/1977: the villages under the Iron Gates lake and in the Bărăgan were abolished", () => {
  const days = ["1970-01-01", "1977-10-28", "1977-10-29"], ada = "h:sat-ada-kaleh-comuna-ada-kaleh-raion-turnu-severin";
  assert.deepEqual(days.map((d) => at(ada, d, "commune")), ["municipiu Turnu Severin", "municipiu Drobeta-Turnu Severin", ""]);
  assert.deepEqual(days.map((d) => at("rohgis:009798", d, "commune")), ["comună Ion Corvin", "comună Ion Corvin", ""], "Mircești");
  assert.equal(read("law/decree-393-1977.json").claims.filter((c) => c.to === "1977-10-29").flatMap((c) => c.child).length, 25);
});
