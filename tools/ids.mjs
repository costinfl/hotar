// Is every id that was ever published still in the data, or in `moved` or `absorbed` of links.json? Run it before a merge into main:
//   node tools/ids.mjs [ref]      compares the data in the working tree with those of the ref (origin/main)
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
const ref = process.argv[2] ?? "origin/main", root = new URL("../", import.meta.url);
const now = (path) => JSON.parse(readFileSync(new URL(path, root), "utf8"));
const then = (path) => JSON.parse(execFileSync("git", ["show", `${ref}:${path}`], { cwd: root, maxBuffer: 1 << 28 }));
const ids = (read) => new Set(read("site/data/index.json").files.filter((f) => f.what === "units").flatMap((f) => read(`site/data/${f.path}`).entities.map((e) => e.id)));
const links = now("site/data/links.json"), present = ids(now), former = new Set([...links.moved, ...links.absorbed].map(([old]) => old)), before = then("site/data/links.json");
const lost = [...ids(then)].filter((id) => !present.has(id) && !former.has(id)), dropped = [...(before.moved ?? []), ...(before.absorbed ?? [])].filter(([old]) => !former.has(old));
console.log(`${ref}: ${lost.length} ids lost, ${dropped.length} former ids dropped`, lost.slice(0, 20), dropped.slice(0, 20));
process.exit(lost.length || dropped.length ? 1 : 0);
