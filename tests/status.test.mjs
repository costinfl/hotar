// The page about the progress of the work: its texts in every language, and numbers made from the data that are published.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { I18N } from "../site/i18n.js";
import { TEXT } from "../site/status-text.js";

const read = (p) => readFileSync(new URL(`../site/${p}`, import.meta.url), "utf8"), status = JSON.parse(read("status.json"));
const holes = (s) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();

test("every language has the same texts and placeholders, and the page uses them", () => {
  assert.deepEqual(Object.keys(TEXT).sort(), Object.keys(I18N).sort());
  for (const [code, texts] of Object.entries(TEXT)) {
    assert.deepEqual(Object.keys(texts), Object.keys(TEXT.ro), code);
    for (const [k, s] of Object.entries(texts)) { assert.ok(s.trim(), `${code} ${k}`); assert.deepEqual(holes(s), holes(TEXT.ro[k]), `${code} ${k}`); }
  }
  for (const m of read("status.html").matchAll(/data-s="(\w+)"/g)) assert.ok(m[1] in TEXT.ro, m[1]);
});
test("the numbers are of the data as published: if not, run node tools/status.mjs", () => {
  assert.equal(status.data, JSON.parse(read("data/index.json")).generated_at);
  const values = [status.overall, ...status.periods.flatMap((p) => Object.values(p.levels))];
  for (const v of values) assert.ok(0 <= v.all && v.all <= v.some && v.some <= 100);
});
test("the open places of the lists are counted", () => {
  assert.deepEqual(Object.keys(status.open), ["1817", "1820", "1831", "1832", "1859", "1896", "1904", "1907", "1931", "1941", "1956"]);
  assert.ok(status.open[1817] <= 60 && status.open[1931] <= 403 && status.open[1941] <= 137 && status.open[1820] <= 101 && status.open[1831] <= 801 && status.open[1832] <= 312 && status.open[1859] <= 34 && status.open[1896] <= 6 && status.open[1904] <= 232 && status.open[1907] <= 18 && status.open[1956] <= 42);
});
test("the page is about Hotar alone, and links lead back to the map", () => {
  assert.doesNotMatch(read("status.html") + read("status.js") + read("status-text.js"), /meridian|ocina/i);
  assert.match(read("app.js"), /href="status\.html"/);
});
