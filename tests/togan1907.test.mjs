// The communes of Transylvania, Banat, Crișana and Maramureș about 1907 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("togan/1907.json"), DAY = "1907-12-31";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(file.entities.map((e) => [e.id, e])), places = [...new Set(file.claims.flatMap((c) => c.child))].filter((id) => (byId.get(id)?.level ?? "village") === "village");
const on = (id, day = DAY) => { const u = unitsOn(all, id, day); return ["commune", "district", "county", "state"].map((l) => (u[l] ?? []).filter((x) => x.certain).map((x) => x.id).join("+")); };

test("the numbers of communes and towns, and the period of the slider", () => {
  const count = (f) => file.entities.filter((e) => e.level === "commune" && f(e)).length;
  assert.equal(count((e) => e.type === "comună mică"), 3176); assert.equal(count((e) => e.type === "comună mare"), 497); assert.equal(count((e) => e.type === "oraș"), 38);
  assert.deepEqual(index.periods.find((p) => p.from === 1907).levels, ["commune", "district", "county", "region", "state"]);
});

test("a large commune, a hamlet, a municipal town, a renamed village", () => {
  assert.deepEqual(on("siruta:40839"), ["h:kozseg-cincul-mare-nagy-kukullo", "h:jaras-nagysinki-nagy-kukullo", "h:varmegye-nagy-kukullo", "h:austro-ungaria"]);
  assert.deepEqual(on("siruta:4053"), ["h:kozseg-abrud-sat-also-feher", "h:jaras-verespataki-also-feher", "h:varmegye-also-feher", "h:austro-ungaria"]);     // Buninginea
  assert.deepEqual(on("siruta:54984"), ["h:varos-kolozsvar-kolozs", "", "h:varmegye-kolozs", "h:austro-ungaria"]);
  assert.equal(on("siruta:117970")[0], "h:kozseg-agard-maros-torda");     // Poienița
});

test("certain on one day; a commune is possible until 1918, and unknown before 1901", () => {
  const commune = (day) => (unitsOn(all, "siruta:40839", day).commune ?? []).map((u) => [u.id, u.certain]);
  assert.deepEqual(commune("1903-01-01"), [["h:kozseg-cincul-mare-nagy-kukullo", false]]);
  assert.deepEqual(commune("1914-01-01"), [["h:kozseg-cincul-mare-nagy-kukullo", false]]);
  assert.deepEqual(commune("1900-12-31"), []);
});

test("two communes that are one village today, and a suburb that has its own page", () => {
  assert.deepEqual(unitsOn(all, "siruta:41756", DAY).commune.map((u) => u.id).sort(), ["h:kozseg-berivoiu-mare-fogaras", "h:kozseg-berivoiu-mic-fogaras"]);
  assert.ok(file.claims.some((c) => c.note === "Part of it: the book lists Berivoiu-mare and Berivoiu-mic."));
  assert.equal(on("h:sat-someseni-comuna-someseni-judet-cluj")[0], "h:kozseg-somesfalau-kolozs");
});

test("every place has a county and is in Austria-Hungary; the drawn borders disagree for ten at most", () => {
  let two = 0;
  for (const id of places) { const u = unitsOn(all, id, DAY), sure = (l) => (u[l] ?? []).filter((x) => x.certain).map((x) => x.id); assert.ok(sure("county").length, id); assert.deepEqual(sure("state"), ["h:austro-ungaria"], id); two += sure("county").length > 1; }
  assert.ok(places.length > 3700 && two <= 10, `${places.length} ${two}`);
});

test("Varga's lists of 1900 and 1910 have the communes in the same districts", () => {
  const near = (id) => {      // only the places that both lists have: some districts were founded or renamed in between
    const s = new Set(); let lists = 0;
    for (const day of ["1900-12-31", "1910-12-31"]) { const sure = (unitsOn(all, id, day).district ?? []).filter((u) => u.certain); lists += sure.length > 0; for (const u of sure) s.add(u.id.replace("szinyer", "sziner")); }
    return lists === 2 ? s : new Set();
  };
  let n = 0; const mixed = new Set(file.claims.filter((c) => /^(Part of it|The book lists)/.test(c.note ?? "")).flatMap((c) => c.child)), wrong = [];
  for (const id of places) { if (mixed.has(id)) continue; const theirs = near(id); if (theirs.size) n++; if (theirs.size && !on(id)[1].split("+").every((d) => !d || theirs.has(d))) wrong.push(id); }
  assert.deepEqual(wrong, []); assert.ok(n > 3300, String(n));
});

test("the second reading: communes that joined a neighbour are on it, with a note; Cocod, in Hungary today, keeps its id", () => {
  for (const [id, kozseg] of [["siruta:30933", "coli-bihar"], ["siruta:89437", "gura-dobrii-hunyad"], ["siruta:137194", "osvarau-szatmar"]])
    assert.ok(unitsOn(all, id, DAY).commune.some((u) => u.id === `h:kozseg-${kozseg}`), id);
  assert.deepEqual(unitsOn(all, "h:sat-cocod-kozseg-cocod-bihar", DAY).commune.map((u) => u.id), ["h:kozseg-cocod-bihar"]);
  assert.equal(unitsOn(all, "siruta:109318", DAY).commune.length, 1);
});
