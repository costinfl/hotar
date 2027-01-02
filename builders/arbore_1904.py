"""Volost and județ of the villages of Bessarabia around 1902, from Zamfir Arbore's dictionary → site/data/arbore/1904.json.

Zamfir C. Arbore, *Dicționarul geografic al Basarabiei*, Bucharest 1904, has an article for each settlement: "Alceadar, sat, în jud. Orheiu,
volosti Răzîna". The method is in docs/sources-1812-1918.md. builders/tables/arbore_1904.csv has one row for each settlement:

- county: the județ (Russian uezd) as printed; volost: the volost, empty if the article names none or the județ is Izmail, which had communes;
- kind: sat, colonie, cătun, tîrg, oraș, suburbie, mănăstire; village: the head of the article, in today's letters; page: of the scan;
- today: the same place in the other files; match: how it was found: name; spelling; part (Prajila-de-Jos is in Popovca); nearest; by hand.
  divided: one village then, two today (Brînzeni, later Brînzenii Vechi and Brînzenii Noi): both ids, with | between them.
  Without `today`: several (which one is not clear); merged (a quarter of a town today: joined_1904.csv says of which one, with the source);
  deserted; left out (Radoe, which the dictionary names as a village that was gone by 1813); or empty: not found.

The articles are not dated. Their figures are of 1900-1902 and the book is of 1904, so every claim is "possible" for 1900-1904.
A place without `today` gets an id of its own and no point on the map."""
import csv, json
from collections import defaultdict
from common import ROOT, plain, slug, write

WHEN = {"from": "1900..1904", "to": "1900..1904", "src": ["arbore1904"]}
SOURCE = {
    "title": "Zamfir C. Arbore, Dicționarul geografic al Basarabiei, București, 1904",
    "url": "https://archive.org/details/dictionarul-geografic-al-basarabiei-1904", "credit": "Zamfir C. Arbore",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "The book is in the public domain. Only which settlement was in which volost and județ was read; places matched to today's by name and position.",
}
PROVINCE = "h:gubernia-basarabia"
IZMAIL = "This județ had no volosts: it kept the communes of the Romanian law."


def joined():
    """The places that are quarters of a town today, for links.json."""
    return [[r["id"], r["today"], r["source"]] for r in csv.DictReader(open(ROOT / "builders/tables/joined_1904.csv", encoding="utf-8"))]


def known(out):
    """The names of the places in the files that are already built."""
    names = defaultdict(set)
    for path in ("wikidata/today.json", "wikidata/abroad.json", "tablou/1931.json", "indicator/1941.json"):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]).replace("-", " ") for n in e["names"]}
    return names


def build(out):
    rows, names = list(csv.DictReader(open(ROOT / "builders/tables/arbore_1904.csv", encoding="utf-8"))), known(out)
    lost = [p for r in rows for p in filter(None, r["today"].split("|")) if p not in names]
    if lost: raise SystemExit(f"arbore_1904.csv: not in the other files: {lost}")
    later = {r["id"]: f"Later joined to {r['into']} ({r['source']})." for r in csv.DictReader(open(ROOT / "builders/tables/joined_1904.csv", encoding="utf-8"))}
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro"}], **more}); return id_

    unit(PROVINCE, "region", "gubernie", "Basarabia"); up["h:imperiul-rus", ""].add(PROVINCE)
    for r in rows:
        if r["today"]: here[r["today"]].append(r)
    for r in rows:
        county = unit(f"h:uezd-{slug(r['county'])}", "county", "uezd", r["county"]); up[PROVINCE, ""].add(county)
        parent = county
        if r["volost"]:
            parent = unit(f"h:volost-{slug(r['volost'])}-{slug(r['county'])}", "district", "volost", r["volost"]); up[county, ""].add(parent)
        name, place, note = r["village"], r["today"], IZMAIL if r["county"] == "Izmail" else ""
        if r["match"] == "divided":
            for p in place.split("|"):
                if plain(name).replace("-", " ") not in names[p]: entities.setdefault(p, {"id": p, "level": "village", "type": "sat", "names": []})["names"].append({"name": name, "lang": "ro"})
                up[parent, f"The dictionary has {name}, one village; later there were two."].add(p)
            continue
        if not place:
            place = base = f"h:sat-{slug(name)}-{parent[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
            unit(place, "village", "sat", name); note = " ".join(filter(None, [later.pop(place, ""), note]))
            if r["match"] == "left out": continue
        else:
            same = here[place]
            # the volost is told by another article of the same place
            if not r["volost"] and any(o["volost"] for o in same): continue
            if plain(name).replace("-", " ") not in names[place]:
                old = entities.setdefault(place, {"id": place, "level": "village", "type": "sat", "names": []})["names"]
                if name not in [n["name"] for n in old]: old.append({"name": name, "lang": "ro"})
            several = list(dict.fromkeys(o["village"] for o in same))
            if len(several) > 1: note = " ".join(filter(None, [f"The dictionary has {', '.join(several[:-1])} and {several[-1]}.", note]))
            elif r["match"] in ("part", "nearest"): note = " ".join(filter(None, [f"The dictionary has {name}.", note]))
        up[parent, note].add(place)
    if later: raise SystemExit(f"joined_1904.csv: not a place without a match: {list(later)}")
    claims = [{"child": sorted(kids), "parent": p, **WHEN, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / "arbore/1904.json", {"format": 1, "sources": {"arbore1904": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    print(f"Bessarabia 1904: {len(rows)} settlements, {sum(e['level'] == 'district' for e in entities.values())} volosts, {sum(not r['today'] for r in rows)} not found, {size/1e6:.1f} MB")
