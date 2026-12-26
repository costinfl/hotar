"""Raions and regions 1950-1968 from articles of ro.wikipedia (CC BY-SA) → site/data/rowiki/1950.json.

builders/tables/rowiki_1950.csv has what each article states about its commune (made by tools/rowiki_1950.py; rows can be
corrected by hand). An article gives the year of a change and rarely an end: then `to` is a period, "1952..1968", and the unit is
only possible after the last year the article speaks about.

An article says "the commune". Its villages are taken from the two lists that are known, the census of 1956 and today:
- "one" commune: today's villages of the commune that were also in one commune with its seat in 1956;
- "several" communes ("cele două comune…"), which today are one: all of today's villages."""
import csv
from collections import Counter, defaultdict
from census_1956 import modern_names
from common import ROOT, slug, write
from wikidata import id_of

SOURCE = {
    "title": "Wikipedia în limba română, articolele comunelor", "url": "https://ro.wikipedia.org/", "credit": "autorii Wikipediei",
    "licence": "CC BY-SA 4.0", "licence_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "changes": "Only the raion, the region and the years were taken from each article. „după 1952”, „după 1956”, „după 1960” are read as the reforms of those years. A region is left out in years in which it did not exist.",
}
SPECIAL = {"București (oraș)": ("h:oras-bucuresti-republican", "oraș", "București")}


def build(out, items):
    today = {id_of(q, it): q for q, it in items.items()}
    villages = defaultdict(list)
    for q, it in items.items():
        if it["level"] == "village":
            for p in it["parents"]: villages[p].append(q)
    then = {r["today"]: (r["raion"], r["commune"]) for r in csv.DictReader(open(ROOT / "builders/tables/census_1956.csv", encoding="utf-8")) if r["today"]}
    modern = modern_names(items)
    entities, claims, left, count = {}, defaultdict(set), [], Counter()
    for r in csv.DictReader(open(ROOT / "builders/tables/rowiki_1950.csv", encoding="utf-8")):
        commune = items[today[r["commune"]]]
        mine = villages[today[r["commune"]]]
        seat = next((v for v in mine if items[v]["label"] == commune["label"]), None)
        children = {id_of(v, items[v]) for v in mine}
        if r["communes"] == "one":
            place = then.get(id_of(seat, items[seat])) if seat else None
            if not place and len(all_in := {then[c] for c in children if c in then}) == 1: place = all_in.pop()     # no village has the commune's name, but all were in one commune
            if not place: left.append(r["article"]); continue
            children = {c for c in children if then.get(c) == place}
        name = r["unit"]
        if "Autonom" in name and "Mureș" not in name: id_, kind, names = "h:regiune-autonoma-maghiara", "regiune", [{"name": "Regiunea Autonomă Maghiară", "lang": "ro"}, {"name": "Magyar Autonóm Tartomány", "lang": "hu"}]
        elif name in SPECIAL: id_, kind, names = SPECIAL[name][0], SPECIAL[name][1], [{"name": SPECIAL[name][2], "lang": "ro"}]
        else:
            name = modern(name); kind = "raion" if r["kind"] == "raion" else "regiune"
            id_, names = f"h:{kind}-{slug(name)}", [{"name": name, "lang": "ro"}]
        entities[id_] = {"id": id_, "level": "district" if kind == "raion" else "region", "type": kind, "names": names, **({"full": True} if "Autonom" in names[0]["name"] else {})}
        claims[id_, r["from"], r["to"], f"Article „{r['article']}”, revision {r['revision']}."] |= children
        count[r["kind"]] += 1
    rows = [{"child": sorted(kids), "parent": p, "from": a, "to": b, "src": ["rowiki1950"], "note": note} for (p, a, b, note), kids in sorted(claims.items())]
    regions = sorted(e["id"] for e in entities.values() if e["level"] == "region")
    size = write(out / "rowiki/1950.json", {"format": 1, "sources": {"rowiki1950": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=rows)
    print(f"ro.wikipedia 1950-1968: {len({r['note'] for r in rows})} articles, {len({k for c in rows for k in c['child']})} villages, {len(entities) - len(regions)} raions, {len(regions)} regions; "
          f"left out, the commune's seat is not in the census: {len(set(left))} {sorted(set(left))[:5]}, {size/1e6:.1f} MB")
