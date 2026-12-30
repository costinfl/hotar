"""Counties of Bessarabia from 1818 to 1859 → site/data/tyragetia/1818.json, piadyshev/1829.json, budjak/1827.json, vsori/1849.json, anrm/1833.json.

No list of all villages by county is known in print between the census of 1817 and the official list of 1859. The changes are known to the day (D. Poștarencu,
*Tyragetia* III, 2009), and four sources of the time say where the villages were. The method is in docs/sources-1812-1918.md. Tables in builders/tables/:

- tinuturi_1818.csv: the ținut of 1818 for each place of the census of 1817. by: map (inside the borders drawn on the map of 1829, at least 5 km from one),
  survey (list of 1827), count (all of the old ținut went to one of the new ones, by the numbers of villages in the law), 1859 (the uezd of 1859 leaves one
  answer), line (the decree of 1835 says that the old border stayed there); empty: not known;
- lists_1827_1849.csv: the places named in the survey of 1827 (survey), in the military survey of 1849 (army) and in the inventory of parish registers of Cahul (parish);
  county empty: the survey says only that the land was in Ismail or Bender;
- uezds_1836.csv: the uezd after the decree of 1835 and where the place was in 1859 (until_1859); known: yes, the place is in an older list or in one of these years;
  possible: first found in the list of 1859.

The dates of the sources are Julian; here they are Gregorian (12 days later)."""
import csv
from collections import defaultdict
from common import ROOT, slug, write
from census_1817 import DATES, PROVINCE, RUSSIAN
from places_1859 import UEZD, known

PUBLIC = {"licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/"}
SOURCES = {
    "piadyshev1829": {
        "title": "В. П. Пядышев, Генеральная карта Бессарабской области, Санкт-Петербург, 1829",
        "url": "https://archive.org/details/dr_generalnaia-karta-bessarabskoi-oblasti--s-pokazaniem-pochtovykh-i-bolshikh-11233018", "credit": "В. П. Пядышев, 1829", **PUBLIC,
        "changes": "The map is in the public domain; the image is not used here. The borders of the ținuturi were read from it, with 60 settlements as control points; a place less than 5 km from a border was left out."},
    "budjak1827": {
        "title": "Статистическое описание Бессарабии собственно так называемой, или Буджака, 1822–1828, Аккерман, 1899",
        "url": "https://archive.org/details/statisticheskoeopisaniebessarabiisobstve80", "credit": "Аккерманское земство, 1899", **PUBLIC,
        "changes": "The book is in the public domain. Only which settlement was in which ținut was read; places matched to today's by name and position."},
    "vsori1849": {
        "title": "Военно-статистическое обозрение Российской империи XI, 3: Бессарабская область, Санкт-Петербург, 1849",
        "url": "https://dacoromania.net/book/военно-статистическое-обозрение-российской-империи-том-xi-часть-3-бессарабская-область", "credit": "Дараган, Департамент Генерального штаба, 1849", **PUBLIC,
        "changes": "The book is in the public domain. Only the uezd of the places in two lists for the quartering of troops was read; places matched to today's by name and position."},
    "anrm211": {
        "title": "Agenția Națională a Arhivelor, fondul 211, inventarul 17: Parohiile din județul Cahul, 1833–1856",
        "url": "https://doc.arhiva.gov.md/inventare/Fondul%20211/F.%20211%20inv.%2017%20Cahul.pdf", "credit": "Agenția Națională a Arhivelor, Chișinău", **PUBLIC,
        "changes": "Only facts were taken: the names of the villages with parish registers. The licence is that of our list, not of the inventory."},
}
LAW, ISMAIL, DECREE, LISTED = "1818-05-11..1818-11-11", "1830-10-08", "1836-01-26", "1859-01-01"    # law of 29 April 1818, carried out by 30 October; decree of 26 September 1830; decree published on 14 January 1836
CEDED = "1856-03-30..1857-03-13"                                                                    # treaty of Paris; handed over on 1 March 1857
COMRAT, SPLIT = "1857-02-19..1857-10-03", "1858-08-31"                                              # planned on 7 February 1857, exists on 21 September; abolished on 19 August 1858
TOWN = ("h:administratia-ismail", "administrație", "Administrația orașului Ismail", "Измаильское градоначальство")
RUSSIAN = {**RUSSIAN, "Acherman": "Аккерманский", "Leova": "Леовский"}
UEZD = {**UEZD, "Cahul": "Кагульский", "Comrat": "Комратский"}
WHY = {
    "map": None, "survey": None,
    "count": "The whole of its old ținut, or all that went there, is known from the numbers of villages in the law of 1818; the source has no list of villages.",
    "1859": "Of the ținuturi to which villages of its old one went in 1818, only this one fits its uezd in 1859; the source has no list of villages.",
    "line": "The decree of 1835 says that the older border was kept there; the source has no list of villages.",
}


def table(name): return list(csv.DictReader(open(ROOT / f"builders/tables/{name}.csv", encoding="utf-8")))


def build(out):
    old, lists, later, names = table("tinuturi_1818"), table("lists_1827_1849"), table("uezds_1836"), known(out)
    listed = {r["today"] for r in table("places_1859") + table("census_1817")}
    lost = sorted({r["today"] for r in old + lists + later if r["today"]} - set(names) - {r["today"] for r in old if not r["name"]} - listed)
    if lost: raise SystemExit(f"counties of 1818-1859: not in the other files: {lost}")
    entities, groups = defaultdict(dict), defaultdict(set)
    def unit(source, id_, kind, ro, ru): entities[source][id_] = {"id": id_, "level": "county", "type": kind, "names": [{"name": ro, "lang": "ro"}, {"name": ru, "lang": "ru"}]}; return id_
    def town_unit(source): id_ = unit(source, *TOWN); entities[source][id_]["full"] = True; return id_
    tinut = lambda source, name: unit(source, f"h:tinut-{slug(name)}", "ținut", name, f"{RUSSIAN[name]} цынут")
    uezd = lambda source, name: town_unit(source) if "Ismail" in name else unit(source, f"h:uezd-{slug(name)}", "uezd", name, f"{UEZD[name]} уезд")
    def claim(source, child, parent, begin, end, note="", **attested): groups[source, parent, begin, end, note, tuple(attested.items())].add(child)

    first = {r["today"]: (r["tinut_1818"], r["by"]) for r in old if r["tinut_1818"]}
    survey = {r["today"]: r["county"] for r in lists if r["list"] == "survey" and r["today"] and r["county"]}
    after = {r["today"]: r for r in later}
    main = "postarencu2009"
    for place in sorted(set(first) | set(survey)):
        name, by = first.get(place) or (survey[place], "survey")
        source = {"map": "piadyshev1829", "survey": "budjak1827"}.get(by, main)
        note = WHY[by] or {"map": "Inside the borders of this ținut on the map; no change is known here since the law of 1818.", "survey": "In this ținut in the list of 1827; no change is known here since the law of 1818."}[by]
        begin, attested = (LAW, {}) if place in first else ("1827-01-01", {"fromAttested": True})
        then = after.get(place, {}).get("uezd_1836")
        town = place in SPECIAL
        if name == "Bender" and then != "Bender": end = ISMAIL             # part of it went to Leova
        elif name == "Ismail" or town: end = ISMAIL
        else: end = DECREE
        claim(source, place, tinut(source, name), begin, end, note, **attested)
        if town: claim(main, place, uezd(main, "Ismail"), ISMAIL, DECREE)
        elif then == "Cahul": claim(main, place, tinut(main, "Leova"), ISMAIL, DECREE, "In Cahul, the later name of this ținut, in the lists after 1835 or because all of Ismail but the towns on the Danube became Leova; the source has no list of villages.")
    for place, r in after.items():
        now, end = r["uezd_1836"], r["until_1859"]
        begin = DECREE if r["known"] == "yes" else f"{DECREE}..{LISTED}"
        if end == now: claim(main, place, uezd(main, now), begin, LISTED, "In this uezd in the list of 1859; the borders set by the decree of 1835 were kept." if r["known"] == "yes" else "In this uezd in the list of 1859, the first that has the place; the borders set by the decree of 1835 were kept.")
        elif end == "Moldavia": claim(main, place, uezd(main, now), begin, CEDED, "Given to Moldavia by the treaty of Paris.")
        else:
            claim(main, place, uezd(main, "Cahul"), begin, COMRAT, "In the part of Cahul that stayed in the Russian Empire after the treaty of Paris.")
            claim(main, place, uezd(main, "Comrat"), COMRAT, SPLIT, "In the part of Cahul that stayed in the Russian Empire after the treaty of Paris.")
            claim(main, place, uezd(main, end), SPLIT, LISTED, "Comrat was divided between Bender and Akkerman; in this uezd in the list of 1859.")
    for r in lists:
        if not r["today"] or not r["county"]: continue
        if r["list"] == "survey": claim("budjak1827", r["today"], tinut("budjak1827", r["county"]), "1827-01-01", "1828-01-01", fromAttested=True, toAttested=True)
        elif r["list"] == "army": claim("vsori1849", r["today"], uezd("vsori1849", r["county"]), "1849-01-01", "1850-01-01", "The book is of 1849; the lists have no day.", fromAttested=True, toAttested=True)
        else: claim("anrm211", r["today"], uezd("anrm211", r["county"]), DECREE, CEDED if after[r["today"]]["until_1859"] == "Moldavia" else COMRAT, "The registers of its parish, of the years 1833–1856, are kept with those of Cahul county.")
    # The counties themselves.
    province = {"id": PROVINCE, "level": "region", "type": "oblast", "names": [{"name": "regiunea Basarabia", "lang": "ro"}, {"name": "Бессарабская область", "lang": "ru"}]}
    entities[main][PROVINCE] = province
    claim(main, PROVINCE, "h:imperiul-rus", "1818-11-11", LISTED, fromAttested=True)
    for name, end, note in (("Hotin", DECREE, ""), ("Iași", DECREE, ""), ("Orheiu", DECREE, "Divided between Orhei, the new Soroca and Chișinău."), ("Bender", DECREE, ""), ("Acherman", DECREE, ""), ("Ismail", ISMAIL, "Renamed Leova; the towns on the Danube got their own administration."), ("Leova", DECREE, "Renamed Cahul.")):
        claim(main, tinut(main, name), PROVINCE, ISMAIL if name == "Leova" else LAW if name == "Acherman" else "1818-11-11", end, note)
    for name in ("Hotin", "Soroca", "Iași", "Orheiu", "Chișinău", "Bender", "Acherman"): claim(main, uezd(main, name), PROVINCE, DECREE, LISTED)
    claim(main, uezd(main, "Cahul"), PROVINCE, DECREE, COMRAT, "After the treaty of Paris its rest was called Comrat.")
    claim(main, uezd(main, "Comrat"), PROVINCE, COMRAT, SPLIT, "Divided between Bender and Akkerman.")
    claim(main, uezd(main, "Ismail"), PROVINCE, ISMAIL, CEDED, "Given to Moldavia by the treaty of Paris.")

    size = 0
    for source, path in PATHS.items():
        claims = [{"child": sorted(kids), "parent": p, "from": a, "to": b, **dict(attested), "src": [source], **({"note": note} if note else {})} for (s, p, a, b, note, attested), kids in groups.items() if s == source]
        size += write(out / path, {"format": 1, "sources": {source: SOURCES.get(source, DATES)}}, entities=[entities[source][i] for i in sorted(entities[source])], claims=claims)
    print(f"Bessarabia 1818-1859: {len(set(first) | set(survey))} places by ținut after 1818, {len(after)} by uezd after 1836, {sum(not r['tinut_1818'] for r in old)} open in 1818, {size/1e6:.1f} MB")


PATHS = {"postarencu2009": "tyragetia/1818.json", "piadyshev1829": "piadyshev/1829.json", "budjak1827": "budjak/1827.json", "vsori1849": "vsori/1849.json", "anrm211": "anrm/1833.json"}
# Under the town administration of Ismail from 1830: the towns and the villages that the decree names. Three more villages are in its list of 1837.
SPECIAL = {f"katottg:UA{n}" for n in ("51080030010072039", "51080070010065897", "51080050010036449", "51080010010086017", "51080090030049381", "51080090080026756", "51080090170063829", "51080090070046606", "51080090120085873", "51080110050074661")}
