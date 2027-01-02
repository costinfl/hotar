import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const json = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url)));
const rohgis = json("rohgis/1904.json"), dictionary = json("dictionary/c1900.json"), links = json("links.json");
const named = new Map(links.same.filter(([a]) => a.startsWith("rohgis:c")).map(([a, b]) => [a, b]));
const name = (id) => dictionary.entities.find((e) => e.id === named.get(id))?.names[0].name;

test("communes of 1904 matched by hand have the name of the dictionary", () => {
  assert.equal(name("rohgis:c06074"), "Jilava-Merlari");
  assert.equal(name("rohgis:c11079"), "Crucișoara");
  assert.equal(name("rohgis:c07070"), "Crîngurile");                       // misread in the scan
  assert.equal(name("rohgis:c16008"), name("rohgis:c16121"));              // two communes Stolojani in Gorj, each with its own article
  assert.notEqual(named.get("rohgis:c16008"), named.get("rohgis:c16121"));
});

test("the two Predeal of Prahova are apart, and Azuga and Bușteni are in the one on the Prahova", () => {
  assert.equal(named.get("rohgis:c04080"), "dict:27990");
  assert.equal(named.get("rohgis:c04052"), "dict:27991");
  const parent = (id) => dictionary.claims.filter((c) => c.child === id || c.child.includes?.(id)).map((c) => c.parent);
  for (const village of ["dict:1368", "dict:6798", "dict:27520"]) assert.deepEqual(parent(village), ["dict:27990"], village);
});

test("a commune without a match has a name only if it is one settlement, and then a note says so", () => {
  const inside = new Map(rohgis.claims.filter((c) => c.parent.startsWith("rohgis:c")).map((c) => [c.parent, c]));
  let alone = 0, without = 0;
  for (const e of rohgis.entities.filter((e) => e.level === "commune")) {
    const claim = inside.get(e.id), villages = [claim.child].flat();
    if (e.names.length) { alone++; assert.ok(!named.has(e.id) && villages.length === 1 && claim.note, e.id); }
    else if (!named.has(e.id)) { without++; assert.ok(villages.length > 1, e.id); }
  }
  assert.equal(alone, 119);
  assert.ok(without <= 98, `${without} without a name`);
});

test("a commune made of two is not given the name of one of them", () => {
  for (const id of ["rohgis:c10055", "rohgis:c27005", "rohgis:c26009"]) assert.ok(!named.has(id), id);
});

test("settlements of 1904 that are no village today: an older name is the same place, a joined one keeps its own history", () => {
  const { same, joined } = JSON.parse(readFileSync(new URL("../site/data/links.json", import.meta.url), "utf8"));
  const pair = (list, a, b) => list.some((l) => l[0] === a && l[1] === b);
  assert.ok(pair(same, "siruta:38036", "rohgis:006546"), "Stroici, now Sadoveni");
  assert.ok(pair(same, "siruta:62404", "rohgis:009699"), "Cara-Omer, now Negru Vodă");
  assert.ok(pair(joined, "rohgis:001706", "siruta:179356"), "Glina-Gherman, part of Glina");
  assert.ok(pair(joined, "rohgis:003402", "siruta:18420"), "Recea de Sus, one of two that are Recea");
  const gone = new Set(joined.map(([a]) => a)), is = new Set(same.map(([, b]) => b));
  assert.deepEqual([...gone].filter((id) => is.has(id)), [], "no settlement is both the same place and a part of one");
});

test("settlements of 1904 found by spelling and place, and none of them over the old border", () => {
  const { same, joined } = json("links.json"), now = new Map(same.filter(([, b]) => b.startsWith("rohgis:")).map(([a, b]) => [b, a]));
  const part = new Map(joined.map(([a, b]) => [a, b]));
  assert.ok(now.has("rohgis:002846") && now.has("rohgis:002847") && now.get("rohgis:002846") !== now.get("rohgis:002847"), "Segarcea din Vale and din Deal");
  assert.equal(now.get("rohgis:002643"), "siruta:105017", "Principele Nicolae, now Vlașin");
  assert.equal(part.get("rohgis:007918"), part.get("rohgis:007919"), "the market and the village of Negrești");
  const bukovina = new Set(json("grigorovitza/1896.json").claims.flatMap((c) => c.child));
  const old = new Set([...now].filter(([b]) => /^rohgis:\d/.test(b)).map(([, a]) => a));
  assert.deepEqual([...old].filter((id) => bukovina.has(id)).sort(), ["siruta:146334", "siruta:38198"], "two villages that the border divided");
});

test("settlements of 1904 whose end an article of the Romanian Wikipedia tells", () => {
  const { same, joined } = json("links.json"), has = (list, a, b) => list.some((x) => x[0] === a && x[1] === b);
  assert.ok(has(same, "siruta:60605", "rohgis:009742"), "Tatlageacu Mare, now 23 August");
  assert.ok(has(same, "siruta:43064", "rohgis:000291"), "Fleașca, now Vultureni");
  for (const id of ["rohgis:002644", "rohgis:002645"]) assert.ok(has(joined, id, "siruta:101706"), "the two Strîmba, now Hulubești");
  for (const id of ["rohgis:008542", "rohgis:008543"]) assert.ok(has(joined, id, "siruta:23298"), "the two Valea Rea, now Livezi");
});
