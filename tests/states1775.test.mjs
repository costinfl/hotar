// The states of 1775-1918 outside the Habsburg lands on the published data (docs/sources-1775-1881.md).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const state = (id, day) => (unitsOn(all, id, day).state ?? []).map((u) => u.id.slice(2) + (u.certain ? "" : "?")).join("+");
const W = "tara-romaneasca", M = "tara-moldovei", P = "principatele-unite", K = "regatul-romaniei", T = "imperiul-otoman", R = "imperiul-rus", TM = `${T}?+${M}?`;
const days = ["1775-07-01", "1811-07-01", "1820-07-01", "1840-07-01", "1857-07-01", "1865-07-01", "1879-07-01", "1890-07-01", "1912-07-01"];
const cases = [
  ["București", "siruta:179132", [W, W, W, W, W, P, P, K, K]],
  ["Brăila, Ottoman until 1829", "siruta:42691", [T, T, T, W, W, P, P, K, K]],
  ["Giurgiu, Ottoman until 1829", "siruta:100530", [T, T, T, W, W, P, P, K, K]],
  ["Iași", "siruta:95079", [M, M, M, M, M, P, P, K, K]],
  ["Chișinău", "cuatm:0101000", [TM, TM, R, R, R, R, R, R, R]],
  ["Cahul, in Moldavia 1856-1878", "cuatm:1701000", [TM, TM, R, R, M, P, R, R, R]],
  ["Tulcea, on the right bank", "siruta:159623", [T, T, T, T, T, T, P, K, K]],
  ["Sulina, on the islands", "siruta:159776", [T, T, T, R, T, T, P, K, K]],
  ["Accadânlar", "ekatte:24030", [T, T, T, T, T, T, "bulgaria-principat", "bulgaria-principat", "bulgaria-tarat"]],
];
for (const [name, id, wanted] of cases) test(name, () => assert.deepEqual(days.map((d) => state(id, d)), wanted));

test("every place has a state on every day from 1775 to 1917, and one only where the source is clear", () => {
  let open = 0;
  for (const p of all.entities) if (p.level === "village" && p.coord) {
    for (const day of ["1775-07-01", "1812-07-05", "1829-09-14", "1840-07-01", "1859-02-05", "1870-07-01", "1878-07-13", "1881-03-20", "1881-03-26", "1900-07-01", "1917-10-01"]) {
      const s = unitsOn(all, p.id, day).state;
      assert.ok(s, `${p.id} ${day}`);
      const certain = s.filter((u) => u.certain).length;
      assert.ok(certain <= 1, `${p.id} ${day}: ${s.map((u) => u.id)}`);
      if (day === "1840-07-01" && !certain) open++;
    }
  }
  assert.equal(open, 0, "in 1840 no state is open");
});
test("the villages of the census of 1831 are in Wallachia", () => {
  const census = read("catagrafie/1831.json"), children = new Set(census.claims.flatMap((c) => c.child));
  let n = 0;
  for (const e of all.entities) if (e.level === "village" && e.coord && children.has(e.id)) { n++; assert.equal(state(e.id, "1831-07-01"), W, e.id); }
  assert.ok(n > 2000, `${n}`);
});
test("a principality's note names the Empire above it, and every state is an entity with names", () => {
  const d = read("ohm/states-1775.json");
  for (const c of d.claims) if (["h:tara-romaneasca", "h:tara-moldovei", "h:bulgaria-principat"].includes(c.parent) && !c.note.includes("Before 1812")) assert.match(c.note, /Ottoman Empire/);
  for (const e of d.entities) for (const lang of ["ro", "hu", "de", "en", "tr", "crh", "he"]) assert.ok(byId.get(e.id).names.some((n) => n.lang === lang), `${e.id} ${lang}`);
  for (const l of read("ohm/borders-1775.json").labels) assert.equal(byId.get(l.unit)?.level, "state", l.unit);
});
