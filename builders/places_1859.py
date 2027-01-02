"""Uezd and police section of the settlements of Bessarabia in 1859, from the official list → site/data/spiski/1859.json.

*Списки населенных мест Российской империи: Бессарабская область*, St Petersburg 1861, "by information of 1859", has 1,298 numbered settlements by
uezd and police section (участок). The method is in docs/sources-1812-1918.md. builders/tables/places_1859.csv has one row for each number:

- uezd: Iași is the one with its seat in Bălți, called Bălți later; section: the number of the police section, empty for the seven towns;
- no: the number in the list; kind: as printed (г town, посад, м market town, с, сл, д villages, кол colony, х farm, ст station, мон monastery ...);
- name, other: the name and the names in brackets, in today's Russian letters, with the corrections that the book has at its end;
- today: the same place in the other files; match: name; spelling; other name; part (with others one place today); by hand;
  divided (one village then, two today: both ids, with | between them).
  Without `today`: left out (a station, farm, monastery, estate that is no settlement today), or empty: not found.

The year is given, not the day, so the claims hold for 1859 and say nothing about the years around it."""
import csv, json
from collections import defaultdict
from common import ROOT, plain, slug, write

YEAR = {"from": "1859-01-01", "to": "1860-01-01", "fromAttested": True, "toAttested": True, "src": ["spiski1859"]}
SOURCE = {
    "title": "Списки населенных мест Российской империи: Бессарабская область, Санкт-Петербург, 1861",
    "url": "https://archive.org/details/spiskinaselennyhmestrossijskojimperiis70", "credit": "Центральный статистический комитет, 1861",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "The book is in the public domain. Only which settlement was in which uezd and police section was read; places matched to today's by name and position.",
}
PROVINCE = "h:oblast-basarabia"
IASI = "Its seat was Bălți, by which the uezd was called later. The town of Iași was in Moldavia."
UEZD = {"Chișinău": "Кишиневский", "Acherman": "Аккерманский", "Bender": "Бендерский", "Orheiu": "Оргеевский", "Soroca": "Сорокский", "Hotin": "Хотинский", "Iași": "Ясский"}
LATIN = dict(zip("абвгдежзийклмнопрстуфхцчшщъыьэюя", "a b v g d e j z i i c l m n o p r s t u f h t c s s _ i _ e iu ia".replace("_", "").split(" ")))


def known(out):
    """The names of the places in the files that are already built."""
    names = defaultdict(set)
    for path in ("wikidata/today.json", "wikidata/abroad.json", "tablou/1931.json", "indicator/1941.json", "arbore/1904.json"):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]).replace("-", " ") for n in e["names"]}
    return names


def build(out):
    rows, names = list(csv.DictReader(open(ROOT / "builders/tables/places_1859.csv", encoding="utf-8"))), known(out)
    lost = [p for r in rows for p in filter(None, r["today"].split("|")) if p not in names]
    if lost: raise SystemExit(f"places_1859.csv: not in the other files: {lost}")
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def unit(id_, level, kind, *name):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": l} for n, l in name]}); return id_

    unit(PROVINCE, "region", "oblast", ("regiunea Basarabia", "ro"), ("Бессарабская область", "ru")); up["h:imperiul-rus", ""].add(PROVINCE)
    for r in rows:
        for p in filter(None, r["today"].split("|")): here[p].append(r)
    for r in rows:
        if r["match"] == "left out": continue
        county = unit(f"h:uezd-{slug(r['uezd'])}", "county", "uezd", (r["uezd"], "ro"), (f"{UEZD[r['uezd']]} уезд", "ru"))
        up[PROVINCE, IASI if r["uezd"] == "Iași" else ""].add(county)
        parent = county
        if r["section"]:
            parent = unit(f"h:uciastoc-{r['section']}-{slug(r['uezd'])}", "district", "uciastoc", (f"{r['uezd']} {r['section']}", "ro"), (f"{r['section']}-й участок, {UEZD[r['uezd']]} уезд", "ru"))
            up[county, ""].add(parent)
        place, note = r["today"], ""
        if r["match"] == "divided":
            for p in place.split("|"):
                if plain(r["name"]).replace("-", " ") not in names[p]: entities.setdefault(p, {"id": p, "level": "village", "type": "sat", "names": []})["names"].append({"name": r["name"], "lang": "ru"})
                up[parent, f"The list has {r['name']}, one village; later there were two."].add(p)
            continue
        if not place:
            base = place = f"h:sat-{slug(''.join(LATIN.get(c, c) for c in r['name'].lower()))}-{county[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
            unit(place, "village", "sat", (r["name"], "ru"))
        else:
            if plain(r["name"]).replace("-", " ") not in names[place]:
                old = entities.setdefault(place, {"id": place, "level": "village", "type": "sat", "names": []})["names"]
                if r["name"] not in [n["name"] for n in old]: old.append({"name": r["name"], "lang": "ru"})
            several = [o["name"] for o in here[place]]
            if len(set(several)) > 1: note = f"The list has {', '.join(several[:-1])} and {several[-1]}."
        up[parent, note].add(place)
    claims = [{"child": sorted(kids), "parent": p, **YEAR, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / "spiski/1859.json", {"format": 1, "sources": {"spiski1859": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    print(f"Bessarabia 1859: {len(rows)} settlements, {sum(e['level'] == 'district' for e in entities.values())} police sections, {sum(not r['match'] for r in rows)} not found, {size/1e6:.1f} MB")
