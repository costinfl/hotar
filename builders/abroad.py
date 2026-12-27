"""Today's villages of Moldova, Ukraine and Bulgaria that were in Romania in 1930, with the units above them (Wikidata, CC0).

The official codes give the units, because "located in" is often missing or out of date in Wikidata:
- CUATM (Moldova) 1718001: 17 raion, 17180 commune, 01 village; 00 is the commune's seat.
- KATOTTH (Ukraine) UA73 06 011 001 01 …: oblast, raion, hromada, village.
- EKATTE (Bulgaria) has no units in it, so there the municipality comes from "located in"."""
import re
from collections import Counter, defaultdict
from common import sparql

BULGARIA = {"Q2012423": "Силистра", "Q907395": "Добрич", "Q183487": "Варна"}
# The county of Durostor also held four villages that are in the province of Razgrad now, by EKATTE.
RAZGRAD, RAZGRAD_VILLAGES = {"Q2790675": "Разград"}, ("38296", "49518", "61875", "72337")
OBLASTS = {"73": ("h:oblast-cernauti", "Чернівецька область", "Regiunea Cernăuți"), "51": ("h:oblast-odesa", "Одеська область", "Regiunea Odesa")}
# Moldova: the first two digits that are not a raion
SPECIAL = {"01": ("district", "municipiu", "Chișinău"), "03": ("district", "municipiu", "Bălți"), "05": ("district", "municipiu", "Bender"),
           "96": ("region", "UTA", "Găgăuzia"), "98": ("region", "UTA", "Stânga Nistrului")}
STATES = {
    "h:moldova": {"ro": "Republica Moldova", "ru": "Республика Молдова", "gag": "Moldova Respublikası", "en": "Moldova", "de": "Moldau", "hu": "Moldova", "tr": "Moldova", "crh": "Moldova", "he": "מולדובה", "rmy": "Moldova"},
    "h:ucraina": {"uk": "Україна", "ro": "Ucraina", "en": "Ukraine", "de": "Ukraine", "hu": "Ukrajna", "tr": "Ukrayna", "crh": "Ukraina", "he": "אוקראינה", "rmy": "Ukraina"},
    "h:bulgaria": {"bg": "България", "ro": "Bulgaria", "en": "Bulgaria", "de": "Bulgarien", "hu": "Bulgária", "tr": "Bulgaristan", "crh": "Bulgaristan", "he": "בולגריה", "rmy": "Bulgariya"},
}
last = lambda url: url.rsplit("/", 1)[-1]


def query(name, scope, languages):
    langs = ",".join(f'"{l}"' for l in languages)
    facts = sparql(f"wikidata/abroad-{name}-items.json", f"""SELECT ?v ?s ?c ?p ?k ?e WHERE {{ {scope}
      OPTIONAL{{?v wdt:P625 ?c}} OPTIONAL{{?v wdt:P131 ?p}} OPTIONAL{{?v wdt:P31 ?k}} OPTIONAL{{?v wdt:P576 ?e}} }}""")
    names = sparql(f"wikidata/abroad-{name}-names.json", f"""SELECT ?v ?s ?n ?t WHERE {{ {scope}
      {{ ?v rdfs:label ?n BIND("label" AS ?t) }} UNION {{ ?v skos:altLabel ?n BIND("alias" AS ?t) }} FILTER(lang(?n) IN ({langs})) }}""")
    return facts, names


def items_of(facts, names, native):
    """{code: item}. Two items with one code (a commune and its seat) are read as one place."""
    found, gone = {}, {last(r["v"]) for r in facts if "e" in r}
    for r in facts:
        q = last(r["v"])
        if q in gone: continue
        it = found.setdefault(r["s"], {"qids": set(), "classes": set(), "parents": set(), "coords": set(), "label": None, "names": defaultdict(list)})
        it["qids"].add(q)
        if "k" in r: it["classes"].add(last(r["k"]))
        if "p" in r: it["parents"].add(last(r["p"]))
        if m := re.fullmatch(r"Point\(([-\d.]+) ([-\d.]+)\)", r.get("c", "")): it["coords"].add((round(float(m[2]), 5), round(float(m[1]), 5)))
    labels = defaultdict(dict)
    for r in sorted(names, key=lambda r: (r["t"] != "label", r["v"], r["n"])):
        it, name = found.get(r["s"]), re.sub(r"^Municipiul ", "", re.split(r",| \(", r["n"])[0].strip())
        if it is None or last(r["v"]) not in it["qids"]: continue
        if r["t"] == "label": labels[r["s"]].setdefault(r["n@"], name)
        if name not in it["names"][r["n@"]]: it["names"][r["n@"]].append(name)
    for code, it in found.items():
        for lang in ("ro", native, "en"):
            if lang in labels[code]: it["label"], it["label_lang"] = labels[code][lang], lang; break
    return {c: it for c, it in found.items() if it["label"]}


def entity(id_, level, type_, name, lang, **more): return {"id": id_, "level": level, "type": type_, "names": [{"name": name, "lang": lang}], **more}


def load(languages):
    """(items by Wikidata id, units by id, {unit: unit above})"""
    items, units, above = {}, {}, {}
    for s, names in STATES.items(): units[s] = {"id": s, "level": "state", "type": "republică", "names": [{"name": n, "lang": l} for l, n in names.items()]}

    def add(it, id_, up):
        q = min(it["qids"], key=lambda q: int(q[1:]))
        items[q] = {**it, "level": "village", "id": id_, "up": up, "siruta": set(), "county": None}

    # Moldova
    found = items_of(*query("md", "?v wdt:P13181 ?s .", languages), "ru")
    found = {c: it for c, it in found.items() if re.fullmatch(r"\d{7}", c)}
    votes = defaultdict(Counter)
    for c, it in found.items(): votes[c[:2]].update(it["parents"])
    seats = {two: v.most_common(1)[0][0] for two, v in votes.items() if two not in SPECIAL}
    label = {last(r["v"]): r["n"] for r in sparql("wikidata/abroad-md-raions.json", 'SELECT ?v ?n WHERE { VALUES ?v { %s } ?v rdfs:label ?n FILTER(lang(?n)="ro") }' % " ".join("wd:" + q for q in sorted(seats.values())))}
    for two in votes:
        level, kind, name = SPECIAL.get(two) or ("district", "raion", re.sub(r"^Raionul ", "", label[seats[two]]))
        units[f"cuatm:{two}"] = entity(f"cuatm:{two}", level, kind, name, "ro"); above[f"cuatm:{two}"] = "h:moldova"
    for c, it in sorted(found.items()):
        if it["label"].startswith("Sectorul"): continue                 # a part of Chișinău
        seat, unit = found.get(c[:5] + "00"), f"cuatm:c{c[:5]}"
        kind = "oraș" if seat and seat["classes"] & {"Q515", "Q3957", "Q7930989"} else "comună"
        units[unit] = entity(unit, "commune", kind, seat["label"], "ro") if seat else {"id": unit, "level": "commune", "type": kind, "names": [], "code": c[:5]}
        above[unit] = f"cuatm:{c[:2]}"
        add(it, f"cuatm:{c}", unit)

    # Ukraine
    for two, (oblast, name, romanian) in OBLASTS.items():
        found = items_of(*query("ua" + two, f'?v wdt:P9435 ?s FILTER(STRSTARTS(?s,"UA{two}"))', languages), "uk")
        units[oblast] = {"id": oblast, "level": "county", "type": "oblast", "names": [{"name": name, "lang": "uk"}, {"name": romanian, "lang": "ro"}]}; above[oblast] = "h:ucraina"
        by_unit = {c[:9]: (c, it) for c, it in found.items() if c[9:14] == "00000"}       # raions and hromadas, by oblast, raion and hromada
        for c, it in sorted(found.items()):
            if c[9:12] == "000": continue
            up = oblast
            for part, level, kind, tail in ((c[:6] + "000", "district", "raion", r" район$"), (c[:9], "commune", "hromadă", r" (сільська|селищна|міська)( територіальна)? громада$")):
                if part not in by_unit: continue
                code, unit = by_unit[part]
                name = (unit["names"].get("uk") or [unit["label"]])[0]
                units[f"katottg:{code}"] = entity(f"katottg:{code}", level, kind, re.sub(tail, "", name), "uk"); above[f"katottg:{code}"] = up
                up = f"katottg:{code}"
            add(it, f"katottg:{c}", up)

    # Bulgaria
    scope = "VALUES ?o { %s } ?v wdt:P131+ ?o ; wdt:P3990 ?s ." % " ".join("wd:" + q for q in BULGARIA)
    found = items_of(*query("bg", scope, languages), "bg")
    towns = sparql("wikidata/abroad-bg-units.json", "SELECT ?v ?o ?n WHERE { VALUES ?o { %s } ?v wdt:P131 ?o ; wdt:P31 wd:Q1906268 ; rdfs:label ?n FILTER(lang(?n)=\"bg\") }" % " ".join("wd:" + q for q in BULGARIA))
    found.update(items_of(*query("bg-razgrad", "VALUES ?s { %s } ?v wdt:P3990 ?s ." % " ".join(f'"{c}"' for c in RAZGRAD_VILLAGES), languages), "bg"))
    towns += sparql("wikidata/abroad-bg-razgrad-units.json", "SELECT ?v ?o ?n WHERE { VALUES ?o { wd:%s } ?v wdt:P131 ?o ; wdt:P31 wd:Q1906268 ; rdfs:label ?n FILTER(lang(?n)=\"bg\") }" % next(iter(RAZGRAD)))
    municipality = {last(r["v"]): (last(r["o"]), r["n"]) for r in towns}
    for q, name in {**BULGARIA, **RAZGRAD}.items(): units[f"wikidata:{q}"] = entity(f"wikidata:{q}", "county", "област", name, "bg"); above[f"wikidata:{q}"] = "h:bulgaria"
    for c, it in sorted(found.items()):
        if not re.fullmatch(r"\d{5}", c): continue
        up = sorted(p for p in it["parents"] if p in municipality)
        if not up: continue
        q = up[0]; units[f"wikidata:{q}"] = entity(f"wikidata:{q}", "commune", "община", re.sub(r"^[Оо]бщина ", "", municipality[q][1]), "bg"); above[f"wikidata:{q}"] = f"wikidata:{municipality[q][0]}"
        add(it, f"ekatte:{c}", f"wikidata:{q}")
    return items, units, above


if __name__ == "__main__":
    from wikidata import LANGUAGES
    items, units, above = load(LANGUAGES)
    print(len(items), Counter(i["id"].split(":")[0] for i in items.values()), Counter((u["level"], u["type"]) for u in units.values()))
    print("no unit", [i["label"] for i in items.values() if i["up"].startswith("h:")][:10], "labels", Counter(i["label_lang"] for i in items.values()))
    for i in list(items.values())[::260]: print(i["id"], i["label"], "|", " < ".join([units[i["up"]]["names"][0]["name"] if units[i["up"]]["names"] else "?", (units[above[i["up"]]]["names"] or [{"name": "?"}])[0]["name"]]))
