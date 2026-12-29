// 1950-1968 from ro.wikipedia: what an article states, what it leaves open, and how it stands beside the census.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, join } from "../site/resolve.js";

const read = (path) => JSON.parse(readFileSync(new URL(`../site/data/${path}`, import.meta.url), "utf8"));
const index = read("index.json"), file = read("rowiki/1950.json");
const all = join(index.files.filter((f) => f.what === "units").map((f) => read(f.path)), read("links.json").same);
const byId = new Map(all.entities.map((e) => [e.id, e]));
const rows = file.claims.map((c) => ({ ...c, title: /„(.*?)”/.exec(c.note)[1] }));

test("Lapoș: „raionul Mizil al regiunii Buzău și apoi, din 1952, al regiunii Ploiești”", () => {
  const mine = rows.filter((c) => c.title === "Comuna Lapoș, Prahova").map((c) => [c.parent, c.from, c.to]).sort();
  assert.deepEqual(mine, [["h:raion-mizil", "1950-09", "1952-09..1968-02-17"], ["h:regiune-buzau", "1950-09", "1952-09"], ["h:regiune-ploiesti", "1952-09", "1952-09..1968-02-17"]]);
  const id = rows.find((c) => c.title === "Comuna Lapoș, Prahova").child[0];
  const on = (day) => unitsOn(all, id, day);
  assert.ok(on("1951-07-01").region[0].certain && on("1951-07-01").district[0].certain);
  assert.equal(on("1951-07-01").region[0].id, "h:regiune-buzau");
  const later = on("1962-07-01").region.find((u) => u.id === "h:regiune-ploiesti");
  assert.equal(later.certain, false, "the article gives no end, so later years are only possible");
  assert.equal(on("1969-01-01").region, undefined);
});

test("every claim names its article and revision, and stays between 1950 and 1968", () => {
  for (const c of file.claims) {
    assert.match(c.note, /^Article „.+”, revision \d+\.$/);
    assert.ok(c.from >= "1950" && c.to <= "1968-02-17" && c.to.slice(0, 7) >= c.from.slice(0, 7), c.note);
    for (const k of c.child) assert.equal(byId.get(all.alias.get(k) ?? k)?.level, "village", k);
  }
});

test("regions only in the years in which they existed", () => {
  const years = { prahova: [1950, 1952], buzau: [1950, 1952], dolj: [1950, 1952], gorj: [1950, 1952], ialomita: [1950, 1952], putna: [1950, 1952], teleorman: [1950, 1952], valcea: [1950, 1952],
    barlad: [1950, 1956], pitesti: [1952, 1960], craiova: [1952, 1960], ploiesti: [1952, 1968], oltenia: [1960, 1968], dobrogea: [1960, 1968], banat: [1960, 1968], brasov: [1960, 1968] };
  let seen = 0;
  for (const c of file.claims) {
    const y = years[c.parent.replace("h:regiune-", "")], from = +c.from.slice(0, 4), last = +c.to.split("..").at(-1).slice(0, 4);
    if (y) { seen++; assert.ok(from >= y[0] && last <= y[1], `${c.parent} ${c.from} ${c.to} ${c.note}`); }
    if (c.parent === "h:regiune-arges") assert.ok(last <= 1952 || from >= 1960, `${c.from} ${c.to} ${c.note}`);     // in between it was regiunea Pitești
  }
  assert.ok(seen > 1000);
});

test("the census stays certain on its day where an article names another raion", () => {
  const census = new Map(read("census/1956.json").claims.flatMap((c) => c.child.map((k) => [k, c.parent])));
  let same = 0, other = 0;
  for (const c of rows) if (c.parent.startsWith("h:raion")) for (const k of c.child) {
    const raion = census.get(census.get(k));
    if (!raion?.startsWith("h:raion")) continue;
    const now = unitsOn(all, k, "1956-02-21").district;
    assert.ok(now.find((u) => u.id === raion).certain);
    if (now.some((u) => u.src.includes("rowiki1950"))) now.some((u) => u.id === raion && u.src.includes("rowiki1950")) ? same++ : other++;
  }
  assert.ok(same > 2.5 * other, `${same} the same, ${other} another`);
});
