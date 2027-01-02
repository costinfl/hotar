// The counties of Bessarabia from 1818 to 1859 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const table = (name) => readFileSync(new URL(`../builders/tables/${name}.csv`, import.meta.url), "utf8").trimEnd().split("\n").slice(1).map((l) => l.split(","));
const index = read("index.json"), all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const units = (id, day, level = "county") => (unitsOn(all, id, day)[level] ?? []).map((x) => x.id.replace("h:", "")).sort();
const old = table("tinuturi_1818"), later = table("uezds_1836");

test("a place of each part, through every change", () => {
  const days = ["1818-12-01", "1831-01-01", "1840-01-01", "1858-01-01", "1858-10-01"];
  for (const [id, ...want] of [
    ["cuatm:0101000", "tinut-orheiu", "tinut-orheiu", "uezd-chisinau", "uezd-chisinau", "uezd-chisinau"],
    ["cuatm:7801000", "tinut-iasi", "tinut-iasi", "uezd-soroca", "uezd-soroca", "uezd-soroca"],
    ["cuatm:9601000", null, "tinut-leova", "uezd-cahul", "uezd-comrat", "uezd-bender"],
    ["cuatm:5714000", "tinut-bender", "tinut-leova", "uezd-cahul", null, null],
    ["cuatm:1701000", "tinut-ismail", "tinut-leova", "uezd-cahul", null, null],
    ["katottg:UA51080010010086017", "tinut-acherman", "administratia-ismail", "administratia-ismail", null, null],
    ["cuatm:8521000", "tinut-acherman", "tinut-acherman", "uezd-acherman", "uezd-acherman", "uezd-acherman"],
  ]) days.forEach((day, i) => assert.deepEqual(units(id, day), want[i] ? [want[i]] : [], `${id} ${day}`));
});

test("no place has two counties, but Reni in 1849, where the sources differ, and Onut on the border of Bukovina", () => {
  const seen = new Set();
  for (const day of ["1819-01-01", "1827-07-01", "1832-01-01", "1837-01-01", "1849-07-01", "1858-01-01", "1858-12-01"])
    for (const id of new Set([...old, ...later].map((r) => r[0]))) if (units(id, day).length > 1) seen.add(`${id} ${day.slice(0, 4)}`);
  assert.deepEqual([...seen].filter((x) => !x.startsWith("katottg:UA73060090060029768")), ["katottg:UA51080070010065897 1849"]);
});

test("the numbers of places do not pass those of the law of 1818", () => {
  const law = { "Hotin>Hotin": 176, "Soroca>Hotin": 30, "Soroca>Iași": 142, "Soroca>Orheiu": 13, "Iași>Hotin": 12, "Iași>Iași": 130, "Iași>Orheiu": 30, "Orheiu>Iași": 25, "Orheiu>Orheiu": 262, "Orheiu>Bender": 11,
    "Bender>Bender": 33, "Bender>Acherman": 37, "Bender>Ismail": 15, "Codru>Bender": 40, "Codru>Ismail": 3, "Greceni>Ismail": 32, "Ismail>Ismail": 54, "Ismail>Acherman": 16 };
  const here = {};
  for (const [, , from, to] of old) if (from && to) here[`${from}>${to}`] = (here[`${from}>${to}`] ?? 0) + 1;
  for (const [k, n] of Object.entries(here)) assert.ok(n <= law[k], `${k} ${n}`);
  assert.deepEqual(Object.keys(here).sort(), Object.keys(law).sort());
  assert.ok(old.filter((r) => !r[3]).length <= 67);      // 65 villages then; Brînzeni and Chițcani are two each today
});

test("a county always has its region; a place first found in 1859 is only possible before", () => {
  for (const day of ["1819-01-01", "1832-01-01", "1840-01-01", "1858-10-01"]) assert.deepEqual(units("cuatm:7801000", day, "region"), ["oblast-basarabia"], day);
  const first = later.filter((r) => r.at(-1) === "possible").slice(0, 40);
  for (const [id] of first) assert.ok(unitsOn(all, id, "1845-01-01").county.every((u) => !u.certain), id);
  assert.ok(index.periods.some((p) => p.area === "areaBessarabia" && p.from === 1812 && p.last === 1858));
});
