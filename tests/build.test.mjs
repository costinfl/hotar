// The published files: sound, each source on its own and with a licence, and joined as the site joins them.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { unitsOn, nearestTo, check, join } from "../site/resolve.js";

const root = new URL("..", import.meta.url);
const text = (path) => readFileSync(new URL(path, root), "utf8");
const read = (path) => JSON.parse(text(`site/data/${path}`));
const index = read("index.json"), links = read("links.json");
const units = index.files.filter((f) => f.what === "units");
const all = join(units.map((f) => read(f.path)), links.same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const show = (units) => Object.fromEntries(Object.entries(units).map(([level, list]) => [level, list.map((u) => u.id.replace(/^h:/, "") + (u.certain === false ? "?" : ""))]));

test("the joined data is sound", () => assert.deepEqual(check(all).slice(0, 5), []));

test("every file is listed, and only listed files are published", () => {
  const found = readdirSync(new URL("site/data", root), { recursive: true }).map((f) => f.replaceAll("\\", "/")).filter((f) => f.endsWith(".json"));
  assert.deepEqual(found.sort(), ["index.json", "links.json", ...index.files.map((f) => f.path)].sort());
});

test("every source has a licence, and NOTICE.md clears its folder", () => {
  const cleared = new Map([...text("NOTICE.md").matchAll(/^\| `([a-z]+)\/` \|[^|]*\|\s*([^|]+?)\s*\|/gm)].map((m) => [m[1], m[2]]));
  for (const f of index.files) {
    const folder = f.path.split("/")[0], sources = read(f.path).sources;
    assert.ok(cleared.has(folder), `${folder}/ is not in the table of NOTICE.md`);
    if (folder === "curated") continue;      // our own claims: each cites what was read, nothing is copied
    if (f.path === "law/since-1981.json") assert.ok(Object.keys(sources).every((s) => /^act\d+_\d{4}$/.test(s)), "only acts of the state in this file");
    else assert.equal(Object.keys(sources).length, 1, `${f.path}: one source per file`);
    for (const s of Object.values(sources)) {
      assert.ok(s.licence && s.url && s.title, `${f.path}: no licence, link or title`);
      assert.equal(s.licence, cleared.get(folder), `${f.path}: not the licence in NOTICE.md`);
    }
  }
});

test("the credits survive the joining", () => {
  for (const f of units) for (const [id, s] of Object.entries(read(f.path).sources)) if (s.licence) assert.deepEqual(all.sources[id], s);
  assert.equal(all.sources.dictionary.credit, "Marius Comper");
  assert.match(all.sources.dictionary.changes, /Only the plasă, commune and county were extracted/);
});

test("Sălciile on built data", () => {
  const id = all.alias.get("rohgis:001283");
  assert.equal(id, "siruta:135155");
  assert.deepEqual(show(unitsOn(all, id, "1892-11-01")).district, ["plasa-campu-prahova"]);
  assert.deepEqual(show(unitsOn(all, id, "1900-06-01")), { commune: ["siruta:135146"], district: ["plasa-podgoria-cricov", "plasa-campu-prahova?"], county: ["judet-prahova"], state: ["regatul-romaniei"] });
  assert.deepEqual(unitsOn(all, id, "1904-06-01").commune[0].src.sort(), ["acor", "rohgis"]);
  assert.deepEqual(show(unitsOn(all, id, "2027-01-01")), { commune: ["siruta:135146"], county: ["judet-prahova"], state: ["romania"] });
});

test("a gap stays a gap, and the closest known date is given apart", () => {
  const id = all.alias.get("rohgis:001006") ?? "rohgis:001006";        // Slobozia, commune of Cîmpina
  assert.equal(unitsOn(all, id, "1903-12-01").commune, undefined);
  assert.equal(nearestTo(all, id, "1903-12-01").commune[0].day, "1904-01-01");
  assert.equal(nearestTo(all, id, "1903-12-01", 0).commune, undefined);
  // village in commune 1904, commune in plasă 1902: both dates and both sources are given
  const [plasa] = nearestTo(all, id, "1904-06-01").district;
  assert.ok(plasa.span[0] < "1903" && plasa.src.includes("dictionary"));
  assert.equal(nearestTo(all, id, "1904-06-01").commune, undefined);
});

test("no name has a space at its ends, or two in a row", () => {
  const wrong = units.flatMap((f) => read(f.path).entities.flatMap((e) => e.names.filter((n) => n.name !== n.name.trim().replace(/\s+/g, " ")).map((n) => `${e.id} "${n.name}"`)));
  assert.deepEqual(wrong, []);
  assert.ok(byId.get(all.alias.get("dict:15005") ?? "dict:15005").names.some((n) => n.name === "Băleni-Motrogani"), "the dictionary has an article of that name");
});

for (let part = 0; part < 4; part++) test(`any source can be left out, part ${part + 1} of 4`, () => {      // four parts, so that they can run side by side
  for (const f of units.filter((_, i) => i % 4 === part)) {
    const rest = join(units.filter((u) => u !== f).map((u) => read(u.path)), links.same);
    assert.deepEqual(check(rest).slice(0, 3), [], `without ${f.path}`);
  }
});

test("coverage does not shrink unnoticed", () => {
  const places = read("rohgis/1904.json").entities.filter((e) => e.level === "village").map((e) => all.alias.get(e.id) ?? e.id);
  const have = (day, level) => places.filter((p) => unitsOn(all, p, day)[level]).length / places.length;
  assert.ok(have("1904-06-01", "commune") > 0.99);
  assert.ok(have("1904-06-01", "state") > 0.99);
  assert.ok(have("1900-06-01", "district") > 0.6, String(have("1900-06-01", "district")));
});

test("a plasă marked as preferred won a vote, with the reason", () => {
  for (const c of all.claims) if (c.preferred) assert.match(c.note, /\d+ of \d+ articles/);
  assert.ok(byId.get("h:plasa-campu-prahova") && byId.get("h:plasa-cricov-prahova"));
});

test("each state has its own Wikidata item: the Kingdom of Romania is not today's Romania", () => {
  const items = new Map();
  for (const e of units.flatMap((f) => read(f.path).entities)) if (e.level === "state") {
    assert.match(e.xref?.wikidata ?? "", /^Q\d+$/, e.id);
    assert.equal(items.get(e.xref.wikidata) ?? e.id, e.id, e.xref.wikidata);
    items.set(e.xref.wikidata, e.id);
  }
  assert.equal(items.get("Q203493"), "h:regatul-romaniei"); assert.equal(items.get("Q218"), "h:romania");
});

test("a place that joined another one names a place of today and its source", () => {
  const id = (x) => all.alias.get(x) ?? x, near = new Set(links.near.map(([a]) => id(a))), day = "2100-01-01", seen = new Set();
  for (const [old, now, src] of links.joined) {
    assert.ok(byId.has(id(old)) && !seen.has(old), old); seen.add(old);
    assert.deepEqual(Object.keys(unitsOn(all, id(old), day)).filter((l) => l !== "state"), [], `${old} is still a place of its own`);
    assert.ok(unitsOn(all, id(now), day).commune, now);
    assert.ok(src && !near.has(id(old)), old);
  }
  const into = (name) => links.joined.find(([old]) => byId.get(id(old)).names[0].name === name).slice(1);
  assert.deepEqual(into("Militari"), ["siruta:179132", "Wikidata, Q2033425"]);
  assert.deepEqual(into("Gușterița"), ["siruta:143469", "Suciu I, p. 276"]);
});

test("the large cities have a town above them on every day with a source for towns", () => {
  const city = (id, day) => unitsOn(all, id, day).commune?.map((u) => byId.get(u.id).type);
  for (const id of ["siruta:179132", "siruta:54984", "siruta:95079", "siruta:155252", "siruta:109782", "siruta:120735"]) {
    for (const day of ["1930-07-01", "1931-07-15", "1956-02-21"]) assert.deepEqual(city(id, day), ["oraș"], `${id} ${day}`);
    assert.deepEqual(city(id, "2100-01-01"), ["municipiu"], id);
  }
  const bucharest = unitsOn(all, "siruta:179132", "2100-01-01");
  assert.equal(bucharest.county, undefined);
  assert.deepEqual(byId.get(bucharest.commune[0].id).skips, ["district", "county"]);
  assert.equal(all.alias.get("rohgis:005839"), "siruta:109782");     // Turnul Severin and Drobeta-Turnu Severin are one place
});

test("former ids lead to a place in the data", () => {
  const { moved, absorbed } = read("links.json"), next = new Map();
  const present = new Set(index.files.filter((f) => f.what === "units").flatMap((f) => read(f.path).entities.map((e) => e.id)));
  for (const [old, now] of [...moved, ...absorbed]) next.set(old, [...(next.get(old) ?? []), now]);
  const ends = (id, seen = []) => { assert.ok(!seen.includes(id), `a circle: ${id}`); return next.has(id) ? next.get(id).flatMap((n) => ends(n, [...seen, id])) : [id]; };
  for (const [old] of [...moved, ...absorbed]) { assert.ok(!present.has(old), `${old} is in the data`); for (const id of ends(old)) assert.ok(present.has(id), `${old} → ${id}`); }
  assert.equal(new Set([...moved, ...absorbed].map(([old]) => old)).size, 1970, "add to this number, never take away");
  assert.deepEqual(moved.filter(([old]) => absorbed.some(([o]) => o === old)), []);
  // half a village of today is not that village: issue 2
  assert.deepEqual(moved.filter((l) => l[2] === "part"), []);
  assert.ok(absorbed.some(([old]) => old === "h:sat-isvoru-din-fata-comuna-creteni-judet-valcea"));
});

test("two communes never share an id, and two of today's never lead to one entry", () => {
  const today = read("wikidata/today.json").entities.filter((e) => e.level !== "village").map((e) => e.id), root = new Map(), top = (x) => { while (root.has(x)) x = root.get(x); return x; };
  for (const [a, b] of read("links.json").same) if (top(a) !== top(b)) root.set(top(a), top(b));
  const led = new Map();
  for (const id of today) { assert.ok(!led.has(top(id)), `${id} and ${led.get(top(id))} are joined`); led.set(top(id), id); }
  // the villages of one commune in two lists are the same or close; those of a commune of the same name elsewhere in the county were 23 km away or more
  const at = new Map(), level = new Map(), kids = new Map();
  for (const f of index.files.filter((f) => f.what === "units")) {
    const { entities, claims } = read(f.path);
    for (const e of entities) { level.set(e.id, e.level); if (e.coord && !at.has(e.id)) at.set(e.id, e.coord); }
    if (/^(tablou|census|law)/.test(f.path)) for (const c of claims) for (const k of [c.child].flat()) { const by = kids.get(c.parent) ?? new Map(); kids.set(c.parent, by); by.set(f.path, [...(by.get(f.path) ?? []), k]); }
  }
  const km = (a, b) => Math.hypot(a[0] - b[0], (a[1] - b[1]) * Math.cos(a[0] * Math.PI / 180)) * 111.2;
  for (const [id, by] of kids) {
    if (level.get(id) !== "commune") continue;
    const lists = [...by].map(([path, ids]) => [path, ids.filter((k) => at.has(k)).map((k) => at.get(k))]).filter(([, p]) => p.length);
    for (const [i, [one, a]] of lists.entries()) for (const [other, b] of lists.slice(i + 1)) assert.ok(a.some((p) => b.some((q) => km(p, q) < 12)), `${id} is another commune in ${other} than in ${one}`);
  }
});

test("a village of 1904 that was renamed in 1964 or 1968 is today's village, and one that was merged names the village it joined", () => {
  const same = new Map(links.same.map(([a, b]) => [b, a])), joined = new Map(links.joined.map(([a, b]) => [a, b]));
  assert.equal(same.get("rohgis:003243"), "siruta:13347", "Vieroși is Făgetu");
  assert.equal(same.get("rohgis:009339"), "siruta:22683", "Unguri is Arini");
  assert.equal(joined.get("rohgis:005339"), "siruta:70539", "Amzulești joined Afumați");
  assert.deepEqual([joined.get("rohgis:009001"), same.get("rohgis:009001")], ["siruta:97223", undefined], "the old Zberoaia joined Scoposeni; today's is Zberoaia Nouă");
  assert.equal(same.get("rohgis:009291"), "siruta:176463", "Argeaua is Argea");
  assert.equal(same.get("rohgis:007423"), "siruta:122962", "Audia is Hangu; the old Hangu was abolished for the lake of Bicaz");
  assert.equal(joined.get("rohgis:003392"), "siruta:13677", "Datcu joined Costești");
  assert.equal(joined.get("rohgis:007424"), "siruta:122962", "Boboteni joined Audia, which is Hangu since 1968");
  assert.ok(links.joined.filter(([, , src]) => src === "Law 2/1968").length > 700);
  // in 1968 a neighbour took the name of the village that was abolished
  assert.deepEqual([same.get("rohgis:004797"), joined.get("rohgis:004794")], ["siruta:173604", "siruta:173613"], "Pietroasa is Sutești, the old Sutești joined Boroșești");
  assert.deepEqual([same.get("rohgis:004028"), joined.get("rohgis:004018")], ["siruta:127420", "siruta:127466"], "Ștefănești is Leleasca, the old Leleasca joined Tonești");
});
