"""Communes, towns and counties on 20 December 1968 and on 27 July 1981 → site/data/law/1968.json and law/1981.json.

Law 2/1968 lists every village under its commune or town and its county. It was published again, with the changes made until then,
on these two days. Both lists were read into builders/tables/law_1968.csv and law_1981.csv (the method is in
docs/sources-1940-today.md), one row for each village or part of a town:

- county, commune: the unit; kind: commune, suburban, town or municipality; of: the town of a suburban commune;
- village: in the spelling of the time (î); a letter misread in one edition is corrected from the other and from today's name;
- today: the same place in the other files; match: how it was found (name, other name, spelling, renamed, by hand, 1904, 1956).

A list speaks about its day. Where the list of 1981 has the place of 1968 in the same commune, or the commune in the same county, it was so all the time:
the decrees that changed the law in between are known, and none of them ends it. (One, 89/1980, was not found; what it changed differs between the two
lists.) After 1981 the same holds until 25 April 1989, when law 2/1989 merged communes for nine months; from then to today's register the site says
"possible". Where two lists differ, nothing is said after the first one's day, unless a decree gives the day: builders/tables/decrees.csv → law/decree-<number>-<year>.json has one row for each commune or town that a decree of the
Council of State renamed or gave to another county (its unit in the list of 1968, the unit in the list of 1981, and `called`, when its name
on the day of the decree was still another one). The old unit ends on that day and the new one begins.
builders/tables/decrees_abolished.csv has the villages that a decree abolished without joining them to another."""
import csv, re
from collections import Counter, defaultdict
from articles import key, renamed
from census_1956 import modern_names
from common import ROOT, letters, of_1904, slug, write
from datetime import date, timedelta
import laws_1981
from wikidata import id_of, today as register

LICENCE = {"licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
           "changes": "Only which village was in which commune, town and county was transcribed; misread letters corrected; places matched to today's by name and position."}
EDITIONS = {  # year: (first day, day after, title, address)
    "1968": ("1968-12-20", "1968-12-21", "Legea nr. 2/1968, Buletinul Oficial nr. 163-165 din 20 decembrie 1968", "https://www.ilegis.ro/oficiale/index/act/46045"),
    "1981": ("1981-07-27", "1981-07-28", "Legea nr. 2/1968, Buletinul Oficial nr. 54-55 din 27 iulie 1981", "https://lege5.ro/gratuit/g43tmnjv/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania"),
}
DECREES = {  # number: (title, address)
    "377/1970": ("Decretul Consiliului de Stat nr. 377/1970, Buletinul Oficial nr. 98 din 6 august 1970", "https://lege5.ro/Gratuit/gu4tgmzz/decretul-nr-377-1970-pentru-modificarea-anexei-la-legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania"),
    "132/1975": ("Decretul Consiliului de Stat nr. 132/1975, Buletinul Oficial nr. 118 din 11 noiembrie 1975", "https://lege5.ro/Gratuit/he2dsmjy/decretul-nr-132-1975-privind-atribuirea-denumirii-basarabi-comunei-murfatlar-din-judetul-constanta"),
    "310/1976": ("Decretul Consiliului de Stat nr. 310/1976, Buletinul Oficial nr. 81 din 9 septembrie 1976", "https://lege5.ro/Gratuit/he2tenzu/decretul-nr-310-1976-privind-atribuirea-numelui-emil-botnaras-ca-denumire-comunei-badauti-judetul-suceava-si-a-altor-strazi-din-municipiile-suceava-timisoara-si-bucuresti-liceului-pedagogic-din-munici"),
    "249/1970": ("Decretul Consiliului de Stat nr. 249/1970, Buletinul Oficial nr. 48 din 19 mai 1970", "https://lege5.ro/Gratuit/gu4temrr/decretul-nr-249-1970-privind-atribuirea-numelui-eftimie-murgu-comunei-rudaria-si-liceului-din-comuna-bozovici-judetul-caras-severin"),
    "197/1972": ("Decretul Consiliului de Stat nr. 197/1972, Buletinul Oficial nr. 59 din 23 mai 1972", "https://lege5.ro/Gratuit/gyydinrw/decretul-nr-197-1972-privind-atribuirea-denumirii-drobeta-turnu-severin-municipiului-turnu-severin"),
    "519/1973": ("Decretul Consiliului de Stat nr. 519/1973, Buletinul Oficial nr. 145 din 27 septembrie 1973", "https://lege5.ro/Gratuit/gm2dknjxgaza/decretul-nr-519-1973-privind-atribuirea-numelui-constantin-daicoviciu-comunei-cavaran-din-judetul-caras-severin"),
    "706/1973": ("Decretul Consiliului de Stat nr. 706/1973, Buletinul Oficial nr. 210 din 30 decembrie 1973", "https://lege5.ro/Gratuit/gm2dknrqha3q/decretul-nr-706-1973-pentru-modificarea-anexei-la-legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania"),
    "99/1974": ("Decretul Consiliului de Stat nr. 99/1974, Buletinul Oficial nr. 39 din 23 martie 1974", "https://lege5.ro/Gratuit/he2dmnrr/decretul-nr-99-1974-privind-atribuirea-numelui-dimitrie-cantemir-comunei-hurdugi-din-judetul-vaslui"),
    "233/1977": ("Decretul Consiliului de Stat nr. 233/1977, Buletinul Oficial, partea I, nr. 75 din 26 iulie 1977", "https://lege5.ro/Gratuit/he3danbr/legea-nr-48-1977-pentru-aprobarea-decretului-consiliului-de-stat-nr-233-1977-pentru-modificarea-anexei-la-legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romani"),
    "287/1977": ("Decretul Consiliului de Stat nr. 287/1977, as told by the newspaper Clopotul (Botoșani) nr. 4323/1977, p. 3; its day, 20 August 1977, from D. and E. Ghinea, Localitățile din România, Editura Enciclopedică 2000", "https://lege5.ro/Gratuit/he3danjs/legea-nr-58-1977-pentru-aprobarea-decretului-consiliului-de-stat-nr-287-1977-pentru-modificarea-anexei-la-legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romani"),
    "393/1977": ("Decretul Consiliului de Stat nr. 393/1977, Buletinul Oficial nr. 113 din 29 octombrie 1977", "https://lege5.ro/Gratuit/he2tqmju/decretul-nr-393-1977-pentru-modificarea-anexei-la-legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania"),
    "281/1979": ("Decretul Consiliului de Stat nr. 281/1979, Buletinul Oficial nr. 69 din 1 august 1979", "https://lege5.ro/Gratuit/he3dmojq/decretul-nr-281-1979-pentru-organizarea-ca-municipii-a-oraselor-resedinta-de-judet"),
    "282/1979": ("Decretul Consiliului de Stat nr. 282/1979, Buletinul Oficial nr. 69 din 1 august 1979", "https://lege5.ro/Gratuit/he3dmojr/decretul-nr-282-1979-privind-organizarea-ca-municipiu-a-orasului-fagaras-din-judetul-brasov"),
    "60/1981": ("Decretul Consiliului de Stat nr. 60/1981, Buletinul Oficial nr. 16 din 24 martie 1981", "https://lege5.ro/Gratuit/g44dmojs/decretul-nr-60-1981-privind-schimbarea-denumirii-unei-comune-din-judetul-calarasi"),
    "194/1974": ("Decretul Consiliului de Stat nr. 194/1974, Buletinul Oficial nr. 125 din 18 octombrie 1974", "https://lege5.ro/Gratuit/he2dmmjt/decretul-nr-194-1974-privind-atribuirea-denumirii-cluj-napoca-municipiului-cluj"),
    "15/1981": ("Decretul Consiliului de Stat nr. 15/1981, Buletinul Oficial nr. 3 din 23 ianuarie 1981", "https://lege5.ro/Gratuit/g44dmojz/decretul-nr-15-1981-privind-unele-masuri-pentru-imbunatatirea-organizarii-administrative-a-teritoriului-republicii-socialiste-romania"),
}
CAPITAL, SECTOR = "Municipiul București", "Sectorul agricol Ilfov"
COUNTIES = {CAPITAL: ("h:municipiul-bucuresti-suburban", "municipiu", "București"), SECTOR: ("h:sectorul-agricol-ilfov", "sector", "Ilfov")}
TYPES = {"commune": "comună", "suburban": "comună", "town": "oraș", "municipality": "municipiu"}
STATE = "h:rsr"
# Another commune of the same name and county had this id first (in 1931; Grădiștea in the list of 1968): this one's id ends in the year of its first list.
REUSED = {f"h:comuna-{c}": "1968" for c in ("baneasa-judet-ilfov", "campani-judet-bihor", "cornesti-judet-cluj", "daesti-judet-valcea", "galgau-judet-salaj",
          "grecesti-judet-dolj", "gruiu-judet-ilfov", "liteni-judet-suceava", "racovita-judet-valcea", "sanmartin-judet-cluj", "stoenesti-judet-ilfov", "titesti-judet-arges")}
REUSED["h:comuna-gradistea-judet-ialomita"] = "1981"
# Where Wikidata's register differs from the law as it is in force (10 October 2026): Bădărăi has a second commune there, Marsilieni has none.
WRONG, CORRECT = {("siruta:38919", "siruta:95943")}, {("siruta:92827", "siruta:92783")}
NEXT = {"1968": "The list of 27 July 1981 has the same, and no known decree changed it in between.", "1981": "No act changed it before law 2/1989, and it is the same today; changes after 25 April 1989 are not known."}


def read(year, items, old):
    """The units of one list, and who is in which: {(child, parent, note)}. Also which of its communes are communes today."""
    rows = list(csv.DictReader(open(ROOT / f"builders/tables/law_{year}.csv", encoding="utf-8")))
    today = {id_of(q, it): it for q, it in items.items()}
    modern = modern_names(items)
    entities, up, same, units = {}, {}, {}, {}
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
            base = f"h:{slug(kind)}-{slug(modern(r['commune']))}-{where}"
            commune = unit(f"{base}-{REUSED[base]}" if REUSED.get(base, "9999") <= year else base, "commune", kind, modern(r["commune"]), **more)
            up[commune, county] = f"Suburban commune of {modern(r['of'])}." if r["of"] else ""
        else:
            commune = base = unit("h:municipiul-bucuresti", "commune", "municipiu", "București", skips=["district", "county"]); up[commune, STATE] = ""
        units[r["county"], r["commune"]] = commune
        if not place: place = unit(f"h:sat-{slug(name)}-{base[2:]}", "village", "sat", name)
        elif place in today:
            it = today[place]
            if renamed(name, re.sub(r", .*", "", it["label"])): unit(place, "village", "sat", name)
            if key(name) == key(it["label"]) == key(r["commune"]):
                for p in it["parents"]:
                    if p in items and items[p]["level"] == "commune" and key(items[p]["label"]) == key(name) and kind == ("comună" if "Q659103" in items[p]["classes"] else "municipiu" if "Q640364" in items[p]["classes"] else "oraș"): same[commune] = id_of(p, items[p])
        elif place.startswith("h:") or letters(name) not in old[place]: unit(place, "village", "sat", name)
        up[place, commune] = "The list has it in two communes." if twice[place] > several[place, r["county"], r["commune"]] else ""
    return entities, up, same, units


def now(items):
    """Who is in which commune and county today, as pairs."""
    from wikidata import counties
    county, pairs = counties(), set()
    for q, it in items.items():
        for p in it["parents"]:
            if it["level"] == "village" and p in items and items[p]["level"] == "commune":
                pairs |= {(id_of(q, it), id_of(p, items[p])), (id_of(p, items[p]), f"h:judet-{slug(county[items[p]['county']])}")}
    return (pairs | {("siruta:179132", "h:municipiul-bucuresti")} | CORRECT) - WRONG


def decrees(out, lists):
    """Writes one file for each decree; returns {(child, parent): (day, decree)} for the claims of 1968 that a decree ended.

    The rows are read in the order of their days, so a unit that one decree made can be ended by the next one."""
    (first, up, _, units), (entities, later, _, new_units) = lists["1968"], lists["1981"]
    table = lambda name: list(csv.DictReader(open(ROOT / f"builders/tables/{name}.csv", encoding="utf-8")))
    since = {pair: None for pair in up}                 # what is in force, and the claim that says so (None: the list of 1968)
    files, ended, twins, today = defaultdict(lambda: ({}, [])), {}, {}, None
    kids = lambda who, unit: {k for k, p in who if p == unit}
    named = lambda e, src: {**e, "names": [{**n, "src": [src]} for n in e["names"]]}
    changes = [(r["date"], "unit", r) for r in table("decrees")] + [(r["date"], "abolished", r) for r in table("decrees_abolished")]
    gone = {r["village"]: r["date"] for _, kind, r in changes if kind == "abolished"}

    def end(pair, day, number):
        claim = since.pop(pair)
        if claim is None: ended[pair] = (day, number)
        else: claim["until"] = (day, number)

    for day, kind, r in sorted(changes, key=lambda c: c[0]):
        if day != today: today, before_it, units = day, units, dict(units)         # two Grădiștea changed county on one day: names are those before it
        number, src = r["decree"], "decree" + r["decree"].replace("/", "_")
        new, claims = files[number]
        def say(child, parent, **more):
            claims.append({"child": child, "parent": parent, "from": day, **more, "until": None})
            since[child, parent] = claims[-1]
        old = before_it[r["county"], r["commune"]] if r["commune"] else None
        if kind == "unit" and old in twins:                # for two months, Călărași had two communes Nicolae Bălcescu
            old = next(u for u in twins[old] if kids(since, u) & kids(later, new_units[r["new_county"], r["new_commune"]]))
        if kind == "abolished":                         # it was there until that day; the decree names its commune or town
            village, before = r["village"], (date.fromisoformat(day) - timedelta(1)).isoformat()
            if (village, old) not in since: raise SystemExit(f"decree {number}: {village} is not in {r['commune']}")
            end((village, old), day, number)
            claims.append({"child": village, "parent": old, "from": before, "fromAttested": True, "to": day})
            for i in (village, old):
                if i in first or i in entities: new.setdefault(i, named(first.get(i) or entities[i], src))
            continue
        unit, listed = new_units[r["new_county"], r["new_commune"]], None
        villages = kids(since, old) & (kids(later, unit) | {v for v in gone if gone[v] > day}) if old else kids(later, unit)
        if not villages: raise SystemExit(f"decree {number}: no village of {r['commune']} is in {r['new_commune']}")
        county = next(p for k, p in later if k == unit and p != STATE)
        if r["called"]: listed, unit = unit, f"{unit}-{slug(r['called'])}"
        place = r["new_county"], r["called"] or r["new_commune"]
        if r["called"] or units.get(place, unit) not in (unit, before_it.get(place)): twins[units.get(place)] = twins[unit] = {unit, units.get(place, unit)}
        units[place] = unit
        name = {"names": [{"name": r["called"], "lang": "ro", "src": [src]}]} if r["called"] else {}
        new[unit] = {**named(entities[listed or unit], src), "id": unit, **name}
        new[county] = named(entities[county], src)
        if old == unit:                                 # the same commune, now suburban to a town
            end((unit, county), day, number)
            say(unit, county, note=later[unit, county])
            continue
        if old:
            above = next(p for k, p in since if k == old and p != STATE)
            for pair in {(v, old) for v in villages} | {(old, above)}: end(pair, day, number)
            if (above, STATE) not in later and (above, STATE) in since: end((above, STATE), day, number)
        attested = {} if old else {"fromAttested": True}          # without its unit before, only that it was so on the day
        for v in sorted(villages): say(v, unit, **attested)
        if (unit, county) in since: continue            # villages joined a commune that was there already
        say(unit, county, **attested)
        if not any(c["child"] == county for c in claims): claims.append({"child": county, "parent": STATE, "from": day, **({} if (county, STATE) not in up else {"fromAttested": True}), "until": None})

    def lasts(c):
        """How long a claim of a decree is known to hold: until the next decree, until the list of 1981, or only on its day."""
        if "to" in c: return {"to": c["to"]}
        if c["until"]: return {"to": c["until"][0], "note": f"{c.get('note', '')} Changed by decree {c['until'][1]}.".strip()}
        if (c["child"], c["parent"]) in later: return {"to": EDITIONS["1981"][0], "toAttested": True, "note": f"{c.get('note', '')} {NEXT['1968']}".strip()}
        return {"to": (date.fromisoformat(c["from"]) + timedelta(1)).isoformat(), "toAttested": True}

    for number, (new, claims) in files.items():
        src, groups = "decree" + number.replace("/", "_"), defaultdict(list)
        for c in claims: groups[c["parent"], c["from"], c.get("fromAttested", False), tuple(sorted(lasts(c).items()))].append(c["child"])
        claims = [{"child": sorted(set(children)), "parent": p, "from": day, **({"fromAttested": True} if attested else {}), **dict(until), "src": [src]} for (p, day, attested, until), children in groups.items()]
        source = {src: {"title": DECREES[number][0], "url": DECREES[number][1], **LICENCE}}
        write(out / f"law/decree-{number.replace('/', '-')}.json", {"format": 1, "sources": source}, entities=[new[i] for i in sorted(new)], claims=claims)
        print(f"decree {number}: {sum(e['level'] == 'commune' for e in new.values())} communes and towns")
    return ended


def build(out, items, settlements):
    """Returns the links of its communes to today's, for links.json."""
    old = of_1904(settlements)
    lists = {y: read(y, items, old) for y in EDITIONS}
    entities, up, same, units = lists["1981"]
    after = {"1968": (up.keys(), EDITIONS["1981"][0]), "1981": (now(items), register()["from"])}
    links, ended = set(), {"1968": {pair: (day, f"decree {number}") for pair, (day, number) in decrees(out, lists).items()}}
    alike = laws_1981.alike(items, entities, up, after["1981"][0])
    for year in EDITIONS: lists[year][2].update({u: t for u, t in alike.items() if u in lists[year][0]})
    ended["1981"] = laws_1981.build(out, items, entities, up, units, same, after["1981"][0], COUNTIES, STATE, register()["from"], LICENCE)
    for year, (entities, up, same, _) in lists.items():
        day, end, title, url = EDITIONS[year]
        later, until = after[year]
        as_later = lambda u: same.get(u, u) if year == "1981" else u
        groups = defaultdict(list)
        for (child, parent), note in up.items(): groups[parent, note, ended[year].get((child, parent)) or (as_later(child), as_later(parent)) in later].append(child)
        def ends(lasts, parent):
            """The end of a claim, and what the note says about it."""
            if not lasts: return {"to": end, "toAttested": True}, ""
            if parent == STATE and lasts is not True and lasts[0] > laws_1981.STATE_END: return {"to": laws_1981.STATE_END}, "The end is that of the state."
            if lasts is not True: return {"to": laws_1981.ending(lasts[0])}, laws_1981.changed(lasts)
            return ({"to": until, "toAttested": True} if year == "1968" else {"to": f"{laws_1981.MERGED}..{until}"}), NEXT[year]
        claims = [{"child": sorted(kids), "parent": p, "from": day, "fromAttested": True, **ends(lasts, p)[0], "src": ["law" + year],
                   **({"note": n} if (n := " ".join(x for x in (note, ends(lasts, p)[1]) if x)) else {})} for (p, note, lasts), kids in sorted(groups.items(), key=str)]
        size = write(out / f"law/{year}.json", {"format": 1, "sources": {"law" + year: {"title": title, "url": url, **LICENCE}}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
        links |= {(t, u) for u, t in same.items()}
        kinds = Counter(e["type"] for e in entities.values() if e["level"] == "commune")
        places = [k for k, p in up if entities.get(p, {}).get("level") == "commune"]
        print(f"law {year}: {len(places)} places, {dict(kinds)}, {len(same)} are the same today, {sum((as_later(k), as_later(p)) in later for k, p in up if entities[p]['level'] == 'commune')} places in the same commune on the next date, {size/1e6:.1f} MB")
    return [[t, u, "name and seat"] for t, u in sorted(links)]
