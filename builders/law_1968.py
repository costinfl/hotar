"""Communes, towns and counties on 20 December 1968 and on 27 July 1981 → site/data/law/1968.json and law/1981.json.

Law 2/1968 lists every village under its commune or town and its county. It was published again, with the changes made until then,
on these two days. Both lists were read into builders/tables/law_1968.csv and law_1981.csv (the method is in
docs/sources-1940-today.md), one row for each village or part of a town:

- county, commune: the unit; kind: commune, suburban, town or municipality; of: the town of a suburban commune;
- village: in the spelling of the time (î); a letter misread in one edition is corrected from the other and from today's name;
- today: the same place in the other files; match: how it was found (name, other name, spelling, renamed, by hand, 1904, 1956).

A list speaks about its day. Where the next list (for 1981: today's register) has the place in the same commune, or the commune in the same
county, the claim ends at an unknown moment before that list, so the site says "possible" in between. Where they differ, nothing is said."""
import csv, re
from collections import Counter, defaultdict
from articles import key
from census_1956 import modern_names
from common import ROOT, slug, write
from wikidata import id_of, today as register

LICENCE = {"licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
           "changes": "Only which village was in which commune, town and county was transcribed; misread letters corrected; places matched to today's by name and position."}
EDITIONS = {  # year: (first day, day after, title, address)
    "1968": ("1968-12-20", "1968-12-21", "Legea nr. 2/1968, Buletinul Oficial nr. 163-165 din 20 decembrie 1968", "https://www.ilegis.ro/oficiale/index/act/46045"),
    "1981": ("1981-07-27", "1981-07-28", "Legea nr. 2/1968, Buletinul Oficial nr. 54-55 din 27 iulie 1981", "https://lege5.ro/gratuit/g43tmnjv/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania"),
}
CAPITAL, SECTOR = "Municipiul București", "Sectorul agricol Ilfov"
COUNTIES = {CAPITAL: ("h:municipiul-bucuresti-suburban", "municipiu", "București"), SECTOR: ("h:sectorul-agricol-ilfov", "sector", "Ilfov")}
TYPES = {"commune": "comună", "suburban": "comună", "town": "oraș", "municipality": "municipiu"}
STATE = "h:rsr"
NEXT = {"1968": "The list of 27 July 1981 has the same; changes in between are not known.", "1981": "It is the same today; changes in between are not known."}


def read(year, items):
    """The units of one list, and who is in which: {(child, parent, note)}. Also which of its communes are communes today."""
    rows = list(csv.DictReader(open(ROOT / f"builders/tables/law_{year}.csv", encoding="utf-8")))
    today = {id_of(q, it): it for q, it in items.items()}
    modern = modern_names(items)
    entities, up, same = {}, {}, {}
    def unit(id_, level, kind, name, **more):
        if entities.setdefault(id_, e := {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro", "src": ["law" + year]}], **more}) != e: raise SystemExit(f"{year}: two units have one id: {id_}")
        return id_

    unit(STATE, "state", "republică", "Republica Socialistă România")
    several = Counter((r["today"], r["county"], r["commune"]) for r in rows if r["today"])
    twice = Counter(r["today"] for r in rows if r["today"])
    for r in rows:
        kind, name, place, more = TYPES[r["kind"]], r["village"], r["today"], {"skips": ["district"]}
        if r["county"]:
            id_, type_, label = COUNTIES.get(r["county"]) or ("h:judet-" + slug(r["county"]), "județ", r["county"])
            county = unit(id_, "county", type_, label); where = "judet-" + slug(r["county"]) if id_.startswith("h:judet-") else id_[2:]
            up[county, STATE] = ""
            commune = unit(f"h:{slug(kind)}-{slug(modern(r['commune']))}-{where}", "commune", kind, modern(r["commune"]), **more)
            up[commune, county] = f"Suburban commune of {modern(r['of'])}." if r["of"] else ""
        else:
            commune = unit("h:municipiul-bucuresti", "commune", "municipiu", "București", skips=["district", "county"]); up[commune, STATE] = ""
        if not place: place = unit(f"h:sat-{slug(name)}-{commune[2:]}", "village", "sat", name)
        elif place in today:
            it = today[place]
            if key(name) != key(re.sub(r", .*", "", it["label"])): unit(place, "village", "sat", name)
            if key(name) == key(it["label"]) == key(r["commune"]):
                for p in it["parents"]:
                    if p in items and items[p]["level"] == "commune" and key(items[p]["label"]) == key(name) and kind == ("comună" if "Q659103" in items[p]["classes"] else "municipiu" if "Q640364" in items[p]["classes"] else "oraș"): same[commune] = id_of(p, items[p])
        elif place.startswith("h:"): unit(place, "village", "sat", name)
        up[place, commune] = "The list has it in two communes." if twice[place] > several[place, r["county"], r["commune"]] else ""
    return entities, up, same


def now(items):
    """Who is in which commune and county today, as pairs."""
    from wikidata import counties
    county, pairs = counties(), set()
    for q, it in items.items():
        for p in it["parents"]:
            if it["level"] == "village" and p in items and items[p]["level"] == "commune":
                pairs |= {(id_of(q, it), id_of(p, items[p])), (id_of(p, items[p]), f"h:judet-{slug(county[items[p]['county']])}")}
    return pairs | {("siruta:179132", "h:municipiul-bucuresti")}


def build(out, items):
    """Returns the links of its communes to today's, for links.json."""
    lists = {y: read(y, items) for y in EDITIONS}
    after = {"1968": (lists["1981"][1].keys(), EDITIONS["1981"][0]), "1981": (now(items), register()["from"])}
    links = set()
    for year, (entities, up, same) in lists.items():
        day, end, title, url = EDITIONS[year]
        later, until = after[year]
        as_later = lambda u: same.get(u, u) if year == "1981" else u
        groups = defaultdict(list)
        for (child, parent), note in up.items(): groups[parent, note, (as_later(child), as_later(parent)) in later].append(child)
        claims = [{"child": sorted(kids), "parent": p, "from": day, "to": f"{end}..{until}" if lasts else end, "fromAttested": True, **({} if lasts else {"toAttested": True}), "src": ["law" + year],
                   **({"note": n} if (n := " ".join(x for x in (note, NEXT[year] if lasts else "") if x)) else {})} for (p, note, lasts), kids in sorted(groups.items())]
        size = write(out / f"law/{year}.json", {"format": 1, "sources": {"law" + year: {"title": title, "url": url, **LICENCE}}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
        links |= {(t, u) for u, t in same.items()}
        kinds = Counter(e["type"] for e in entities.values() if e["level"] == "commune")
        places = [k for k, p in up if entities.get(p, {}).get("level") == "commune"]
        print(f"law {year}: {len(places)} places, {dict(kinds)}, {len(same)} are the same today, {sum((as_later(k), as_later(p)) in later for k, p in up if entities[p]['level'] == 'commune')} places in the same commune on the next date, {size/1e6:.1f} MB")
    return [[t, u, "name and seat"] for t, u in sorted(links)]
