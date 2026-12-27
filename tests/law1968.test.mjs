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
test("Gilău: one commune and county all the time, certain on the two days, possible in between", () => {
  assert.deepEqual(row("siruta:57911", "commune"), ["comună Gilău", "comună Gilău?", "comună Gilău", "comună Gilău?"]);
  assert.deepEqual(row("siruta:57911", "county"), ["județ Cluj", "județ Cluj?", "județ Cluj", "județ Cluj?"]);
});
test("Rudăria became Eftimie Murgu between the lists: nothing is said in between", () => {
  const id = files[1968].entities.find((e) => e.level === "village" && e.names[0].name === "Rudăria").id;
  assert.deepEqual(row(id, "commune").slice(0, 3), ["comună Rudăria", "", "comună Eftimie Murgu"]);
});
test("Cluj became Cluj-Napoca", () => assert.deepEqual(row("siruta:54984", "commune").slice(0, 3), ["municipiu Cluj", "", "municipiu Cluj-Napoca"]));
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
