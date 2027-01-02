"""Ținut and ocol of the villages of Bessarabia in 1817, from the census → site/data/trudy/1817.json; and the ținuturi of 1812-1818 → site/data/tyragetia/1812.json.

I. N. Halippa published the census of 1817 village by village, by ținut and ocol (*Труды Бессарабской губернской ученой архивной комиссии* III, Chișinău 1907).
D. Poștarencu (*Tyragetia* III, 2009) gives the ținuturi of 1812 and the days on which they changed. The method is in docs/sources-1812-1918.md.
builders/tables/census_1817.csv has one row for each name, in the order of the book:

- tinut, ocol: ocol is empty for the towns that the book lists apart; no: the number in the ocol;
- kind: т town, с village, б village of Bulgarians (listed apart in the ocol of Bugeac), х farm, л people, estate or part of a village, м monastery, п post station;
- name, other: as printed, in today's Russian letters; other: the name in brackets;
- today: the same place in the other files; match: name; spelling; by hand; divided (as in places_1859.py); left out (no settlement today); or empty: not found.

The dates of the sources are Julian; here they are Gregorian (12 days later)."""
import csv, json
from collections import defaultdict
from common import ROOT, plain, slug, write
from places_1859 import LATIN, known

CENSUS = {
    "title": "И. Н. Халиппа, Роспись землевладения и сословного строя населения Бессарабии по данным переписи 1817 года, Труды Бессарабской губернской ученой архивной комиссии III, Кишинев, 1907",
    "url": "https://archive.org/details/trudy04unkngoog", "credit": "И. Н. Халиппа, 1907",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "The book is in the public domain. Only which settlement was in which ținut and ocol was read; places matched to today's by name and position.",
}
DATES = {
    "title": "Dinu Poștarencu, Organizarea administrativ-teritorială a Basarabiei în perioada țaristă, Tyragetia III [XVIII], nr. 2, 2009, p. 203–212",
    "url": "https://ibn.idsi.md/sites/default/files/imag_file/Organizarea%20administrativ%20teritoriala%20a%20Basarabiei%20in%20perioada%20tarista.pdf", "credit": "Dinu Poștarencu, 2009",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only facts were taken: the counties and the days of the changes. The licence is that of our list, not of the author's work. The villages of each county follow from the census of 1817, the map of 1829, the survey of 1827 and the list of 1859.",
}
YEAR = {"from": "1817-01-01", "to": "1818-01-01", "fromAttested": True, "toAttested": True, "src": ["halippa1907"]}
PROVINCE = "h:oblast-basarabia"
RUSSIAN = {"Hotin": "Хотинский", "Soroca": "Сорокский", "Iași": "Ясский", "Orheiu": "Оргеевский", "Bender": "Бендерский", "Codru": "Кодрский", "Ismail": "Измаильский", "Greceni": "Греченский"}
TAKEN, ORDER, END = "1812-07-05", "1816-08-05", "1818-05-11..1818-11-11"       # treaty; order of 24 July 1816; law of 29 April 1818, carried out by 30 October
BEFORE = {("Codru", "Hotărniceni"): "Hotărniceni", ("Ismail", "Cahul"): "Tomarova", ("Ismail", "Prut"): "Tomarova", ("Ismail", "Chilia"): "Bender", ("Ismail", "Ismail"): None}


def build(out):
    rows, names = list(csv.DictReader(open(ROOT / "builders/tables/census_1817.csv", encoding="utf-8"))), known(out)
    earlier = json.loads((out / "spiski/1859.json").read_text(encoding="utf-8"))["entities"]
    for e in earlier:
        if e["level"] == "village": names[e["id"]] |= {plain(n["name"]).replace("-", " ") for n in e["names"]}
    lost = [p for r in rows for p in filter(None, r["today"].split("|")) if p not in names]
    if lost: raise SystemExit(f"census_1817.csv: not in the other files: {lost}")
    entities, up, here, home = {}, defaultdict(set), defaultdict(list), {}
    def unit(id_, level, kind, *name):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": l} for n, l in name]}); return id_
    tinut = lambda name: unit(f"h:tinut-{slug(name)}", "county", "ținut", (name, "ro"), *([(f"{RUSSIAN[name]} цынут", "ru")] if name in RUSSIAN else []))

    province = {"id": PROVINCE, "level": "region", "type": "oblast", "names": [{"name": "regiunea Basarabia", "lang": "ro"}, {"name": "Бессарабская область", "lang": "ru"}]}
    entities[PROVINCE] = province; up["h:imperiul-rus", ""].add(PROVINCE)
    for r in rows:
        for p in filter(None, r["today"].split("|")): here[p].append(r)
    for r in rows:
        if r["match"] == "left out": continue
        county = parent = tinut(r["tinut"])
        up[PROVINCE, ""].add(county)
        if r["ocol"]:
            parent = unit(f"h:ocol-{slug(r['ocol'])}-{slug(r['tinut'])}", "district", "ocol", (r["ocol"], "ro")); up[county, ""].add(parent)
        place, note = r["today"], ""
        if r["match"] == "divided":
            for p in place.split("|"):
                if plain(r["name"]).replace("-", " ") not in names[p]: entities.setdefault(p, {"id": p, "level": "village", "type": "sat", "names": []})["names"].append({"name": r["name"], "lang": "ru"})
                up[parent, f"The census has {r['name']}, one village; later there were two."].add(p); home[p] = (r["tinut"], r["ocol"])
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
            if len(set(several)) > 1: note = f"The census has {', '.join(several[:-1])} and {several[-1]}."
        up[parent, note].add(place); home[place] = (r["tinut"], r["ocol"])
    claims = [{"child": sorted(kids), "parent": p, **YEAR, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / "trudy/1817.json", {"format": 1, "sources": {"halippa1907": CENSUS}}, entities=[entities[i] for i in sorted(entities)], claims=claims)

    units, src = [province], {"src": ["postarencu2009"]}
    def county(name): units.append({"id": f"h:tinut-{slug(name)}", "level": "county", "type": "ținut", "names": [{"name": name, "lang": "ro"}]}); return units[-1]["id"]
    ids = {n: county(n) for n in [*RUSSIAN, "Hotărniceni", "Tomarova"]}
    claims = [{"child": [PROVINCE], "parent": "h:imperiul-rus", "from": TAKEN, "to": "1818-11-11", "toAttested": True, **src}]
    group = lambda names_, **when: claims.append({"child": sorted(ids[n] for n in names_), "parent": PROVINCE, **when, **src})
    group(["Hotin", "Iași", "Orheiu", "Bender"], **{"from": TAKEN, "to": "1818-11-11", "toAttested": True, "note": "Its territory was another one from 1818."})
    group(["Ismail"], **{"from": ORDER, "to": "1818-11-11", "toAttested": True, "note": "It was called Tomarova until 1816. Its territory was another one from 1818."})
    group(["Soroca", "Codru", "Greceni"], **{"from": TAKEN, "to": END})
    group(["Hotărniceni"], **{"from": TAKEN, "to": ORDER, "note": "United with Codru."})
    group(["Tomarova"], **{"from": TAKEN, "to": ORDER, "note": "It got the part of Bender beyond Trajan's wall and was renamed Ismail."})
    spans = defaultdict(set)
    for place, (name, ocol) in home.items():
        was = BEFORE.get((name, ocol), name)
        if was == name: spans[name, f"{TAKEN}..{ORDER}", END, "In this ținut in the census of 1817; no change is known since 1812, but the source has no list of villages."].add(place); continue
        spans[name, ORDER, END, "In this ținut in the census of 1817; no change is known between the order of 1816 and the law of 1818."].add(place)
        if was: spans[was, f"{TAKEN}..{ORDER}", ORDER, f"Its ocol in the census of 1817 was {ocol}, which had been part of this ținut; the source has no list of villages."].add(place)
    claims += [{"child": sorted(kids), "parent": ids[p], "from": a, "to": b, **src, "note": note} for (p, a, b, note), kids in spans.items()]
    size += write(out / "tyragetia/1812.json", {"format": 1, "sources": {"postarencu2009": DATES}}, entities=units, claims=claims)
    print(f"Bessarabia 1812-1818: {len(rows)} names, {len(home)} places, {sum(e['level'] == 'district' for e in entities.values())} ocoale, {sum(not r['match'] for r in rows)} not found, {size/1e6:.1f} MB")
