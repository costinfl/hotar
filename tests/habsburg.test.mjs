// The Habsburg lands on the published data: known histories, no gaps where the sources have none, and the two sources compared.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json");
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const on = (id, day, level) => (unitsOn(all, id, day)[level] ?? []).map((u) => u.id.replace(/^h:/, "")).join();
const places = [...new Set(read("ohm/provinces.json").claims.filter((c) => c.parent === "h:austro-ungaria").flatMap((c) => c.child).map((id) => all.alias.get(id) ?? id))];

const cases = [
  ["Cluj-Napoca", "siruta:54984", [["1776", "region", "transilvania"], ["1830", "county", "varmegye-kolozs"], ["1852", "county", "kreis-klausenburg"], ["1870", "region", "regatul-ungariei"], ["1900", "county", "varmegye-kolozs"], ["1930", "county", "judet-cluj"]]],
  ["Timișoara", "siruta:155252", [["1776", "region", "banatul-timisoarei"], ["1800", "county", "varmegye-temes"], ["1855", "region", "voivodina-si-banatul"], ["1900", "region", "regatul-ungariei"], ["1930", "county", "judet-timis-torontal"]]],
  ["Zastavna", "katottg:UA73060190010067621", [["1780", "region", "bucovina"], ["1800", "region", "galitia"], ["1860", "district", "bezirk-zastawna"], ["1900", "district", "bezirk-kotzmann"], ["1910", "district", "bezirk-zastawna"], ["1930", "county", "judet-cernauti"]]],
  ["Cernăuți", "katottg:UA73060610010033137", [["1900", "commune", "stadt-czernowitz"], ["1900", "region", "bucovina"], ["1930", "commune", "oras-cernauti-cernauti"]]],
];
for (const [name, id, facts] of cases) test(name, () => { for (const [year, level, unit] of facts) assert.equal(on(id, `${year}-07-01`, level), unit, `${year} ${level}`); });

test("states: one on every day, and the right one", () => {
  for (const id of places.filter((_, i) => i % 40 === 0)) for (const [day, state] of [["1776-07-01", "monarhia-habsburgica"], ["1804-08-10", "monarhia-habsburgica"], ["1804-08-11", "imperiul-austriac"], ["1867-05-28", "imperiul-austriac"], ["1867-05-29", "austro-ungaria"], ["1918-10-30", "austro-ungaria"], ["1925-07-01", "regatul-romaniei"]]) assert.equal(on(id, day, "state"), state, `${id} ${day}`);
});

test("in 1900 every place in the Kingdom of Hungary has one county, every place in Bukovina a district or the city", () => {
  // at the edge of Bukovina: inside OpenHistoricalMap's border, outside HistoGIS's simpler one; they stay gaps
  // (Țibău has its district from a village near it: builders/across.py)
  // Valea Seacă (siruta:150908) was one too: now the book of about 1896 has its district, possible in 1900
  assert.deepEqual(unitsOn(all, "siruta:150908", "1900-07-01").district.map((u) => [u.id, u.certain, u.src.join()]), [["h:bezirk-gurahumora", false, "grigorovitza1908"]]);
  const gaps = new Set(["siruta:148168", "siruta:149450"]);
  for (const id of places) {
    if (gaps.has(id)) { assert.equal(on(id, "1900-07-01", "district"), "", id); continue; }
    const region = on(id, "1900-07-01", "region");
    if (region === "regatul-ungariei") assert.equal(unitsOn(all, id, "1900-07-01").county.filter((u) => u.src.includes("ohm")).length, 1, id);
    else { assert.equal(region, "bucovina", id); assert.ok(on(id, "1900-07-01", "district") || on(id, "1900-07-01", "commune") === "stadt-czernowitz", id); }
  }
});

test("where both sources have the county in 1830, they agree for 97% of the places or more, and both are shown for the others", () => {
  let agree = 0, differ = 0;
  for (const id of places) {
    const units = unitsOn(all, id, "1830-07-01").county?.filter((u) => u.src.includes("ohm") || u.src.includes("histogis")) ?? [];
    if (units.some((u) => u.src.includes("ohm") && u.src.includes("histogis"))) agree++;
    else if (units.length > 1) differ++;
  }
  assert.ok(agree > 1500 && agree / (agree + differ) > 0.97, `${agree} and ${differ}`);
});

test("no place of the Old Kingdom commune list is in Austria-Hungary", () => {
  const old = new Set(read("rohgis/1904.json").claims.filter((c) => c.parent.startsWith("rohgis:c")).flatMap((c) => c.child).map((id) => all.alias.get(id) ?? id));
  assert.deepEqual(places.filter((id) => old.has(id)), ["siruta:147474"]);       // Bunești: OpenHistoricalMap draws the border east of it
});
