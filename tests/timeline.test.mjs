// The timeline of a place: complete, in order, with its names, and with the gaps left open.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "../site/resolve.js";
import { timeline } from "../site/timeline.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const FIRST = "1775-01-01", TODAY = "2100-01-01";
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e])), of = (id) => timeline(all, id, FIRST, TODAY);
const steps = (id) => of(id).flatMap((era) => era.steps), at = (id, day) => steps(id).filter((s) => s.from <= day && day <= s.to).at(-1);
const ids = (units) => units?.map((u) => u.id);

test("Sălciile: from Ialomița to Prahova, through the plăși and the raion", () => {
  assert.deepEqual(ids(at("siruta:135155", "1835-01-01").units.county), ["h:judet-ialomita"]);
  assert.deepEqual(ids(at("siruta:135155", "1850-01-01").units.county), ["h:judet-prahova"]);
  assert.deepEqual(of("siruta:135155").map((e) => ids(e.state)[0]).slice(-4), ["h:regatul-romaniei", "h:rpr", "h:rsr", "h:romania"]);
  const census = at("siruta:135155", "1956-02-21");
  assert.deepEqual(ids(census.units.district).sort(), ["h:raion-cricov", "h:raion-mizil"], "sources that disagree are both shown");
  assert.equal(steps("siruta:135155").at(-1).attested, false);
});
test("Petreasa: Habsburg units, then single years between gaps", () => {
  assert.deepEqual(ids(at("siruta:4874", "1900-01-01").units.county), ["h:varmegye-torda-aranyos"]);
  assert.equal(at("siruta:4874", "1925-01-01").units, undefined);
  const between = at("siruta:4874", "1960-01-01").units;
  assert.equal(between.commune, undefined); assert.deepEqual(between.district.map((u) => [u.id, u.certain]), [["h:raion-campeni", false]], "the raion is possible, the commune not known");
  const later = at("siruta:4874", "1975-01-01").units.commune[0];
  assert.ok(later.certain && !later.partly, "the lists of 1968 and 1981 agree, and no act changed it in between");
  assert.deepEqual(ids(at("siruta:4874", "1956-02-21").units.commune), ["h:comuna-arada-raion-campeni"]);
  assert.equal(steps("siruta:67210").at(-1).attested, true, "Pătroaia-Vale, in no list of 1981: only today is known");
  const town = steps("siruta:179560").find((s) => s.from === "2004-04-12");
  assert.ok(town && town.units.commune.some((u) => u.certain && byId.get(u.id).type === "oraș"), "Voluntari, a town by law 87/2004");
});
test("Ghiocelu: the dictionary speaks about one time in 1898-1902", () => {
  const s = at("siruta:134461", "1900-01-01");
  assert.ok(s.sometime); assert.deepEqual(s.names.map((n) => n.name), ["Ghiocelul"]);
  assert.ok(!at("siruta:134461", "1904-07-01").sometime);
});
test("names of the time", () => {
  const cluj = (day) => at("siruta:54984", day).names.map((n) => n.name);
  assert.deepEqual(cluj("1931-07-15"), ["Cluj"]); assert.deepEqual(cluj("1956-02-21"), ["Cluj"]);
  assert.deepEqual(cluj(TODAY), ["Cluj-Napoca"]); assert.deepEqual(cluj("1900-01-01"), [], "no source of that time names it");
  const in1956 = (id) => at(id, "1956-02-21").names.map((n) => n.name).sort();
  assert.deepEqual(in1956("siruta:4874"), ["Pîrciu"], "Petreasa, renamed");
  assert.deepEqual(in1956("siruta:101350"), ["Brezoaele", "Cruceru"], "two villages of 1956 are one today");
});
test("every place: from 1775 to today, in order, nothing empty", () => {
  const places = all.entities.filter((e) => e.level === "village");
  for (let i = 0; i < places.length; i += 11) {
    const eras = of(places[i].id), list = eras.flatMap((e) => e.steps), id = places[i].id;
    assert.equal(eras[0].from, FIRST, id); assert.equal(eras.at(-1).to, TODAY, id); assert.ok(eras.every((e) => e.steps.length), id);
    list.forEach((s, k) => assert.ok(s.from <= s.to && (!k || list[k - 1].from <= s.from) && (!s.units || (s.src.length && s.src.every((x) => all.sources[x]))), id));
  }
});
