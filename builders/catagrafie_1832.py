"""Ocoale and ținuturi of Moldavia in 1832 → site/data/istrati/1832.json.

The fiscal census that the Treasury of Moldavia began in 1831 and checked in 1832 lists the villages of the 16 ținuturi by ocol. Which village
was in which ocol was read from the scan of the edition of 2009 (the method is in docs/sources-1832.md) into builders/tables/catagrafie_1832.csv:

- tinut, ocol: ocol is empty for the towns, which the book lists apart, and for Herța, which had no ocoale; no: the row in the ocol;
- place: as printed; a row with two villages (Dolhasca și Buda) is two rows with one number;
- today: the same place in the other files; match: as in catagrafie_1831.py.

The ids of the ținuturi end in -moldova: Bessarabia, which was Russian by then, had a ținut of Iași too, and 1938 one of Suceava.
There were no communes before 1864, so none is given. A place without `today` gets an id of its own and no point on the map."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, plain, slug, write

DAY = {"from": "1832-01-01", "to": "1833-01-01", "fromAttested": True, "toAttested": True, "src": ["catagrafie1832"]}     # the year is known, not the day
SOURCE = {
    "title": "Catagrafia fiscală a Moldovei din anul 1831, ed. Corneliu Istrati, Iași, Editura Universității „Alexandru Ioan Cuza”, 2009",
    "url": "https://archive.org/details/istrati-corneliu-catagrafia-fiscala-a-moldovei-din-anul-1820_202602", "credit": "Corneliu Istrati",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which village was in which ocol and ținut was read; places matched to today's by name and position.",
}
STATE = "h:tara-moldovei"


def build(out, year=1832, folder="istrati", day=DAY, source=SOURCE, others=()):
    """Also for the census of 1820: catagrafie_1820.py. `others`: files whose places without a point the list has too."""
    rows = list(csv.DictReader(open(ROOT / f"builders/tables/catagrafie_{year}.csv", encoding="utf-8")))
    names = defaultdict(set)
    for path in ("rohgis/1904.json", "wikidata/today.json", "wikidata/abroad.json", *others):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]) for n in e["names"] if n["lang"] == "ro"}
    lost = [r["today"] for r in rows if r["today"] and r["today"] not in names]
    if lost: raise SystemExit(f"catagrafie_{year}.csv: not in the other files: {lost}")
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def unit(id_, level, kind, *called):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": "ro"} for n in called]}); return id_

    unit(STATE, "state", "principat", "Moldova")
    for r in rows:
        if r["today"]: here[r["today"]].append(r["place"])
    for r in rows:
        parent = county = unit(f"h:tinut-{slug(r['tinut'])}-moldova", "county", "ținut", r["tinut"]); up[STATE, ""].add(county)
        if r["ocol"]: parent = unit(f"h:ocol-{slug(r['ocol'])}-{county[8:]}", "district", "ocol", r["ocol"]); up[county, ""].add(parent)
        name, place, note = r["place"], r["today"], ""
        if not place:
            place = base = f"h:sat-{slug(name)}-{parent[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
            unit(place, "village", "sat" if r["ocol"] or r["tinut"] == "Herța" else "târg", name)
        else:
            several = list(dict.fromkeys(here[place]))
            if plain(name) not in names[place]:
                old = entities[unit(place, "village", "sat")]["names"]
                if name not in [n["name"] for n in old]: old.append({"name": name, "lang": "ro"})
            if len(several) > 1: note = f"Part of it: the census lists {', '.join(several[:-1])} and {several[-1]}."
            elif len(here[place]) > 1: note = f"Part of it: the census lists {name} {len(here[place])} times."
            elif r["match"] in ("part", "longer name", "without its kind", "other name"): note = f"The census lists {name}."
            elif r["match"] == "dictionary": note = f"The census lists {name}: another name of it, or of a part of it, by a dictionary of 1898–1902."
            elif r["match"] == "nearest": note = "Matched by name; another place of this name is not much farther away."
        up[parent, note].add(place)
    claims = [{"child": sorted(kids), "parent": p, **day, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / f"{folder}/{year}.json", {"format": 1, "sources": {day["src"][0]: source}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    kinds = Counter(e["type"] for e in entities.values() if e["level"] != "village")
    print(f"census {year}: {len(rows)} places, {dict(kinds)}, {sum(not r['today'] for r in rows)} not found, {size/1e6:.1f} MB")
