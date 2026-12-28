// Changes of communes, towns and counties after 27 July 1981 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const file = read("law/since-1981.json");
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const at = (id, day, level = "commune") => (unitsOn(all, id, day)[level] ?? []).map((u) => `${byId.get(u.id).type} ${byId.get(u.id).names[0].name}${u.certain ? "" : "?"}`).join(" + ");
const around = (id, before, day, level) => [at(id, before, level), at(id, day, level)];

test("every claim names its act, and starts on the day of the act", () => {
  const day = new Map();
  for (const c of file.claims) {
    assert.equal(c.src.length, 1); assert.ok(file.sources[c.src[0]].url, c.src[0]);
    assert.equal(day.get(c.src[0]) ?? c.from, c.from, c.src[0]); day.set(c.src[0], c.from);
    assert.ok(c.from > "1981-07-27" && c.from <= "2026-12-28", c.from);
  }
  assert.equal(day.size, Object.keys(file.sources).length, "no act without a change");
});
test("new communes: law 375/2007, Toboliu", () => assert.deepEqual(around("siruta:29500", "2008-01-09", "2008-01-10"), ["comună Girișu de Criș?", "comună Toboliu"]));
test("a town that became a commune again: Băneasa, 2004-2019", () => {
  assert.deepEqual(around("siruta:61078", "2004-04-09", "2004-04-10"), ["comună Băneasa?", "oraș Băneasa"]);
  assert.deepEqual(around("siruta:61078", "2019-01-23", "2019-01-24"), ["oraș Băneasa?", "comună Băneasa"]);
});
test("new names: Colibași became Mioveni in 1996, Basarabi became Murfatlar in 2007", () => {
  assert.deepEqual(around("siruta:13310", "1996-05-19", "1996-05-20"), ["oraș Colibași?", "oraș Mioveni"]);
  assert.deepEqual(around("siruta:62379", "2007-12-30", "2007-12-31"), ["oraș Basarabi?", "oraș Murfatlar"]);
});
test("Agrij was called Treznea-Agrij from 1988 to 1995", () => {
  assert.deepEqual(around("siruta:139946", "1988-09-26", "1988-09-27"), ["comună Agrij?", "comună Treznea-Agrij"]);
  assert.deepEqual(around("siruta:139946", "1995-12-07", "1995-12-08"), ["comună Treznea-Agrij?", "comună Agrij"]);
});
test("counties: Ileana went to Călărași in 1982, the Sectorul agricol Ilfov became a county in 1997", () => {
  assert.deepEqual(around("siruta:103773", "1982-03-28", "1982-03-29", "county"), ["județ Ialomița?", "județ Călărași?"]);
  assert.deepEqual(around("siruta:179560", "1997-04-09", "1997-04-10", "county"), ["sector Ilfov?", "județ Ilfov?"]);
});
test("on any day since 1981 a village is in one commune, and in one county", () => {
  const places = [...new Set(file.claims.flatMap((c) => c.child))].filter((id) => byId.get(all.alias.get(id) ?? id)?.level === "village");
  assert.ok(places.length > 1000);
  for (const day of ["1985-01-01", "1990-01-01", "1996-01-01", "2003-01-01", "2004-04-10", "2005-02-01", "2010-01-01", "2024-01-01"]) for (const id of places) {
    const u = unitsOn(all, id, day);
    assert.equal(u.commune?.length, 1, `${id} ${day}`); assert.equal(u.county?.length, 1, `${id} ${day}`);
  }
});
