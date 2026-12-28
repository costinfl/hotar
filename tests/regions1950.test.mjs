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
