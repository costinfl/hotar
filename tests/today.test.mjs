// Today's borders, drawn on every date.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const text = (path) => readFileSync(new URL(`../site/${path}`, import.meta.url), "utf8"), read = (path) => JSON.parse(text(`data/${path}`));
const around = read("ohm/borders-today.json"), beyond = read("base/today.json"), lines = [...around.lines, ...beyond.lines];
/** Is a line of this kind within `d` degrees of the point? */
const near = (kind, [y, x], d = 0.1) => lines.some((l) => l.kind === kind && l.line.some(([a, b], i) => {
  const [p, q] = l.line[i + 1] ?? [a, b], n = (p - a) ** 2 + (q - b) ** 2, k = n ? Math.max(0, Math.min(1, ((y - a) * (p - a) + (x - b) * (q - b)) / n)) : 0;
  return Math.hypot(a + k * (p - a) - y, b + k * (q - b) - x) < d;
}));

test("Romania's border with each of its five neighbours", () => {
  for (const [with_, at] of Object.entries({ Hungary: [46.6, 21.3], Serbia: [44.68, 21.5], Bulgaria: [43.75, 24.5], Moldova: [47.2, 27.8], Ukraine: [47.95, 24.6] })) assert.ok(near("border", at, 0.2), with_);
});
test("Crimea is in Ukraine, Transnistria in Moldova: no border there", () => {
  assert.ok(!near("border", [46.15, 33.7], 0.5), "Perekop"); assert.ok(near("coast", [44.42, 33.75], 0.2), "the south coast of Crimea is Ukraine's");
  assert.ok(!near("border", [47.0, 29.2], 0.12), "the Dniester"); assert.ok(near("border", [46.85, 29.95], 0.2), "the border is east of Tiraspol");
});
test("Kosovo: a line of its own kind, and nothing else is disputed", () => {
  assert.ok(near("disputed", [43.15, 20.8], 0.25));
  for (const l of lines) if (l.kind === "disputed") for (const [y, x] of l.line) assert.ok(y > 42 && y < 43.4 && x > 19.9 && x < 22, `${y}, ${x}`);
});
test("no border at sea, and every state has a name in each language of the page", () => {
  assert.ok(!near("border", [44.5, 30], 0.6)); assert.ok(!near("border", [45.25, 30.2], 0.3), "Snake Island");
  assert.equal(beyond.labels.length, 6);
  for (const l of beyond.labels) assert.deepEqual(["ro", "hu", "de", "en", "tr", "crh", "rmy", "he"].filter((x) => !l.names.some((n) => n.lang === x)), [], l.names[0].name);
});
test("the borders of today do not depend on the date", () => {
  assert.ok(lines.every((l) => !l.from && !l.to));
  const draw = text("app.js").match(/function drawBorders\(\) \{[^]*?\n\}/)[0];
  assert.match(draw, /solid\("border"\)/); assert.doesNotMatch(draw.split('solid("border")')[0], /holds|return/);
});
