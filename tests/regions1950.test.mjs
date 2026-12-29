// Regions and raions of 1950-1968 on the published data.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const file = read("rowiki/regions.json");
const all = join(read("index.json").files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const name = new Map(all.entities.map((e) => [e.id, e.names[0]?.name]));
const regions = (id) => ["1951-06-01", "1954-01-01", "1956-02-21", "1958-01-01", "1962-01-01"].map((d) => (unitsOn(all, id, d).region ?? []).map((u) => name.get(u.id).replace("Regiunea ", "") + (u.certain ? "" : "?")).join(" + "));

test("the Hungarian Autonomous Region: 1952 to 1960, then Mureș-Autonomă Maghiară", () => {
  assert.deepEqual(regions("siruta:114328"), ["Mureș?", "Autonomă Maghiară?", "Autonomă Maghiară", "Autonomă Maghiară?", "Mureș-Autonomă Maghiară?"], "Târgu Mureș");
  assert.deepEqual(regions("siruta:63759"), ["Stalin?", "Autonomă Maghiară?", "Autonomă Maghiară", "Autonomă Maghiară?", "Brașov?"], "Târgu Secuiesc");
  assert.deepEqual(regions("siruta:114934"), ["Mureș?", "Stalin?", "Stalin", "Stalin?", "Mureș-Autonomă Maghiară?"], "Târnăveni");
});
test("the raions of the Hungarian Autonomous Region, by period", () => {
  const raions = (from) => file.claims.filter((c) => c.parent === "h:regiune-autonoma-maghiara" && c.from === from).flatMap((c) => c.child).filter((id) => id.startsWith("h:raion-"));
  assert.equal(raions("1952-09").length, 9);
  assert.deepEqual(raions("1956-01-10").filter((r) => !raions("1952-09").includes(r)), ["h:raion-cristuru-secuiesc"]);
});
test("which villages a raion had is certain only on the day of the census", () => {
  for (const c of file.claims) if (c.parent.startsWith("h:raion-")) {
    assert.ok(c.from.endsWith("..1956-02-21") && c.to.startsWith("1956-02-22.."), `${c.parent} ${c.from} ${c.to}`);
  }
});
test("no list gives a raion of the census to another region in 1956", () => {
  const census = read("census/1956.json"), region = new Map(census.claims.filter((c) => c.parent.startsWith("h:regiune-")).flatMap((c) => c.child.map((k) => [k, c.parent])));
  for (const c of file.claims) if (c.from <= "1956-01-10" && c.to > "1956-02-22" && c.parent.startsWith("h:regiune-")) for (const k of c.child) if (region.has(k)) assert.equal(c.parent, region.get(k), k);
});
test("no region before the law of 1950 or after that of 1968", () => {
  for (const day of ["1950-08-31", "1968-02-17"]) assert.equal(unitsOn(all, "siruta:114328", day).region, undefined, day);
});

test("no village has two regions or states only because one file gives the year and another the day: issues 7 and 8", () => {
  const files = JSON.parse(readFileSync(new URL("../site/data/index.json", import.meta.url), "utf8")).files.filter((f) => f.what === "units").map((f) => JSON.parse(readFileSync(new URL(`../site/data/${f.path}`, import.meta.url), "utf8")));
  const data = join(files, JSON.parse(readFileSync(new URL("../site/data/links.json", import.meta.url), "utf8")).same), level = new Map(data.entities.map((e) => [e.id, e.level])), by = new Map();
  for (const c of data.claims) { const l = level.get(c.parent); if (["region", "state", "district"].includes(l)) by.set(`${c.child} ${l}`, [...(by.get(`${c.child} ${l}`) ?? []), c]); }
  const only = (year, day) => /^\d{4}$/.test(year ?? "") && /^\d{4}-\d\d(-\d\d)?$/.test(day ?? "") && day.startsWith(year), found = [];
  for (const cs of by.values()) for (const a of cs) for (const b of cs) if (a.parent !== b.parent && (only(a.to, b.from) || only(b.from, a.to))) found.push(`${a.child}: ${a.parent} to ${a.to}, ${b.parent} from ${b.from}`);
  assert.deepEqual(found, []);
  const states = (id, day) => unitsOn(data, id, day).state.map((u) => u.id);
  assert.deepEqual(states("siruta:135155", "1989-02-01"), ["h:rsr"]); assert.deepEqual(states("siruta:135155", "1990-01-01"), ["h:romania"]);
  assert.ok(data.entities.filter((e) => e.level === "village" && e.id.startsWith("siruta:")).every((e) => (unitsOn(data, e.id, "1990-02-01").state ?? []).length <= 1));
  assert.deepEqual(unitsOn(data, "siruta:71135", "1952-03-01").region.map((u) => u.id), ["h:regiune-gorj"]);
});
