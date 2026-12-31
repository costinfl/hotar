// The communes of 1893 that the book of 1907 does not have, on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("dvorzsak/1893.json"), DAY = "1893-04-02";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const level = new Map(file.entities.map((e) => [e.id, e.level])), places = [...new Set(file.claims.flatMap((c) => c.child))].filter((id) => (level.get(id) ?? "village") === "village");
const sure = (id, l, day = DAY) => (unitsOn(all, id, day)[l] ?? []).filter((u) => u.certain).map((u) => u.id);

test("a Székely village, a German one, and a hamlet of a commune of 1907", () => {
  const on = (id) => ["commune", "district", "county", "state"].map((l) => sure(id, l).join("+"));
  assert.deepEqual(on("siruta:84433"), ["h:kozseg-csik-borzsova-csik", "h:jaras-felcsiki-csik", "h:varmegye-csik", "h:austro-ungaria"]);     // Bârzava
  assert.equal(on("siruta:140994")[0], "h:kozseg-nagy-mon-szilagy");     // Naimon, not Nyimon
  const [commune] = sure("siruta:9379", "commune");     // Șofronea
  assert.deepEqual(sure("siruta:9501", "commune", "1907-12-31"), [commune]);
  assert.deepEqual(index.periods.find((p) => p.day === DAY).levels, ["commune", "district", "county", "region", "state"]);
});

test("certain on one day, possible until 1918, unknown before 1891", () => {
  const commune = (day) => (unitsOn(all, "siruta:84433", day).commune ?? []).map((u) => u.certain);
  assert.deepEqual([commune("1890-12-31"), commune("1892-01-01"), commune(DAY), commune("1907-12-31"), commune("1918-12-31")], [[], [false], [true], [false], []]);
});

test("three villages that were one commune by 1907", () => {
  const three = ["siruta:63599", "siruta:42192", "siruta:63697"];
  assert.equal(new Set(three.map((id) => sure(id, "commune")[0])).size, 3);
  for (const id of three) assert.deepEqual((unitsOn(all, id, "1907-12-31").commune ?? []).map((u) => u.id), ["h:kozseg-buzaul-ungar-haromszek"], id);
});

test("every place has one commune, district and county, and no second commune in 1907", () => {
  assert.equal(places.length, 430); assert.equal(file.entities.filter((e) => e.type === "comună").length, 404);
  for (const id of places) {
    for (const l of ["commune", "district", "county"]) assert.equal(sure(id, l).length, 1, `${id} ${l}`);
    assert.deepEqual(sure(id, "state"), ["h:austro-ungaria"], id);
    assert.ok((unitsOn(all, id, "1907-12-31").commune ?? []).length <= 1, id);
  }
});

test("Varga's lists of 1890 and 1900 have them in the same districts", () => {
  let n = 0;
  for (const id of places) { const theirs = ["1890-12-31", "1900-12-31"].flatMap((day) => sure(id, "district", day)); if (!theirs.length) continue; n++; assert.ok(theirs.includes(sure(id, "district")[0]), id); }
  assert.ok(n >= 400, String(n));
});
