// Moldavia in 1832 on the published data: the units of the census, places of each kind of match, and nothing about other years.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("istrati/1832.json"), DAY = "1832-07-01";
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const on = (id, day = DAY) => { const u = unitsOn(all, id, day); return ["district", "county", "state"].map((l) => (u[l] ?? []).filter((x) => x.certain).map((x) => x.id).join("+")); };

test("16 ținuturi and 75 ocoale; no commune", () => {
  const count = (f) => file.entities.filter(f).length;
  assert.equal(count((e) => e.type === "ținut" && e.level === "county"), 16);
  assert.equal(count((e) => e.type === "ocol" && e.level === "district"), 75);
  assert.equal(count((e) => e.level === "commune" || e.level === "region"), 0);
  assert.equal(index.periods.find((p) => p.area === "areaMoldavia" && p.from === 1832).day, DAY);
});

test("a village, a town, Herța in Ukraine today, and a place with another name today", () => {
  assert.deepEqual(on("siruta:96487"), ["h:ocol-bahluiul-harlau-moldova", "h:tinut-harlau-moldova", "h:tara-moldovei"]);     // Cotnari
  assert.deepEqual(on("siruta:174753"), ["", "h:tinut-putna-moldova", "h:tara-moldovei"]);     // Focșani
  assert.deepEqual(on("katottg:UA73060130010067568"), ["", "h:tinut-herta-moldova", "h:tara-moldovei"]);
  assert.deepEqual(on("siruta:76120"), ["h:ocol-siretul-covurlui-moldova", "h:tinut-covurlui-moldova", "h:tara-moldovei"]);     // Mânjina, now Costache Negri
  assert.deepEqual(on("siruta:96487", "1840-07-01"), ["", "", "h:tara-moldovei"], "nothing about another year");
});

test("Iași, Bessarabia's ținut of that name, and Suceava of 1938 are other units", () => {
  const used = new Set(index.files.filter((f) => f.what === "units" && !f.path.startsWith("istrati/")).flatMap((f) => read(f.path).entities.map((e) => e.id)));
  for (const e of file.entities) if (e.level === "county" || e.level === "district") assert.ok(e.id.endsWith("-moldova") && !used.has(e.id), e.id);
});

test("every place has one parent and is in Moldavia in every source; it is in no list of Wallachia", () => {
  const up = new Map(), wallachia = new Set(read("catagrafie/1831.json").claims.flatMap((c) => c.child));
  for (const c of file.claims) { assert.deepEqual([c.from, c.to], ["1832-01-01", "1833-01-01"]); for (const k of c.child) up.set(k, [...(up.get(k) ?? []), c.parent]); }
  let found = 0;
  for (const [id, parents] of up) if (!/^h:(tinut|ocol)-/.test(id)) {
    assert.equal(parents.length, 1, id); assert.ok(!wallachia.has(id), id);
    if (!id.startsWith("h:")) { found++; assert.deepEqual(unitsOn(all, id, DAY).state.map((x) => x.id), ["h:tara-moldovei"], id); }
  }
  assert.ok(found > 1550, String(found));
});

test("parts of one place are named in the note", () => {
  assert.ok(file.claims.some((c) => c.note === "Part of it: the census lists Brăieștii Emandioaiei and Brăieștii Cavacului."));
});

test("places matched by hand: another name by the dictionary, and Bunești on the Moldavian side of the border with Bukovina", () => {
  const links = read("links.json"), file = read("istrati/1832.json"), note = (id) => file.claims.find((c) => c.child.includes(id))?.note;
  assert.equal(links.moved.find((m) => m[0] === "h:sat-lazarenii-ocol-copoul-iasi-moldova")?.[1], "siruta:97125");
  assert.match(note("siruta:97125"), /^The census lists Lăzărenii: another name of it/);
  assert.equal(links.absorbed.find((m) => m[0] === "h:sat-brandestii-tautului-ocol-campul-botosani-moldova")?.[1], "siruta:39079");
  assert.ok(links.same.some(([a, b]) => a === "siruta:147508" && b === "rohgis:006864") && !links.same.some(([a, b]) => a === "siruta:147474" && b === "rohgis:006864"));
  const state = (id, day) => unitsOn(all, id, day).state.map((u) => u.id);
  for (const day of ["1881-03-26", "1900-07-01", "1913-01-01"]) {
    assert.deepEqual(state("siruta:147508", day), ["h:regatul-romaniei"], day);
    assert.deepEqual(state("siruta:147474", day), ["h:austro-ungaria"], day);
  }
});

test("one village then and two later: each has the ocol, with a note; where two of one name are listed, the note says that it is not known which is which", () => {
  const notes = (f, id) => f.claims.filter((c) => c.child.includes(id)).map((c) => c.note), before = read("istrati/1820.json"), links = read("links.json");
  for (const id of ["siruta:148104", "siruta:148113"]) for (const f of [file, before]) assert.match(notes(f, id)[0], /^The census lists Dolhești[i]?, one village; later there were 2\.$/, id);
  for (const id of ["siruta:178581", "siruta:178590"]) assert.deepEqual(notes(file, id), ["The census lists Vizantia 2 times; which of them is this place is not known."], id);
  for (const id of ["katottg:UA73060430030024724", "katottg:UA73060430070086633"]) {
    assert.deepEqual(notes(file, id), ["The census lists Buda de Jos and Buda de Sus; which of them is this place is not known."], id);
    assert.deepEqual(unitsOn(all, id, DAY).county.map((u) => u.id), ["h:tinut-herta-moldova"], id);
  }
  assert.deepEqual(notes(file, "siruta:146806"), ["The census lists Poiana Pustie: another name of it, by the Romanian Wikipedia."], "Adâncata");
  assert.equal(links.moved.find(([old]) => old === "h:sat-tazlaul-ocol-tazlaul-de-sus-bacau-moldova")?.[1], "siruta:26298", "Zemeș");
});
