// The settlements of 1910 from GISta Hungarorum on the published data: credit, names, and the same units as in Varga's list.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("demeter/1910.json"), DAY = "1910-12-31";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const places = [...new Set(file.claims.flatMap((c) => c.child))].filter((id) => !/^h:(jaras|varos|varmegye)-/.test(id));
const sure = (id, l) => (unitsOn(all, id, DAY)[l] ?? []).filter((u) => u.certain).map((u) => u.id);

test("credit, link and licence are those that the author gave", () => {
  const s = file.sources.demeter1910;
  assert.deepEqual([s.credit, s.url, s.licence], ["Gábor Demeter, GISta Hungarorum", "https://www.gistory.hu/g/en/gistory/index", "CC BY 4.0"]);
});

test("only names, districts and counties are published", () => {
  for (const e of file.entities) { assert.ok(!e.coord, e.id); if (e.level === "village") assert.deepEqual(e.names.map((n) => n.lang), ["hu"], e.id); }
});

test("a village, a town, a district that only this list has, and a part of a settlement", () => {
  const units = (id) => { const c = file.claims.filter((x) => x.child.includes(id)).map((x) => x.parent); return c.join(); };
  assert.equal(units("siruta:28031"), "h:jaras-belenyesi-bihar");     // Poienii de Jos
  assert.equal(units("siruta:26573"), "h:varos-nagyvarad-bihar");     // Oradea
  assert.deepEqual(sure("siruta:84095", "district"), ["h:jaras-gyergyoszentmiklosi-csik"]);     // Ciumani
  assert.equal(units("siruta:42192"), "h:jaras-sepsi-haromszek");
  assert.ok(all.entities.filter((e) => e.id === "siruta:159124").flatMap((e) => e.names).some((n) => n.name === "Bégaszuszány"));     // Susani
});

test("Varga's list has every place in the same county, and all but one in the same district", () => {
  const two = places.filter((id) => sure(id, "district").length > 1);
  assert.deepEqual(two, ["siruta:83213"]);
  const varga = read("varga/1910.json"), known = new Set(varga.entities.map((e) => e.id));
  for (const e of file.entities) if (e.level !== "village") assert.ok(known.has(e.id), e.id);
  assert.ok(places.length >= 4000, String(places.length));
});
