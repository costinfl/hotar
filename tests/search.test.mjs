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
