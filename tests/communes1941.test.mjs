// The communes of the census of 6 April 1941 on the published data: a case from every part of the country, and the totals of the index.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("indicator/1941.json"), APRIL = "1941-04-06", OCTOBER = "1941-10-31";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const root = (id) => all.alias.get(id) ?? id;
const on = (id, day) => unitsOn(all, root(id), day);
const ours = (units) => (units ?? []).filter((u) => u.certain && u.src.includes("indicator1941"));
const rows = readFileSync(new URL("../builders/tables/communes_1941.csv", import.meta.url), "utf8").trimEnd().split("\n").slice(1).map((l) => l.split(","));
const names = new Map(file.entities.map((e) => [root(e.id), e.names[0].name]));

const cases = [        // place, day, commune, county
  ["Esechioi, Dobruja: in Durostor until 1940", "siruta:62574", APRIL, "Esechioi", "h:judet-constanta"],
  ["Valea Largă, Transylvania", "siruta:119983", APRIL, "Valea-Largă", "h:judet-cluj-turda"],
  ["Dejani, Transylvania", "siruta:41765", APRIL, "Dejani", "h:judet-fagaras"],
  ["Băneasa, a suburban commune of Bucharest", "rohgis:001698", APRIL, "Băneasa", "h:judet-ilfov"],
  ["Turda, a town", "siruta:55268", APRIL, "Turda", "h:judet-cluj-turda"],
  ["Abaclia, Bessarabia", "cuatm:1210000", OCTOBER, "Abaclia", "h:judet-tighina"],
  ["Herța, a town of a county of the Old Kingdom", "katottg:UA73060130010067568", OCTOBER, "Herța", "h:judet-dorohoi"],
];
for (const [title, id, day, commune, county] of cases) test(title, () => {
  const u = on(id, day);
  assert.deepEqual(ours(u.commune).map((x) => names.get(x.id)), [commune]);
  assert.ok(u.county.some((x) => x.id === county && x.certain), JSON.stringify(u.county));
  assert.ok(u.state.some((x) => x.id === "h:regatul-romaniei" && x.certain));
});

test("Bessarabia was not counted in April: nothing is claimed for that day", () => {
  assert.deepEqual(ours(on("cuatm:1210000", APRIL).commune), []);
  assert.deepEqual(ours(on("cuatm:1210000", "1941-09-15").commune), [], "possible only, before the count ended");
  assert.deepEqual(ours(on("siruta:119983", "1941-04-07").commune), [], "one day only");
});

test("a commune keeps the id it has in the table of 1931, also under another spelling", () => {
  const before = new Set(read("tablou/1931.json").entities.filter((e) => e.level === "commune").map((e) => e.id));
  const communes = file.entities.filter((e) => e.level === "commune");
  assert.ok(communes.filter((e) => before.has(e.id)).length > 5700);
  assert.equal(names.get(root("h:comuna-steierdorfanina-judet-caras")), "Ștaierdorfanina");
});

test("the counties agree with those Varga gives for the same day, but for two villages on the new border", () => {
  const varga = new Map(readFileSync(new URL("../builders/tables/varga.csv", import.meta.url), "utf8").trimEnd().split("\n").slice(1).map((l) => l.split(",")).filter((v) => v[3]).map((v) => [v[0], v]));
  const both = rows.filter((r) => varga.has(r[6]));
  assert.ok(both.length > 2300);
  assert.deepEqual(both.filter((r) => varga.get(r[6])[3] !== "RO" || varga.get(r[6])[4].replaceAll(" ", "-") !== r[0]).map((r) => r[4]), ["Damiș", "Lunca-Vișagului"]);
});

test("the totals of the index: 60 counties, 149 towns", () => {
  assert.equal(new Set(rows.map((r) => r[0])).size, 60);
  assert.equal(rows.filter((r) => r[2] === "town").length, 149);
  assert.equal(new Set(rows.filter((r) => r[3]).map((r) => r[0] + r[1])).size, 73);
  assert.ok(rows.filter((r) => !r[6]).length <= 80, "places without a match");
  assert.equal(index.periods.find((p) => p.from === 1941 && p.levels.includes("commune")).day, APRIL);
});

test("the footnotes of the volume: renamed villages keep their place, new ones of the same name do not take it", () => {
  const at = (county, commune, village) => rows.find((r) => r[0] === county && r[1] === commune && r[4] === village)[6];
  assert.equal(at("Bălți", "Mălăești", "Vintilă-Brătianu"), "cuatm:4812000");                    // Camenca in 1930
  assert.equal(at("Ismail", "Alexandrești", "Alexandrești"), "katottg:UA51060090040099377");     // Satalâc-Hagi in 1930
  assert.deepEqual([at("Ilfov", "Fălcoianca", "Fălcoianca"), at("Ilfov", "Crețulești", "Fălcoianu")], ["siruta:103434", "siruta:102339"]);
  assert.deepEqual([at("Cernăuți", "Iurcăuți", "Boianceni"), at("Dorohoi", "Horbova", "Bănceni")], ["katottg:UA73060650030082072", "katottg:UA73060430020086760"]);
  assert.equal(at("Iași", "Răsboeni", "Rediu"), "");
});

test("the second reading: names of 1930 from the footnotes, a misprinted county, and Câșla is not Câșlița", () => {
  const at = (id) => { const u = on(id, OCTOBER); return [ours(u.commune)[0]?.id, u.county.find((x) => x.certain)?.id]; };
  assert.deepEqual(at("katottg:UA51040250010015619"), ["h:comuna-tatar-bunar-judet-cetatea-alba", "h:judet-chilia"], "Tatar-Bunar, called Tătărăști in 1941");
  assert.deepEqual(at("cuatm:2718000"), ["h:comuna-copanca-judet-tighina", "h:judet-tighina"], "Copanca, called I. G. Duca in 1941");
  const april = (id) => on(id, APRIL).county.filter((x) => x.certain).map((x) => x.id);
  assert.deepEqual(april("siruta:71901"), ["h:judet-dolj"], "Cârcea, printed under Gorj");
  assert.deepEqual(ours(on("siruta:161320", APRIL).commune).map((x) => x.id), ["h:comuna-casla-judet-tulcea"], "Mineri");
  assert.deepEqual(ours(on("siruta:160190", APRIL).commune).map((x) => names.get(x.id)), ["Chilia-Veche"], "Câșlița");
  const joined = new Map(read("links.json").joined.map(([id, today]) => [id, today]));
  assert.equal(joined.get("h:sat-plopi-comuna-plopi-judet-timis-torontal"), "siruta:155252");
});
