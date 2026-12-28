"""Which settlement of 1904 is which village today → site/data/links.json.

"same" needs the name: a village next to it with another name may be the old one renamed, the one that absorbed it, or
only a neighbour, so it is listed under "near" and shown as not confirmed. builders/tables/links.csv overrides both.

"joined": a place that is part of another one today, with the source that says so. builders/tables/quarters.csv has the old villages that
are quarters of a town or were merged into another village, tablou_1931.py adds those of 1931."""
import csv
from collections import Counter, defaultdict
from articles import close, key
from common import ROOT, km, write
from wikidata import id_of


def former():
    """Ids that were published once and are no longer in the data, for readers that kept them: tables/moved.csv. Its lines stay for good.
    "moved": the same place under a new id. "absorbed": a village that is only a part of the place with the new id
    (merged into it, or one half of it: reason "part")."""
    rows = list(csv.DictReader(open(ROOT / "builders/tables/moved.csv", encoding="utf-8")))
    return {name: [[r["old"], r["new"], r["reason"]] for r in rows if r["kind"] == kind] for name, kind in (("moved", "same"), ("absorbed", "absorbed"))}


def build(out, settlements, items, more, joined):
    grid = defaultdict(list)
    cell = lambda p, dy=0, dx=0: (int(p[0] * 10) + dy, int(p[1] * 10) + dx)
    today = {}
    for q, it in items.items():
        if it["level"] != "village" or not it["coords"]: continue
        today[q] = {"at": sorted(it["coords"])[0], "label": key(it["label"]), "keys": {key(n) for l in ("ro", "en") for n in it["names"].get(l, [])} | {key(it["label"])}}
        grid[cell(today[q]["at"])].append(q)
    around = {r["id"]: sorted((km(r["coord"], today[q]["at"]), q) for dy in (-1, 0, 1) for dx in (-1, 0, 1) for q in grid[cell(r["coord"], dy, dx)]) for r in settlements if r["coord"]}
    fixed = {r["rohgis"]: r for r in csv.DictReader(open(ROOT / "builders/tables/links.csv", encoding="utf-8"))}
    ids = {id_of(q, it): q for q, it in items.items()}
    same = {f["rohgis"]: (ids[f["today"]], f["reason"]) for f in fixed.values() if f["today"] in ids and f["rohgis"] in around}
    keys = {r["id"]: {key(n) for n in [r["nume"], *r["nume_alt"].split(",")] if n.strip()} for r in settlements}
    # the main name first and near, then other names and larger distances, then spelling; each village is used once
    steps = [("name", 2, lambda ks, t: t["label"] in ks), ("name", 5, lambda ks, t: t["label"] in ks), ("other name", 3, lambda ks, t: ks & t["keys"]),
             ("spelling", 2, lambda ks, t: any(close(a, b) for a in ks for b in t["keys"]))]
    for how, reach, fits in steps:
        used = {q for q, _ in same.values()}
        options = {r: [(d, q) for d, q in found if d <= reach and q not in used and fits(keys[r], today[q])] for r, found in around.items() if r not in same and r not in fixed}
        best = {r: o[0] for r, o in options.items() if o}
        closest = {}
        for r, (d, q) in best.items():
            if q not in closest or d < closest[q][0]: closest[q] = (d, r)
        same.update({r: (q, how) for q, (d, r) in closest.items()})
    quarters = list(csv.DictReader(open(ROOT / "builders/tables/quarters.csv", encoding="utf-8")))
    wrong = [q["rohgis"] for q in quarters if q["rohgis"] in same or q["rohgis"] not in keys or q["today"] not in ids or key(q["name"]) not in keys[q["rohgis"]]]
    if wrong: raise SystemExit(f"quarters.csv: not an old place without a match, or not into a place of today: {wrong}")
    joined = [[q["rohgis"], q["today"], q["source"]] for q in quarters] + joined; apart = {j[0] for j in joined}
    near = {r: found[0] for r, found in around.items() if r not in same and r not in fixed and r not in apart and found and found[0][0] <= 1.5}
    pairs = [[id_of(q, items[q]), r, how] for r, (q, how) in sorted(same.items())] + [[f["today"], f["rohgis"], f["reason"]] for f in fixed.values() if f["rohgis"] not in around] + more
    size = write(out / "links.json", {"format": 1}, same=pairs, near=[[r, id_of(q, items[q]), round(d, 1)] for r, (d, q) in sorted(near.items())], joined=joined, **former())
    print(f"links: {len(settlements)} settlements: {dict(Counter(how for _, how in same.values()))}, near another village {len(near)}, none {len(settlements) - len(same) - len(near)}, {size/1e6:.1f} MB")
    return same
