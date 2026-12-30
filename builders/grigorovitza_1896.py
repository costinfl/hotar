"""Communes of Bukovina about 1896 → site/data/grigorovitza/1896.json.

Em. Grigorovitza's dictionary describes each place of Bukovina: whether it is a commune, a small town, or a hamlet of a commune, and its
district. Read from the scan (the method is in docs/sources-1896.md) into builders/tables/grigorovitza_1896.csv:

- commune as printed, in today's letters; kind: rural, town (tîrg), city (oraș); district: today's Romanian name of the district's seat;
- village: empty for the village that gives the commune its name; else a hamlet that the book puts under it;
- today: the same place in the other files; match: name; by hand; part (the book has two communes there); hamlet.

A commune without `today` gets a village of its own and no point on the map. Villages for which the book names no commune are left out."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, plain, slug, write

# The livestock count of 1896 is the book's latest date; 31 December stands for it. Its nine districts existed from October 1893 to September 1903.
UNIT = {"from": "1893-10-01..1896-12-31", "to": "1897-01-01..1903-09-30", "src": ["grigorovitza1908"]}
VILLAGE = {**UNIT, "to": "1897-01-01..1918-10-31"}
SOURCE = {
    "title": "Em. Grigorovitza, Dicționarul geografic al Bucovinei, București 1908",
    "url": "https://archive.org/details/dictionarul-geografic-al-bucovinei-grigorovitza-emanuil-bucuresti-1908", "credit": "Emanuil Grigorovitza",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which place was a commune, of which kind and in which district, and which hamlets it had, was read; places matched to today's by name and position. 31 December 1896 stands for the book, whose latest count is of 1896.",
}
BEZIRK = {"Cernăuți": "czernowitz-umgebung", "Câmpulung": "kimpolung", "Cozmeni": "kotzmann", "Gura Humorului": "gurahumora", "Rădăuți": "radautz",
          "Siret": "sereth", "Storojineț": "storoschinetz", "Suceava": "suczawa", "Vijnița": "wysznitz"}
LANDS = ("h:bucovina", "h:austro-ungaria")
CITY = "h:stadt-czernowitz"      # Cernăuți, already in HistoGIS
ACROSS = {"siruta:38198", "siruta:146334", "katottg:UA73060090060029768"}      # Cândești, Mitocu Dragomirnei, Onut: villages cut by the border, whose point the maps have on its other side
KIND = {"rural": "comună rurală", "town": "târg", "city": "oraș"}


def build(out):
    rows = list(csv.DictReader(open(ROOT / "builders/tables/grigorovitza_1896.csv", encoding="utf-8")))
    names = defaultdict(set)
    for path in ("rohgis/1904.json", "wikidata/today.json", "wikidata/abroad.json", "tablou/1931.json"):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]) for n in e["names"] if n["lang"] == "ro"}
    lost = [r["today"] for r in rows if r["today"] and r["today"] not in names]
    if lost: raise SystemExit(f"grigorovitza_1896.csv: not in the other files: {lost}")
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def village(name, place, parent, note):
        if not place:
            place = f"h:sat-{slug(name)}-{parent[2:]}"
            entities[place] = {"id": place, "level": "village", "type": "sat", "names": [{"name": name, "lang": "ro"}]}
        elif plain(name) not in names[place]:
            old = entities.setdefault(place, {"id": place, "level": "village", "type": "sat", "names": []})["names"]
            if name not in [n["name"] for n in old]: old.append({"name": name, "lang": "ro"})
        up[parent, note, True].add(place)

    for r in rows:
        if r["today"]: here[r["today"]].append(r["village"] or r["commune"])
    for r in rows:
        if not r["village"]:      # the rows of its hamlets follow
            district = BEZIRK[r["district"]] if r["district"] else ""
            commune = f"h:gemeinde-{slug(r['commune'])}-{district}" if district else CITY
            if commune in entities: raise SystemExit(f"grigorovitza_1896.csv: twice: {commune}")
            if district:
                entities[commune] = {"id": commune, "level": "commune", "type": KIND[r["kind"]], "names": [{"name": r["commune"], "lang": "ro"}]}
                up[f"h:bezirk-{district}", "", False].add(commune)
        several = here[r["today"]] if r["today"] else []
        village(r["village"] or r["commune"], r["today"], commune, f"Part of it: the book lists {' and '.join(several)}." if len(several) > 1 else "")
    for place in {k for (_, _, low), kids in up.items() if low for k in kids if k.startswith("h:")}:      # no point, so no drawn border says it
        for land in LANDS: up[land, "", True].add(place)
    for place in ACROSS:
        for land in LANDS: up[land, "The book has it in Bukovina; the border passed by the village.", True].add(place)
    claims = [{"child": sorted(kids), "parent": p, **(VILLAGE if low else UNIT), **({"note": note} if note else {})} for (p, note, low), kids in up.items()]
    size = write(out / "grigorovitza/1896.json", {"format": 1, "sources": {"grigorovitza1908": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    kinds = Counter(e["type"] for e in entities.values() if e["level"] == "commune")
    print(f"communes of Bukovina 1896: {dict(kinds)}, {sum(bool(r['village']) for r in rows)} hamlets, {sum(not r['today'] for r in rows)} not found, {size/1e6:.1f} MB")
