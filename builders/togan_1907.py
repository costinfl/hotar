"""Communes of Transylvania, Banat, Crișana and Maramureș about 1907 → site/data/togan/1907.json.

S. Moldovan and N. Togan list the places of Hungary with Romanian inhabitants: whether each is a commune (small, large, a town) or a hamlet of
one, with its district and county. Read from the scan (the method is in docs/sources-1907.md) into builders/tables/togan_1907.csv:

- page of the edition of 1919; commune as printed; hu, de: its name in those languages, where the printed one is a name we know;
- kind: small, large, town, municipality (a town with municipal rights);
- county, district, town: the unit's name in Varga's lists of 1900 and 1910, so that the ids are the same; empty where the book gives none;
- village: empty for the village that gives the commune its name; else a hamlet that the book puts under it;
- today: the same place in the other files; match: name; by hand; part (now in or with a larger place); hamlet; abroad (not in today's Romania).

A commune without `today` gets a village of its own and no point on the map. Such places, and those that joined a town since, get their state here."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, plain, slug, write

# The gazetteer of 1907 that the authors used gives no day: 31 December stands for the year. Before it their census of 1900, after it the next lists.
UNIT = {"from": "1901-01-01..1907-12-31", "to": "1908-01-01..1910-12-30", "src": ["togan1909"]}
VILLAGE = {**UNIT, "to": "1908-01-01..1918-11-30"}
SOURCE = {
    "title": "Silvestru Moldovan, Nicolae Togan, Dicționarul numirilor de localități cu poporațiune română din Transilvania, Banat, Crișana și Maramurăș, 2nd ed., Sibiu 1919 (first ed. 1909)",
    "url": "https://dspace.bcucluj.ro/handle/123456789/87344", "credit": "Silvestru Moldovan, Nicolae Togan",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which place was a commune, of which kind, district and county, was read; places matched to today's by name and position. Names of districts and counties as in Varga's lists. 31 December 1907 stands for the gazetteer of 1907 that the authors used.",
}
LANDS = ("h:regatul-ungariei", "h:austro-ungaria")
KIND = {"small": "comună mică", "large": "comună mare", "town": "oraș", "municipality": "municipiu"}


def build(out):
    rows = list(csv.DictReader(open(ROOT / "builders/tables/togan_1907.csv", encoding="utf-8")))
    names = defaultdict(set)
    for path in ("rohgis/1904.json", "wikidata/today.json", "wikidata/abroad.json", "tablou/1931.json", "census/1956.json", "rowiki/1950.json"):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]) for n in e["names"] if n["lang"] == "ro"}
    lost = [r["today"] for r in rows if r["today"] and r["today"] not in names]
    if lost: raise SystemExit(f"togan_1907.csv: not in the other files: {lost}")
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def unit(id_, level, kind, called, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": lang} for lang, n in called if n], **more}); return id_
    def village(name, place, parent, note=""):
        if not place: place = unit(f"h:sat-{slug(name)}-{parent[2:]}", "village", "sat", [("ro", name)])
        elif plain(name) not in names[place]:
            old = entities[unit(place, "village", "sat", [])]["names"]
            if name not in [n["name"] for n in old]: old.append({"name": name, "lang": "ro"})
        up[parent, note, True].add(place)

    for r in rows:
        if r["today"]: here[r["today"]].append(r["village"] or r["commune"])
    twice = Counter((r["commune"], r["county"]) for r in rows if not r["village"])
    for r in rows:
        if not r["village"]:      # the rows of its hamlets follow
            county = unit(f"h:varmegye-{slug(r['county'])}", "county", "vármegye", [("hu", r["county"] + " vármegye")], full=True)
            parent = unit(f"h:jaras-{slug(r['district'])}-{slug(r['county'])}", "district", "járás", [("hu", r["district"] + " járás")], full=True) if r["district"] else county
            if parent != county: up[county, "", False].add(parent)
            called = [("ro", r["commune"]), ("hu", r["hu"]), ("de", r["de"])]
            if r["town"]: commune = unit(f"h:varos-{slug(r['town'])}-{slug(r['county'])}", "commune", "oraș", [("hu", r["town"]), called[0], called[2]], skips=["district"])
            else:
                commune = base = f"h:kozseg-{slug(r['commune'])}-" + (f"{slug(r['district'])}-" if twice[r["commune"], r["county"]] > 1 and r["district"] else "") + slug(r["county"]); n = 1
                while commune in entities: n += 1; commune = f"{base}-{n}"
                unit(commune, "commune", KIND[r["kind"]], called)
            municipal = "A town with municipal rights (törvényhatósági jogú város): inside the county, but not under it." if r["kind"] == "municipality" else ""
            up[parent, municipal, False].add(commune)
        several = list(dict.fromkeys(here[r["today"]])) if r["today"] else []
        name = r["village"] or r["commune"]
        note = f"Part of it: the book lists {', '.join(several[:-1])} and {several[-1]}." if len(several) > 1 else f"Part of it: the book lists {name} {len(here[r['today']])} times." if len(here[r["today"]]) > 1 else f"The book lists {name}." if r["match"] == "part" else ""
        village(name, r["today"], commune, note)
    for place in {k for (_, _, low), kids in up.items() if low for k in kids if k.startswith("h:")}:      # no point, so no drawn border says it
        for land in LANDS: up[land, "", True].add(place)
    claims = [{"child": sorted(kids), "parent": p, **(VILLAGE if low else UNIT), **({"note": note} if note else {})} for (p, note, low), kids in up.items()]
    size = write(out / "togan/1907.json", {"format": 1, "sources": {"togan1909": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    kinds = Counter(e["type"] for e in entities.values() if e["level"] == "commune")
    print(f"communes 1907: {dict(kinds)}, {sum(bool(r['village']) for r in rows)} hamlets, {sum(not r['match'] for r in rows)} not found, {size/1e6:.1f} MB")
