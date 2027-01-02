// 15 July 1931 on the published data: a case from every part of the country, and the totals of the table.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, nearestTo, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("tablou/1931.json"), DAY = "1931-07-15";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const root = (id) => all.alias.get(id) ?? id;
const on = (id, day = DAY) => unitsOn(all, root(id), day);
const table = readFileSync(new URL("../builders/tables/communes_1931.csv", import.meta.url), "utf8").trimEnd().split("\n").map((l) => l.split(","));

const cases = [        // place, commune, county
  ["Gilău, Transylvania", "siruta:57911", "Gilău", "h:judet-cluj"],
  ["Abaclia, Bessarabia", "cuatm:1210000", "Abaclia", "h:judet-tighina"],
  ["Letea, Dobrogea", "siruta:159918", "C. A. Rosetti", "h:judet-tulcea"],
  ["Fundeni, in a suburban commune of Bucharest", "siruta:179338", "Colentina-Fundeni", "h:judet-ilfov"],
  ["Orleak, Dobruja: Trupciular until 1942", "ekatte:53953", "Trupciular", "h:judet-caliacra"],
  ["Terter, Dobruja: Covangilar, now in the province of Razgrad", "ekatte:72337", "Covangilar", "h:judet-durostor"],
  ["Cluj, a town", "siruta:54984", "Cluj", "h:judet-cluj"],
];
for (const [title, id, commune, county] of cases) test(title, () => {
  const u = on(id);
  assert.equal(u.commune?.length, 1); assert.ok(u.commune[0].certain && u.commune[0].src.includes("tablou1931"));
  if (commune) assert.ok(byId.get(u.commune[0].id).names.some((n) => n.name === commune), JSON.stringify(byId.get(u.commune[0].id).names));
  assert.deepEqual(u.county.map((x) => x.id), [county]);
  assert.deepEqual(u.state.map((x) => x.id), ["h:regatul-romaniei"]);
});

test("Sălciile: the table confirms the commune of its own that the other source gives from 1931", () => {
  const own = on("siruta:135155").commune.filter((x) => x.certain);
  assert.deepEqual(own.map((x) => x.id), ["siruta:135146"]);
  assert.deepEqual([...own[0].src].sort(), ["acor", "tablou1931"]);
});

test("one day only: on other days the commune is offered as the nearest, and the plasă of 1930 likewise", () => {
  const id = "cuatm:1210000";
  assert.equal(on(id, "1931-07-16").commune, undefined);
  assert.equal(nearestTo(all, id, "1935-01-01").commune[0].day.slice(0, 4), "1931");
  assert.equal(on(id).district, undefined, "the table names no plasă");
  assert.ok(nearestTo(all, id, DAY).district[0].id.startsWith("h:plasa-"));
  assert.equal(index.periods.find((p) => p.from === 1931).day, DAY);
});

test("the totals of the table: 71 counties, 171 towns, 85 suburban and 7942 rural communes, numbered without a gap", () => {
  const count = (f) => file.entities.filter(f).length;
  assert.equal(count((e) => e.level === "county"), 71);
  assert.equal(count((e) => e.type === "oraș" && e.level === "commune"), 171);
  assert.equal(count((e) => e.type === "comună"), 7942 + 85);
  const numbers = new Map();
  for (const l of table.slice(1)) if (l[3] === "rural") numbers.set(l[0], (numbers.get(l[0]) ?? new Set()).add(+l[1]));
  assert.equal(numbers.size, 71);
  for (const [county, n] of numbers) assert.equal(Math.max(...n), n.size, county);
});

test("the towns are those of RoHGIS, under the same ids", () => {
  const towns = new Set(read("rohgis/1930.json").entities.filter((e) => e.type === "oraș").map((e) => e.id));
  assert.deepEqual(file.entities.filter((e) => e.level === "commune" && e.type === "oraș" && !towns.has(e.id)).map((e) => e.id), []);
});

test("every place has its commune and county; a place in two communes is one the table lists twice or in parts", () => {
  const up = new Map();
  for (const c of file.claims) for (const k of c.child) up.set(k, [...(up.get(k) ?? []), c]);
  const twice = [];
  for (const [id, claims] of up) {
    if (id === "h:regatul-romaniei") continue;
    assert.ok(byId.has(root(id)), id);
    if (id.startsWith("h:judet-")) { assert.deepEqual(claims.map((c) => c.parent), ["h:regatul-romaniei"]); continue; }
    if (claims[0].parent.startsWith("h:judet-")) { assert.equal(claims.length, 1, id); continue; }
    assert.match(claims[0].parent, /^h:(comuna|oras)-/);
    if (claims.length > 1 && !claims.every((c) => /^Part of it/.test(c.note))) twice.push(id);
    assert.ok(claims.length < 4, id);      // Trei Sate, "three villages", was three communes
  }
  assert.deepEqual(twice, ["h:sat-jupalnic-comuna-jupalnic-raion-orsova"], "the table lists this commune twice");
});

test("a place that is not found today keeps the name of the table, without a point on the map", () => {
  const gone = file.entities.filter((e) => e.level === "village" && /^h:sat-.*-(judet|cernauti)/.test(e.id));
  assert.equal(gone.length, table.filter((l) => !l.at(-2)).length);
  assert.ok(gone.length < 1800 && gone.every((e) => !e.coord && e.names[0].name));
});

test("Caliacra and Durostor: old names are kept with today's village, deserted villages have no point", () => {
  const names = (id) => file.entities.find((e) => e.id === id).names.map((n) => n.name);
  assert.deepEqual(names("ekatte:14711").sort(), ["Casim", "Cioban-Cuius", "Mamucichioi"], "Casim is General Toșevo, the others are part of it now");
  const south = table.filter((l) => ["Caliacra", "Durostor"].includes(l[0]));
  assert.ok(south.filter((l) => l.at(-1) === "deserted").every((l) => !l.at(-2)));
  assert.ok(south.filter((l) => !l.at(-2)).length <= 60);
  const at1930 = new Map(read("rohgis/1930.json").claims.flatMap((c) => c.child.map((k) => [k, c.parent])));
  for (const l of south) if (l[3] === "rural" && l.at(-2).startsWith("ekatte:")) assert.ok(at1930.get(l.at(-2))?.endsWith(`-${l[0].toLowerCase()}`), l.join());
});

test("Bessarabia: villages renamed or merged since 1945 are found, and no village of today is in two communes", () => {
  const today = (commune, village) => table.find((l) => l[2] === commune && l[4] === village).at(-2);
  assert.equal(today("Slobozia", "Chizil"), "cuatm:8501000", "Ștefan Vodă");
  assert.equal(today("Drochia", "Ghica-Vodă"), "cuatm:3621000", "Miciurin");
  assert.equal(today("Cărpineni", "Topor"), today("Cărpineni", "Cărpineni"), "merged");
  assert.equal(today("Ecaterineanca", "Valea Perjei"), "cuatm:2931000", "not its namesake in Taraclia");
  const counties = ["Bălți", "Cahul", "Cetatea Albă", "Hotin", "Ismail", "Lăpușna", "Orhei", "Soroca", "Tighina"];
  const at = new Map();
  for (const l of table) if (counties.includes(l[0]) && l.at(-2)) {
    assert.equal(at.get(l.at(-2)) ?? l[0] + l[2], l[0] + l[2], l.join());
    at.set(l.at(-2), l[0] + l[2]);
  }
});

test("Southern Bessarabia: the decree of 1945 decides which village is which", () => {
  const abroad = new Map(read("wikidata/abroad.json").entities.map((e) => [e.id, e.names.filter((n) => n.lang === "uk").map((n) => n.name)]));
  const today = (commune, village) => abroad.get(table.find((l) => ["Cetatea Albă", "Ismail", "Tighina"].includes(l[0]) && l[2] === commune && l[4] === village).at(-2)) ?? [];
  for (const [commune, village, name] of [["Paris", "Paris", "Веселий Кут"], ["Bairamcea", "Bairamcea", "Байрамча"], ["Sărata", "Sărata", "Сарата"],
    ["Friedenstal", "Friedenstal", "Мирнопілля"], ["Plotzk", "Plotzk", "Плоцьк"], ["Tuzla", "Burnas", "Лебедівка"], ["Caramahmet", "Caramahmet", "Шевченкове"],
    ["Troița", "Lac", "Височанське"], ["Vozneșeni", "Tvardița-Nouă", "Володимирівка"]]) assert.ok(today(commune, village).includes(name), `${village}: ${today(commune, village)}`);
  assert.equal(table.find((l) => l[2] === "Brieni").at(-2), "", "joined the town of Arciz");
});

test("the rest of Romania: misprints, and villages renamed or merged after 1956", () => {
  const today = (county, commune, village) => table.find((l) => l[0] === county && l[2] === commune && l[4] === village).slice(-2);
  assert.deepEqual(today("Alba", "Zladna", "Zladna"), ["siruta:1945", "spelling"]);
  assert.deepEqual(today("Hunedoara", "Vălcele-Rele", "Vălcele-Rele"), ["siruta:88751", "renamed"]);
  assert.deepEqual(today("Bacău", "Borzești", "Cerchezești-Lahovari"), today("Bacău", "Borzești", "Borzești").with(1, "merged"));
  const ids = new Set(read("census/1956.json").entities.map((e) => e.id));
  assert.deepEqual(table.filter((l) => /^h:sat-.*-raion-/.test(l.at(-2)) && !ids.has(l.at(-2))).map((l) => l[4]), [], "every id of the census still exists");
});

test("a suburb that joined a town keeps its own place, and the note names the town and the source", () => {
  const note = (village) => file.claims.find((c) => c.child.some((id) => id.startsWith(`h:sat-${village}-comuna-`)) && /^Later joined/.test(c.note ?? ""))?.note;
  assert.equal(note("gusterita"), "Later joined to Sibiu (Suciu I, p. 276).");
  assert.equal(note("burdujeni"), "Later joined to Suceava (Romanian Wikipedia, Suceava).");
  assert.equal(file.claims.filter((c) => /^Later joined/.test(c.note ?? "")).length, 143);
  assert.equal(note("comolau"), "Later joined to Reci (Law 2/1968).");
});

test("places of one name in one county are told apart", () => {
  const today = (county, commune) => table.find((l) => l[0] === county && l[2] === commune).at(-2);
  assert.deepEqual([today("Târnava Mare", "Alma"), today("Târnava Mică", "Alma")], ["siruta:145122", "siruta:144018"]);
  assert.deepEqual([today("Bihor", "Borș"), today("Bihor", "Borșia")], ["siruta:27640", "siruta:30899"]);
  assert.deepEqual([today("Hunedoara", "Vălișoara"), today("Hunedoara", "Parcurea")], ["siruta:91946", "siruta:87978"]);
  assert.deepEqual([today("Alba", "Ciunga"), today("Alba", "Oarda-de-Jos")], ["siruta:1810", "siruta:1053"]);
  assert.deepEqual([today("Someș", "Popteleac"), today("Sălaj", "Poptelec")], ["siruta:141296", "siruta:142168"]);
  assert.deepEqual([today("Bihor", "Tăut"), today("Bihor", "Tăuteu"), today("Bihor", "Brusturi"), today("Teleorman", "Lița")], ["siruta:27427", "siruta:31663", "siruta:27766", "siruta:151772"]);
});

test("two villages printed on one line have a row each, and a settlement of 1904 that joined another keeps its id", () => {
  const rows = (county, no) => Object.fromEntries(table.filter((l) => l[0] === county && l[1] === no).map((l) => [l[4], l.at(-2)]));
  assert.deepEqual([rows("Argeș", "55")["Rătești"], rows("Argeș", "55")["Tigveni"]], ["siruta:18340", "siruta:18402"]);
  assert.deepEqual([rows("Olt", "7")["Bărăști"], rows("Olt", "8")["Bărăști"]], ["siruta:125775", "siruta:125766"]);
  assert.equal(rows("Buzău", "68")["Beșhi"], "siruta:47658");
  assert.ok(file.claims.some((c) => c.child.includes("rohgis:002482") && c.note === "Later joined to Brezoaele (Law 2/1968)."));
});

test("Bessarabia and Bukovina, second reading", () => {
  const today = (county, no, village) => table.find((l) => l[0] === county && l[1] === no && l[4] === village)?.at(-2);
  // Berhomet on the Prut had been given to Seliștea, Zelena to Teiul Verde, 55 km away
  assert.equal(today("Cernăuți", "2", "Berhamutele p. Prut"), "katottg:UA73060390020084173");
  assert.equal(today("Cernăuți", "70", "Seliștea"), "");
  assert.equal(today("Hotin", "57", "Zelena"), "katottg:UA73040070020088469");
  // two communes with the same name are two villages
  assert.notEqual(today("Storojineț", "2", "Banila"), today("Storojineț", "4", "Banila"));
  assert.equal(today("Rădăuți", "7", "Gropeni"), "siruta:147018");
  assert.equal(today("Soroca", "33", "Moara-Nouă"), "cuatm:3620000");
  assert.ok(file.claims.some((c) => c.child.includes("h:sat-sadagura-oras-sadagura-cernauti") && /^Later joined to Cernăuți/.test(c.note ?? "")));
});

test("Caliacra, second reading: names that the Romanian administration gave", () => {
  const today = (no, village) => table.find((l) => l[0] === "Caliacra" && l[1] === no && l[4] === village)?.at(-2);
  assert.equal(today("15", "Cloșca"), "ekatte:66281");
  assert.equal(today("34", "Prisăcani"), "ekatte:58832");
  assert.equal(today("35", "Idris-Cuiusu"), "ekatte:48982");         // not deserted
  assert.deepEqual([today("37", "Simionova"), today("37", "Serenino")], ["ekatte:00360", "ekatte:70634"]);
});

test("a village keeps its own name of 1931 when others merged into it: issue 4", () => {
  const names = (id) => file.entities.find((e) => e.id === id)?.names.map((n) => n.name) ?? [];
  for (const [id, name] of [["ekatte:18160", "Rasoviceni"], ["ekatte:23769", "Dropia"], ["ekatte:31245", "Embie Mahle"], ["ekatte:32467", "Ciflic"], ["ekatte:40885", "Melecler"],
    ["ekatte:10149", "Denizler"], ["ekatte:55186", "Doccelar"], ["ekatte:69078", "Satu-Vechi"], ["katottg:UA51080090010094143", "Sofian"], ["cuatm:9201000", "Ungheni-Sat"],
    ["cuatm:9201000", "Ungheni-Târg"], ["cuatm:5729000", "Tocita-Răducani"], ["cuatm:6434000", "Puțunteii-Mari"], ["cuatm:7830000", "Rughi"], ["cuatm:1015003", "Troițca-Nouă"],
    ["cuatm:2727001", "Constantinești"], ["cuatm:8901000", "Telenești-Sat"], ["cuatm:6203000", "Otaci-Sat"], ["siruta:24436", "Plopana-Sat"], ["siruta:165023", "Sărățenii-de-Jos"]]) {
    assert.ok(names(id).includes(name), `${id}: ${name} is missing from ${names(id)}`);
  }
});

test("third reading: renamed, joined and deserted places, and the two called Șușița", () => {
  const links = read("links.json"), row = (county, village) => table.find((l) => l[0] === county && l[4] === village)?.slice(-2);
  assert.deepEqual(row("Tighina", "Râileni"), ["katottg:UA51060050340053969", "renamed"]);
  assert.deepEqual(row("Cetatea Albă", "Halle"), ["", "deserted"]);
  assert.deepEqual([row("Mehedinți", "Șușița")[0], row("Gorj", "Sușița")[0]], ["siruta:112021", "siruta:80588"]);
  assert.equal(on("siruta:112021").county[0].id, "h:judet-mehedinti");
  assert.equal(links.moved.find((m) => m[0] === "h:sat-ion-lahovari-comuna-ghimbasani-judet-ialomita")?.[1], "siruta:94250");
  assert.ok(file.claims.some((c) => c.child.includes("h:sat-sabolat-comuna-saba-colonie-judet-cetatea-alba") && /^Later joined to Bilenke/.test(c.note ?? "")));
});

test("fourth reading: the Romanian Wikipedia's lists of the plăși, unless an official source says otherwise", () => {
  const links = read("links.json"), row = (county, village) => table.find((l) => l[0] === county && l[4] === village)?.slice(-2);
  assert.deepEqual(row("Cahul", "Oituz"), ["cuatm:8723001", "renamed"]);
  assert.deepEqual(row("Tighina", "Gura Văilor"), ["katottg:UA51060050130097276", "renamed"]);
  assert.deepEqual(row("Hotin", "Heredeuca"), ["", "deserted"]);
  assert.deepEqual([row("Cetatea Albă", "Cașpalat"), row("Bălți", "Strâmba")[0]], [["", ""], "cuatm:7131000"]);
  assert.equal(links.moved.find((m) => m[0] === "h:sat-oituz-comuna-aluatu-judet-cahul")?.[1], "cuatm:8723001");
  assert.ok(file.claims.some((c) => c.child.includes("h:sat-cartusa-comuna-durlesti-judet-lapusna") && /^Later joined to Durlești/.test(c.note ?? "")));
});
