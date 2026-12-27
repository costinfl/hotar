import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { variantKey, fold, searcher } from "../site/search.js";

test("variantKey gives IDX Finder's keys", () => {
  const cases = JSON.parse(readFileSync(new URL("fixtures/variants.json", import.meta.url), "utf8"));
  for (const [word, expected] of Object.entries(cases)) assert.equal(variantKey(fold(word)), expected, word);
});
test("a place is found by any name, in any script, with or without diacritics", () => {
  const e = (id, ...names) => ({ id, names: names.map((name) => ({ name })) });
  const find = searcher([e("k", "Constanța", "Köstence", "Констанца", "קונסטנצה"), e("c", "Cîmpulung"), e("p", "Câmpu"), e("s", "Sălciile"), e("s2", "Sălciile de Sus")]);
  const first = (text) => find(text)[0]?.entity.id;
  for (const text of ["constanta", "Köstence", "kostence", "Констанца", "קונסטנצה"]) assert.equal(first(text), "k", text);
  for (const text of ["Câmpulung", "Cimpulung", "campulung", "Cîmpulung"]) assert.equal(first(text), "c", text);
  for (const text of ["Cîmpul", "campu"]) assert.equal(first(text), "p", text);
  assert.deepEqual(find("salciile").map((r) => r.entity.id), ["s", "s2"]);
  assert.deepEqual(find("x"), []);
});
test("a place is titled with its name of today, not with that of 1904", async () => {
  const { join } = await import("../site/resolve.js"), { todayFirst } = await import("../site/search.js"), { readFileSync } = await import("node:fs");
  const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
  const today = read("wikidata/today.json"), data = join([read("rohgis/1904.json"), today], read("links.json").same);
  todayFirst(data, today);
  const byId = new Map(data.entities.map((e) => [e.id, e])), title = (e) => e.names.find((n) => n.lang === "ro")?.name;
  assert.equal(title(byId.get("siruta:63027")), "Grădina"); assert.ok(byId.get("siruta:63027").names.some((n) => n.name === "Toxof"), "the old name stays");
  assert.deepEqual(today.entities.filter((e) => e.level === "village" && title(e) !== title(byId.get(data.alias.get(e.id) ?? e.id))).map((e) => e.id), []);
});
