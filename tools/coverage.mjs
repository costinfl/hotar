// Writes docs/coverage.md: what the published data knows about each county of the Old Kingdom. node tools/coverage.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";
const read = (p) => JSON.parse(readFileSync(new URL(`../site/data/${p}`, import.meta.url), "utf8"));
const index = read("index.json"), links = read("links.json");
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), links.same);
const id = (x) => all.alias.get(x) ?? x, byId = new Map(all.entities.map((e) => [e.id, e]));
const settlements = read("rohgis/1904.json"), same = new Set(links.same.filter(([, b]) => /^rohgis:\d/.test(b) && !b.includes("c")).filter(([a]) => !a.startsWith("dict:")).map(([, b]) => b)), near = new Set(links.near.map(([a]) => a));
const preferred = new Set(all.claims.filter((c) => /articles about the commune/.test(c.note ?? "")).map((c) => c.child));
const row = () => ({ places: 0, communes: new Set(), named: 0, plasaCommune: 0, conflict: 0, c1900: 0, plasa: 0, today: 0, near: 0 });
const table = new Map(), total = row(), countyOf = new Map();
for (const c of settlements.claims) if (c.parent.startsWith("h:judet")) for (const k of c.child) countyOf.set(k, c.parent);
for (const c of settlements.claims) if (!c.parent.startsWith("h:judet")) {
  const county = countyOf.get(c.parent), r = table.get(county) ?? table.set(county, row()).get(county), commune = byId.get(id(c.parent));
  const u = unitsOn(all, commune.id, "1900-07-01");
  for (const t of [r, total]) { t.communes.add(c.parent); t.named += commune.names.length > 0; t.plasaCommune += !!u.district; t.conflict += preferred.has(commune.id); }
  for (const v of c.child) {
    const w = unitsOn(all, id(v), "1900-07-01");
    for (const t of [r, total]) { t.places++; t.c1900 += !!w.commune; t.plasa += !!w.district; t.today += same.has(v); t.near += near.has(v); }
  }
}
const pc = (a, b) => `${a} (${Math.round((100 * a) / b)}%)`;
const line = (name, r) => `| ${name} | ${r.communes.size} | ${pc(r.named, r.communes.size)} | ${pc(r.plasaCommune, r.communes.size)} | ${r.conflict} | ${r.places} | ${pc(r.c1900, r.places)} | ${pc(r.plasa, r.places)} | ${pc(r.today, r.places)} | ${pc(r.near, r.places)} |`;
const rows = [...table].map(([c, r]) => [byId.get(c).names[0].name, r]).sort((a, b) => a[0].localeCompare(b[0], "ro"));

// 1930: every county, and in which country its places are today
const rows30 = new Map(), sum30 = { plasi: 0, towns: 0, places: 0, inTown: 0, edge: 0, ro: 0, md: 0, ua: 0, bg: 0, gone: 0 };
const file30 = read("rohgis/1930.json"), up30 = new Map(file30.claims.flatMap((c) => c.child.map((k) => [k, c.parent])));
for (const e of file30.entities) if (e.level === "county") rows30.set(e.id, { name: e.names[0].name, ...Object.fromEntries(Object.keys(sum30).map((k) => [k, 0])) });
const today = { siruta: "ro", wikidata: "ro", cuatm: "md", katottg: "ua", ekatte: "bg", rohgis: "gone" };
for (const e of file30.entities) if (up30.get(e.id)?.startsWith("h:judet")) for (const r of [rows30.get(up30.get(e.id)), sum30]) r[e.type === "oraș" ? "towns" : "plasi"]++;
for (const c of file30.claims) if (c.note) for (const r of [rows30.get(up30.get(c.parent)), sum30]) {
  r.places += c.child.length; if (c.parent.startsWith("h:oras")) r.inTown += c.child.length;
  if (c.note.includes("less than 500 m")) r.edge += c.child.length;
  for (const k of c.child) r[today[k.split(":")[0]]]++;
}
const line30 = (n, r) => `| ${n} | ${r.plasi} | ${r.towns} | ${r.places} | ${r.inTown} | ${pc(r.edge, r.places)} | ${r.ro || ""} | ${r.md || ""} | ${r.ua || ""} | ${r.bg || ""} | ${r.gone || ""} |`;

// Habsburg lands: the share of places with a county or district
const habsburg = [...new Set(read("ohm/provinces.json").claims.filter((c) => c.parent === "h:austro-ungaria").flatMap((c) => c.child).map(id))];
const land = (p) => { const on = (d) => unitsOn(all, p, d).region?.[0].id; return on("1900-07-01") === "h:bucovina" ? "Bukovina" : on("1866-07-01") === "h:transilvania" ? "Transylvania" : on("1776-07-01") === "h:regatul-ungariei" ? "Crișana, Sătmar, Maramureș" : "Banat"; };
const lands = new Map(["Transylvania", "Crișana, Sătmar, Maramureș", "Banat", "Bukovina"].map((n) => [n, []])), years = [1776, 1800, 1812, 1830, 1852, 1856, 1865, 1870, 1874, 1880, 1900, 1917];
for (const p of habsburg) lands.get(land(p)).push(p);
const share = (list, y) => { const n = list.filter((p) => { const u = unitsOn(all, p, `${y}-07-01`); return u.county || u.district || u.commune; }).length; return n ? `${Math.round((100 * n) / list.length)}%` : "–"; };
// 1956: every region of the census
const file56 = read("census/1956.json"), up56 = new Map(file56.claims.flatMap((c) => c.child.map((k) => [k, c.parent]))), rows56 = new Map(), row56 = () => ({ raions: 0, towns: 0, communes: 0, places: 0, now: 0, old: 0, gone: 0 }), sum56 = row56();
const regionOf = (k) => { while (up56.get(k) !== "h:rpr") k = up56.get(k); return k; };
for (const e of file56.entities) if (e.level === "region") rows56.set(e.id, { name: e.type === "oraș" ? "București (the city)" : e.names[0].name, ...row56() });
for (const e of file56.entities) if (e.level === "district" || e.level === "commune") for (const r of [rows56.get(regionOf(e.id)), sum56]) r[e.level === "district" ? "raions" : e.type === "oraș" ? "towns" : "communes"]++;
for (const k of up56.keys()) if (!k.startsWith("h:") || k.startsWith("h:sat-")) for (const r of [rows56.get(regionOf(k)), sum56]) { r.places++; r[k.startsWith("h:") ? "gone" : k.startsWith("rohgis:") ? "old" : "now"]++; }
const line56 = (n, r) => `| ${n} | ${r.raions} | ${r.towns} | ${r.communes} | ${r.places} | ${pc(r.now, r.places)} | ${r.old || ""} | ${pc(r.gone, r.places)} |`;

// 1931: every county of the table
const file31 = read("tablou/1931.json"), up31 = new Map(), rows31 = new Map(), row31 = () => ({ towns: 0, communes: 0, places: 0, ro: 0, md: 0, ua: 0, bg: 0, old: 0, gone: 0 }), sum31 = row31();
for (const c of file31.claims) for (const k of c.child) up31.set(k, c.parent);
for (const e of file31.entities) if (e.level === "county") rows31.set(e.id, { name: e.names[0].name, ...row31() });
for (const e of file31.entities) if (e.level === "commune") for (const r of [rows31.get(up31.get(e.id)), sum31]) r[e.type === "oraș" ? "towns" : "communes"]++;
for (const [k, p] of up31) if (/^h:(comuna|oras)-/.test(p)) for (const r of [rows31.get(up31.get(p)), sum31]) { r.places++; r[{ ...today, rohgis: "old", h: /-raion-/.test(k) ? "old" : "gone" }[k.split(":")[0]]]++; }
const line31 = (n, r) => `| ${n} | ${r.towns} | ${r.communes} | ${r.places} | ${r.ro || ""} | ${r.md || ""} | ${r.ua || ""} | ${r.bg || ""} | ${r.old || ""} | ${r.gone ? pc(r.gone, r.places) : ""} |`;

// 1831 and 1832: every county of the censuses of Wallachia and Moldavia
const census = (path) => {
  const file = read(path), up = new Map(), rows = new Map(), row = () => ({ units: 0, places: 0, now: 0, old: 0, gone: 0 }), sum = row();
  for (const c of file.claims) for (const k of c.child) up.set(k, c.parent);
  const level = new Map(file.entities.map((e) => [e.id, e.level]));
  for (const e of file.entities) if (e.level === "county") rows.set(e.id, { name: e.names[0].name, ...row() });
  for (const e of file.entities) if (e.level === "district") for (const r of [rows.get(up.get(e.id)), sum]) r.units++;
  for (const [k, p] of up) if ((level.get(k) ?? "village") === "village") for (const r of [rows.get(p) ?? rows.get(up.get(p)), sum]) { r.places++; r[k.startsWith("h:") ? "gone" : k.startsWith("rohgis:") ? "old" : "now"]++; }
  return [...[...rows.values()].sort((a, b) => a.name.localeCompare(b.name, "ro")).map((r) => line1831(r.name, r)), line1831("**All**", sum)].join("\n");
};
const line1831 = (n, r) => `| ${n} | ${r.units} | ${r.places} | ${pc(r.now, r.places)} | ${r.old || ""} | ${pc(r.gone, r.places)} |`;

// 1907: every Hungarian county of the dictionary of Moldovan and Togan
const file07 = read("togan/1907.json"), up07 = new Map(), rows07 = new Map(), row07 = () => ({ districts: 0, towns: 0, communes: 0, places: 0, gone: 0 }), sum07 = row07(), level07 = new Map(file07.entities.map((e) => [e.id, e]));
for (const c of file07.claims) if (level07.has(c.parent)) for (const k of c.child) up07.set(k, c.parent);
const county07 = (id) => { while (id && level07.get(id)?.level !== "county") id = up07.get(id); return rows07.get(id); };
for (const e of file07.entities) if (e.level === "county") rows07.set(e.id, { name: e.names[0].name.replace(" vármegye", ""), ...row07() });
for (const e of file07.entities) if (e.level === "district" || e.level === "commune") for (const r of [county07(e.id), sum07]) r[e.level === "district" ? "districts" : e.type === "oraș" ? "towns" : "communes"]++;
for (const [k, p] of up07) if ((level07.get(k)?.level ?? "village") === "village") for (const r of [county07(p), sum07]) { r.places++; if (/^h:sat-.*-kozseg-/.test(k)) r.gone++; }
const line07 = (n, r) => `| ${n} | ${r.districts} | ${r.towns || ""} | ${r.communes} | ${r.places} | ${r.gone || ""} |`;

// 1893: the communes that the book of 1907 does not have
const file93 = read("dvorzsak/1893.json"), up93 = new Map(), level93 = new Map(file93.entities.map((e) => [e.id, e])), rows93 = new Map(), row93 = () => ({ districts: 0, communes: 0, places: 0 }), sum93 = row93();
for (const c of file93.claims) if (level93.has(c.parent)) for (const k of c.child) up93.set(k, c.parent);
for (const e of file93.entities) if (e.level === "county") rows93.set(e.id, { name: e.names[0].name.replace(" vármegye", ""), ...row93() });
for (const k of up93.keys()) { let top = k; while (up93.has(top)) top = up93.get(top); const l = level93.get(k)?.level ?? "village"; for (const r of [rows93.get(top), sum93]) r[{ district: "districts", commune: "communes", village: "places" }[l]]++; }
const line93 = (n, r) => `| ${n} | ${r.districts} | ${r.communes} | ${r.places} |`;

// 1896: every district of Bukovina in the dictionary of Grigorovitza
const file96 = read("grigorovitza/1896.json"), up96 = new Map(), row96 = () => ({ towns: 0, communes: 0, places: 0, gone: 0 }), sum96 = row96(), rows96 = new Map(), level96 = new Map(file96.entities.map((e) => [e.id, e])), names96 = new Map(read("histogis/1815-1918.json").entities.map((e) => [e.id, (e.names.find((n) => n.lang === "ro") ?? e.names[0]).name]));
for (const c of file96.claims) if (!["h:bucovina", "h:austro-ungaria"].includes(c.parent)) for (const k of c.child) up96.set(k, c.parent);
const in96 = (id) => { while (up96.has(id)) id = up96.get(id); if (!rows96.has(id)) rows96.set(id, { name: names96.get(id), ...row96() }); return rows96.get(id); };
for (const e of file96.entities) if (e.level === "commune") for (const r of [in96(e.id), sum96]) r[e.type === "comună rurală" ? "communes" : "towns"]++;
for (const r of [in96("h:stadt-czernowitz"), sum96]) r.towns++;      // its entity is in HistoGIS
for (const k of up96.keys()) if (level96.get(k)?.level !== "commune") for (const r of [in96(k), sum96]) { r.places++; if (/-gemeinde-/.test(k)) r.gone++; }
const line96 = (n, r) => `| ${n} | ${r.towns || ""} | ${r.communes || ""} | ${r.places} | ${r.gone || ""} |`;

writeFileSync(new URL("../docs/coverage.md", import.meta.url), `# Coverage

## Old Kingdom, 1898–1904

Made by \`node tools/coverage.mjs\` from the published data. The rest is a gap, and the site shows it as one.

- **Communes 1904**: codes in RoHGIS. **Named**, **with plasă**: matched to a commune of the dictionary, which gives both; a commune of one settlement without a match has the settlement's name ([sources-1904.md](sources-1904.md)).
- **Conflicts**: the dictionary's articles about one commune name more than one plasă. All are kept; the majority is marked.
- **Places**: RoHGIS settlements that have a commune. **Commune c. 1900**, **plasă c. 1900**: from the dictionary.
- **Today**: the same settlement is found in Wikidata by name. **Only near**: a village with another name is within 1.5 km; it may be
  the same place renamed, so it is shown as not confirmed.

| County | Communes 1904 | Named | With plasă | Conflicts | Places | Commune c. 1900 | Plasă c. 1900 | Today | Only near |
|---|---|---|---|---|---|---|---|---|---|
${rows.map(([n, r]) => line(n, r)).join("\n")}
${line("**All**", total)}

## 1930, all territories

Every place gets its county and plasă from the area its point is in. A town was outside the plăși, so its places have none.
**Near an edge**: the point is less than 500 m from the next unit, so the neighbour is possible; the site says so.
**No match today**: settlements of 1904 without a village of the same name today. The communes are known for 1931, below.

| County | Plăși | Towns | Places | In a town | Near an edge | Romania | Moldova | Ukraine | Bulgaria | No match today |
|---|---|---|---|---|---|---|---|---|---|---|
${[...rows30.values()].sort((a, b) => a.name.localeCompare(b.name, "ro")).map((r) => line30(r.name, r)).join("\n")}
${line30("**All**", sum30)}

## 15 July 1931, all territories

Every commune and town of the ministry's table, with its villages. It says nothing about any other day, and names no plasă.
**Before**: found only among the settlements of 1904 or the places of the census of 1956. **Not found**: shown without a point on the
map; the rows without \`today\` in \`builders/tables/communes_1931.csv\`. Most are hamlets of the Bugeac, the Dobrogea and the plains that were
renamed or no longer exist; \`match\` says "deserted" where a source says so.

| County | Towns | Communes | Places | Romania | Moldova | Ukraine | Bulgaria | Before | Not found |
|---|---|---|---|---|---|---|---|---|---|
${[...rows31.values()].sort((a, b) => a.name.localeCompare(b.name, "ro")).map((r) => line31(r.name, r)).join("\n")}
${line31("**All**", sum31)}

## Habsburg lands, 1775–1918

The share of places with a county, seat, Kreis, frontier regiment or, in Bukovina, district. The state is known for every place
and year, the province for nearly all. Transylvania is taken with its borders of 1866.

| Land | Places | ${years.join(" | ")} |
|---|---|${years.map(() => "---").join("|")}|
${[...lands].map(([n, list]) => `| ${n} | ${list.length} | ${years.map((y) => share(list, y)).join(" | ")} |`).join("\n")}

## 1820, Moldavia

The places of the census of 1820 west of the Prut; the registers of Tecuci, Covurlui and Tutova are lost ([sources-1820.md](sources-1820.md)). The
columns are as for 1831, below. **Not found** also counts the places that only the census of 1832 has too.

| Ținut | Ocoale | Places | Today | 1904 only | Not found |
|---|---|---|---|---|---|
${census("istrati/1820.json")}

## 1831, Wallachia

The villages of the census, with their plasă or plai and county. The year is known, not the day. Several villages of 1831 that are one
place today count once. **Today**: found among today's villages. **1904 only**: a settlement of 1904 that is no village today. **Not found**:
shown without a point on the map; the rows without \`today\` in \`builders/tables/catagrafie_1831.csv\`.

| County | Plăși and plaiuri | Places | Today | 1904 only | Not found |
|---|---|---|---|---|---|
${census("catagrafie/1831.json")}

## 1832, Moldavia

The places of the census west of the Prut, with their ocol and ținut; towns have no ocol, and Herța had none. The columns are as above; the rows
without \`today\` are in \`builders/tables/catagrafie_1832.csv\`.

| Ținut | Ocoale | Places | Today | 1904 only | Not found |
|---|---|---|---|---|---|
${census("istrati/1832.json")}

## About 1896, Bukovina

The communes and the hamlets of which the book names the commune ([sources-1896.md](sources-1896.md)). **Not found**: the rows without \`today\` in
\`builders/tables/grigorovitza_1896.csv\`.

| District | Towns | Communes | Places | Not found |
|---|---|---|---|---|
${[...[...rows96.values()].sort((a, b) => a.name.localeCompare(b.name, "ro")).map((r) => line96(r.name, r)), line96("**All**", sum96)].join("\n")}

## 1893, Transylvania, Banat, Crișana and Maramureș

Only the places for which the book of 1907 (below) names no commune ([sources-1893.md](sources-1893.md)).

| County | Districts | Communes | Places |
|---|---|---|---|
${[...[...rows93.values()].sort((a, b) => a.name.localeCompare(b.name, "hu")).map((r) => line93(r.name, r)), line93("**All**", sum93)].join("\n")}

## About 1907, Transylvania, Banat, Crișana and Maramureș

The communes with Romanian inhabitants in the Hungarian counties, as far as they are in Romania today ([sources-1907.md](sources-1907.md)). A place in two counties
of the time counts in one. **Not found**: shown without a point on the map; the rows without \`today\` in \`builders/tables/togan_1907.csv\`.

| County | Districts | Towns | Communes | Places | Not found |
|---|---|---|---|---|---|
${[...[...rows07.values()].sort((a, b) => a.name.localeCompare(b.name, "hu")).map((r) => line07(r.name, r)), line07("**All**", sum07)].join("\n")}

## 21 February 1956

Every town and village of the census, with its commune, raion and region. It says nothing about any other day.
**Today**: found among today's villages. **1904 only**: a settlement of 1904 that is no village today. **Not found**: shown without
a point on the map; the rows without \`today\` in \`builders/tables/census_1956.csv\`.

| Region | Raions | Towns | Communes | Places | Today | 1904 only | Not found |
|---|---|---|---|---|---|---|---|
${[...rows56.values()].sort((a, b) => a.name.localeCompare(b.name, "ro")).map((r) => line56(r.name, r)).join("\n")}
${line56("**All**", sum56)}
`);
