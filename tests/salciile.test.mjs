// Sălciile (Prahova) through its documented history. "?" after a unit: possible, not certain.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unitsOn, check, changeRange, holds } from "../site/resolve.js";

const data = JSON.parse(readFileSync(new URL("fixtures/salciile.json", import.meta.url), "utf8"));
const at = (day) => Object.fromEntries(Object.entries(unitsOn(data, "siruta:135155", day))
  .map(([level, units]) => [level, units.map((u) => u.id.replace(/^h:/, "") + (u.certain ? "" : "?"))]));

test("the fixture is sound", () => assert.deepEqual(check(data), []));

const CASES = {
  "1780-06-01": { county: ["judet-ialomita?", "judet-sacuieni?"], state: ["tara-romaneasca?"] },
  "1828-06-01": { district: ["plasa-jilava-ialomita"], county: ["judet-ialomita"], state: ["tara-romaneasca"] },
  "1844-06-01": { district: ["plasa-campu-ialomita?", "plasa-cricov-prahova?"], county: ["judet-ialomita?", "judet-prahova?"], state: ["tara-romaneasca?"] },
  // the source does not say which plasă Adâncata was in: a gap, not a guess
  "1875-06-01": { commune: ["comuna-adancata"], county: ["judet-prahova"], state: ["principatele-unite"] },
  "1892-10-31": { commune: ["siruta:135146"], district: ["plasa-podgoria-cricov"], county: ["judet-prahova"], state: ["regatul-romaniei"] },
  "1892-11-01": { commune: ["siruta:135146"], district: ["plasa-campu-prahova"], county: ["judet-prahova"], state: ["regatul-romaniei"] },
  // the dictionary of 1898-1902 is a second witness, and disagrees
  "1900-06-01": { commune: ["siruta:135146"], district: ["plasa-podgoria-cricov", "plasa-campu-prahova?"], county: ["judet-prahova"], state: ["regatul-romaniei"] },
  "1909-06-01": { commune: ["siruta:135146"], district: ["plasa-fulga-prahova"], county: ["judet-prahova"], state: ["regatul-romaniei"] },
  "1930-06-01": { commune: ["comuna-ciorani?", "siruta:135146?"], district: ["plasa-draganesti-prahova"], county: ["judet-prahova"], state: ["regatul-romaniei"] },
  // the sources disagree on the first raion: both are shown
  "1951-06-01": { commune: ["siruta:135146"], district: ["raion-urlati", "raion-cricov?"], region: ["regiune-prahova"], state: ["rpr"] },
  "1960-06-01": { commune: ["siruta:135146"], district: ["raion-mizil", "raion-cricov?"], region: ["regiune-ploiesti"], state: ["rpr"] },
  "2026-12-26": { commune: ["siruta:135146"], county: ["judet-prahova"], state: ["romania"] },
};
for (const [day, expected] of Object.entries(CASES)) test(`Sălciile on ${day}`, () => assert.deepEqual(at(day), expected));

test("dates", () => {
  assert.deepEqual(changeRange("1882"), ["1882-01-01", "1882-12-31"]);
  assert.deepEqual(changeRange("1968-02"), ["1968-02-01", "1968-02-29"]);
  assert.deepEqual(changeRange("1844~"), ["1842-01-01", "1846-12-31"]);
  assert.deepEqual(changeRange("1778..1800"), ["1778-01-01", "1800-12-31"]);
  for (const bad of ["1882-13", "1900-02-29", "82", "1800..1778", "1844-05~"]) assert.throws(() => changeRange(bad), bad);
});

test("the day of a change belongs to the new unit only", () => {
  assert.equal(holds({ to: "1892-11-01" }, "1892-11-01"), null);
  assert.equal(holds({ from: "1892-11-01" }, "1892-11-01"), "certain");
});

test("check finds bad data", () => {
  const bad = structuredClone(data);
  bad.claims.push({ child: "h:judet-prahova", parent: "siruta:135146", src: [] }, { child: "siruta:135155", parent: "h:romania", from: "1990", to: "1980", src: ["nobody"] });
  const problems = check(bad).join("\n");
  for (const p of [/not at a higher level/, /no source/, /unknown source nobody/, /ends before/]) assert.match(problems, p);
});
