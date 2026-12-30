"""Units of the villages of Transylvania, Banat, Crișana and Maramureș in 1839 and from 1850 to 1873, in the censuses from 1880 to 1920, of 1941 and 1966 → site/data/varga/.

Árpád E. Varga's directory gives the units of each settlement at each census. builders/tables/varga.csv has what it says for 1941 and 1966,
varga_1839.csv for 1839, varga_1850.csv for 1850, 1857, 1863 and 1873, builders/tables/varga_1910.csv for 1910 and varga_1880.csv for 1880, 1890, 1900 and 1920, one row for each place of today (how it was read: docs/sources-1938-1950.md; before 1880: docs/sources-1850-1873.md). In 1941 the north was in Hungary (vármegye and járás,
census of 31 January), the south in Romania (county and plasă, census of 6 April). In 1966 (15 March) it also gives the commune.

The units are certain on the day of the census. Before and after, until the reform on either side, they are "possible"."""
import csv, json
from collections import defaultdict
from articles import key
from common import ROOT, slug, write
from wikidata import id_of

SOURCE = {
    "title": "Varga E. Árpád: Erdély etnikai és felekezeti statisztikája 1850–1992. Helységnévtár", "url": "https://www.kia.hu/kiakonyvtar/konyvtar/erdely/erdstat/hnevtar.pdf",
    "credit": "Varga E. Árpád", "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only facts were transcribed: the units of each village in the censuses of 1941 and 1966. The licence is that of our list, not of the author's work. Names of units in today's spelling.",
}
FULL = {"Mureș-Autonomă Maghiară": ("h:regiune-mures-autonoma-maghiara", [("Regiunea Mureș-Autonomă Maghiară", "ro"), ("Maros-Magyar Autonóm Tartomány", "hu")])}
SOUTH = ("1940-09-13", "1941-04-06", "1941-04-07"); NORTH = ("1940-09-13", "1941-01-31", "1941-02-01"); LAST = ("1960-12-27", "1966-03-15", "1966-03-16")
END_1950, END_1968 = "1950-09-05", "1968-02-16"

YEARS_1910 = ("1901-01-01", "1910-12-31", "1911-01-01", "1918-11-30")
HUNGARY = {"1880": ("1876-06-19", "1880-12-31", "1881-01-01", "1890-12-30"), "1890": ("1881-01-01", "1890-12-31", "1891-01-01", "1900-12-30"), "1900": ("1891-01-01", "1900-12-31", "1901-01-01", "1910-12-30")}
MERGED_1881 = ("1881-01-01", "1882-01-01", "1882-01-02", "1890-12-30")      # the volume of the census has the county made of Krassó and Szörény in 1881
ROMANIA = {"1920": ("1918-12-01", "1920-12-31", "1921-01-01", "1925-12-31")}      # new counties on 1 January 1926
NOTES = {"1890": "From the gazetteer of 1892.", "1920": "From a dictionary printed in 1921; the day of the registration in 1920 is not known, 31 December stands for it."}
MUNICIPAL = {"Arad", "Kolozsvár", "Marosvásárhely", "Nagyvárad", "Szatmárnémeti", "Temesvár"}


# 1850-1873: the first possible day, the certain day, the day after it and the last possible day; the dates are in docs/sources-1850-1873.md
DAYS_1839 = {"1839": ("1815-09-06", "1839-01-01", "1839-01-02", "1849-09-20"), "1840": ("1815-09-06", "1840-01-01", "1840-01-02", "1849-09-20")}
LAND_1839 = (*DAYS_1839["1839"][:3], "1849-12-31")      # as long as the units of HistoGIS: issue 13
DAYS_1850 = {"1850": ("1849-09-21", "1850-10-31", "1850-11-01", "1851-05-11"), "1857": ("1854-11-30", "1857-10-31", "1857-11-01", "1861-04-14")}
DAYS_1863 = {"1863": ("1861-04-15", "1863-01-01", "1863-01-02", "1872-12-31"), "1873": ("1863-01-02", "1873-01-01", "1873-01-02", "1876-06-18")}
NOTES_1850 = {"1839": "From descriptions printed in 1839; the day is not known, 1 January stands for it.", "1840": "From a description printed in 1840, which calls it the Wallachian-Illyrian regiment; the day is not known, 1 January stands for it.",
              "1850": "", "1857": "The units as in 1860; a few villages were in another járás on the day of the census.", "1863": "From a gazetteer that has the units of the beginning of 1863.",
              "1873": "From the official gazetteer printed in 1873; the day is not known, 1 January stands for it."}
HUNGARY_1860 = {"Arad", "Bihar", "Csanád", "Krassó", "Máramaros", "Szabolcs", "Szatmár", "Temes", "Torontál", "Ugocsa", "Kraszna", "Közép-Szolnok", "Zaránd", "Kővár"}      # restored on 27 December 1860
SEATS = {  # the units that HistoGIS also has, under its ids: id, type, names; the first is the one that the page shows
    "Csík": ("h:szek-csik", "szék", "Csíkszék", "Scaunul Ciuc"), "Három": ("h:szek-haromszek", "szék", "Háromszék", "Trei Scaune"), "Maros": ("h:szek-maros", "szék", "Marosszék", "Scaunul Mureș"),
    "Udvarhely": ("h:szek-udvarhely", "szék", "Udvarhelyszék", "Scaunul Odorhei"), "Aranyos": ("h:szek-aranyos", "szék", "Aranyosszék", "Scaunul Arieș"),
    "Medgyes": ("h:stuhl-mediasch", "Stuhl", "Mediascher Stuhl", "Scaunul Mediaș"), "Nagysink": ("h:stuhl-gross-schenk", "Stuhl", "Groß-Schenker Stuhl", "Scaunul Cincu"),
    "Segesvár": ("h:stuhl-schassburg", "Stuhl", "Schäßburger Stuhl", "Scaunul Sighișoara"), "Szeben": ("h:stuhl-hermannstadt", "Stuhl", "Hermannstädter Stuhl", "Scaunul Sibiu"),
    "Szerdahely": ("h:stuhl-reussmarkt", "Stuhl", "Reußmarkter Stuhl", "Scaunul Miercurea"), "Szászsebes": ("h:stuhl-muhlbach", "Stuhl", "Mühlbacher Stuhl", "Scaunul Sebeș"),
    "Szászváros": ("h:stuhl-broos", "Stuhl", "Brooser Stuhl", "Scaunul Orăștie"), "Kőhalom": ("h:stuhl-reps", "Stuhl", "Repser Stuhl", "Scaunul Rupea"), "Újegyház": ("h:stuhl-leschkirch", "Stuhl", "Leschkircher Stuhl", "Scaunul Nocrich"),
    "Beszterce": ("h:distrikt-bistritz", "Distrikt", "Bistritzer Distrikt", "Districtul Bistrița"), "Brassó": ("h:distrikt-kronstadt", "Distrikt", "Kronstädter Distrikt", "Districtul Brașov"),
    "Fogaras": ("h:videk-fogaras", "vidék", "Fogaras vidéke", "Districtul Făgăraș"), "Kővár": ("h:kovarvidek", "vidék", "Kővárvidék", "Țara Chioarului"), "Naszód": ("h:videk-naszod", "vidék", "Naszód vidéke", "Districtul Năsăud"),
}
LENK = {id_ for c, (id_, *_) in SEATS.items() if c not in ("Kővár", "Naszód")} | {f"h:varmegye-{c}" for c in ("also-feher", "felso-feher", "belso-szolnok", "doboka", "hunyad", "kolozs", "kukullo", "torda")}
SEAT_TOWNS = {"Gyulafehérvári": "Alba Iulia", "Kolozsvári": "Cluj", "Nagyszebeni": "Sibiu", "Rettegi": "Reteag", "Udvarhelyi": "Odorhei", "Besztercei": "Bistrița", "Brassói": "Brașov", "Dési": "Dej", "Marosvásárhelyi": "Târgu Mureș",
              "Szebeni": "Sibiu", "Szilágysomlyói": "Șimleu Silvaniei", "Szászvárosi": "Orăștie", "Székelyudvarhelyi": "Odorhei"}
REGIMENTS = {"I": ("h:ezred-i-roman", "I. Román Ezred", "Regimentul I român de graniță"), "II": ("h:ezred-ii-roman", "II. Román Ezred", "Regimentul II român de graniță")}
BANAT = {"Románbánsági": "h:romanen-banater-granzregiment-nr-13", "Szerbbánsági": "h:illyrisch-banater-grenzregiment"}      # OpenHistoricalMap has them


def rows(): return list(csv.DictReader(open(ROOT / "builders/tables/varga.csv", encoding="utf-8")))


def counties_1931(out):
    """The county of each place in the table of 1931 (its communes and towns are left out)."""
    d = json.loads((out / "tablou/1931.json").read_text(encoding="utf-8"))
    level, up = {e["id"]: e["level"] for e in d["entities"]}, {}
    for c in d["claims"]:
        for k in c["child"]: up.setdefault(k, c["parent"])
    county = lambda i: i if level.get(i) == "county" else county(up[i]) if i in up else None
    return {k: county(k) for k in up if level.get(k, "village") == "village"}


def build(out, items):
    """Returns the links of its communes to today's, for links.json."""
    today = {id_of(q, it): it for q, it in items.items()}
    then = counties_1931(out)
    plasi = {e["id"] for e in json.loads((ROOT / "site/data/rohgis/1930.json").read_text(encoding="utf-8"))["entities"]}
    entities, claims, same = {}, defaultdict(set), {}
    def unit(id_, level, kind, names, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": l} for n, l in names], **more}); return id_
    def around(child, parent, days, end, note=""): claims[parent, f"{days[0]}..{days[1]}", f"{days[2]}..{end}", note].add(child)

    for r in rows():
        place = r["today"]
        if r["state_1941"] == "RO":
            name = r["county_1941"]; county = unit("h:judet-" + slug(name), "county", "județ", [(name, "ro")])
            # Cluj-Turda was divided again in 1946; a village that was in another county in 1931 went back when the border did
            end = "1946" if name == "Cluj-Turda" else END_1950 if then.get(place, county) == county else "1945-03-08"
            if r["district_1941"]:
                d = r["district_1941"]; ids = [f"h:plasa-{slug(d)}-{slug(c)}" for c in ([name, "Turda", "Cluj"] if name == "Cluj-Turda" else [name])]
                plasa = unit(next((i for i in ids if i in plasi), ids[0]), "district", "plasă", [(d, "ro")])
                around(place, plasa, SOUTH, end); around(plasa, county, SOUTH, "1946" if name == "Cluj-Turda" else END_1950)
            elif r["town_1941"].startswith("suburb of "): around(place, county, SOUTH, end, f"A suburban commune of the town of {r['town_1941'][10:]}.")
            elif r["town_1941"]:
                town = unit(f"h:oras-{slug(r['town_1941'])}-{slug(name)}", "commune", "oraș", [(r["town_1941"], "ro")], skips=["district"])
                around(place, town, SOUTH, end); around(town, county, SOUTH, end)
            else: around(place, county, SOUTH, end)
        elif r["state_1941"] == "HU":
            name = r["county_1941"]; county = "h:varmegye-" + slug(name)
            unit(county, "county", "vármegye", [(name + " vármegye", "hu")], full=True)
            if r["district_1941"]:
                jaras = unit(f"h:jaras-{slug(r['district_1941'])}-{slug(name)}", "district", "járás", [(r["district_1941"] + " járás", "hu")], full=True)
                around(place, jaras, NORTH, "1944"); around(jaras, county, NORTH, "1944")
            elif r["town_1941"]:
                town = unit(f"h:varos-{slug(r['town_1941'])}-{slug(name)}", "commune", "oraș", [(r["town_1941"], "hu")], skips=["district"])
                around(place, town, NORTH, "1944"); around(town, county, NORTH, "1944")
            else: around(place, county, NORTH, "1944")
        if not r["region_1966"]: continue
        id_, names = FULL.get(r["region_1966"], ("h:regiune-" + slug(r["region_1966"]), [(r["region_1966"], "ro")]))
        region = unit(id_, "region", "regiune", names, **({"full": True} if r["region_1966"] in FULL else {}))
        raion = r["raion_1966"] and unit("h:raion-" + slug(r["raion_1966"]), "district", "raion", [(r["raion_1966"], "ro")])
        if raion: around(raion, region, LAST, END_1968)
        if not r["commune_1966"]: around(place, raion or region, LAST, END_1968); continue
        kind, name = r["commune_1966"].split(" ", 1); town = kind == "or"
        commune = unit(f"h:{'oras' if town else 'comuna'}-{slug(name)}-{(raion or region)[2:]}", "commune", "oraș" if town else "comună", [(name, "ro")], **({} if raion else {"skips": ["district"]}))
        around(place, commune, LAST, END_1968)
        above = r["regional_town_1966"]
        around(commune, raion or region, LAST, END_1968, f"Under the regional town of {above}, outside the raions." if above and above != name else "")
        if place in today and not town and key(today[place]["label"]) == key(name):
            for p in today[place]["parents"]:
                if p in items and "Q659103" in items[p]["classes"] and key(items[p]["label"]) == key(name): same[id_of(p, items[p])] = commune
    listed = [{"child": sorted(ks), "parent": p, "from": a, "to": b, "src": ["varga"], **({"note": note} if note else {})} for (p, a, b, note), ks in sorted(claims.items())]
    size = write(out / "varga/1941-1966.json", {"format": 1, "sources": {"varga": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
    count = lambda level, kind: sum(e["level"] == level and e["type"] == kind for e in entities.values())
    print(f"Varga 1941 and 1966: {count('district', 'plasă')} plăși, {count('district', 'járás')} járás, {count('commune', 'comună')} communes, {count('commune', 'oraș')} towns, {len(same)} communes are communes today, {size/1e6:.1f} MB")
    return [[a, b, "name and seat"] for a, b in sorted(same.items())]


def build_1910(out):
    """County and járás of each place, or its town, in the census of 31 December 1910. "Possible" from 1901 to November 1918."""
    census(out, "1910", csv.DictReader(open(ROOT / "builders/tables/varga_1910.csv", encoding="utf-8")), {"": YEARS_1910}, "the census of 1910")


def build_1880(out):
    """The same for 1880, 1890, 1900 and, with Romanian counties and plăși, 1920. Certain on one day for each; until the next one, "possible"."""
    rows = list(csv.DictReader(open(ROOT / "builders/tables/varga_1880.csv", encoding="utf-8")))
    census(out, "1880-1900", rows, HUNGARY, "the censuses of 1880, 1890 and 1900")
    census(out, "1920", rows, ROMANIA, "the registration of 1920", romanian=True)


def build_1850(out):
    """1839: counties, seats and járás; 1850 and 1857: Transylvania's Austrian districts; 1863 and 1873: counties, seats and járás again. Certain on one day of each."""
    rows = [r for year in ("1839", "1850") for r in csv.DictReader(open(ROOT / f"builders/tables/varga_{year}.csv", encoding="utf-8"))]
    stayed = {r["today"] for r in csv.DictReader(open(ROOT / "builders/tables/varga_1880.csv", encoding="utf-8")) if r["county"] == "Krassó-Szörény" and "1880" in r["years"]}
    above = defaultdict(set)      # a járás whose name was used twice in one county, in two of its parts
    for r in rows:
        for year in r["years"].split(" "):
            if r["district"]: above[year, r["type"], r["county"], r["district"].removesuffix(" +I")].add(r["within"])
    for name, days_of, what in (("1839", DAYS_1839, "the descriptions of 1839 and 1840"), ("1850-1857", DAYS_1850, "the censuses of 1850 and 1857"), ("1863-1873", DAYS_1863, "the gazetteers of 1863 and 1873")):
        src, entities, claims = "varga" + name[:4], {}, defaultdict(set)
        def unit(id_, level, kind, names, **more):
            entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": l} for n, l in names], **more}); return id_
        for r in rows:
            kind, c = r["type"], r["county"]
            for year in r["years"].split(" "):
                if year not in days_of: continue
                a, b, after, last = days_of[year]
                if year == "1863" and c in HUNGARY_1860 and kind != "szék": a = "1860-12-27"
                if year == "1873" and c == "Krassó" and r["today"] in stayed: last = "1880-12-31"
                if year == "1873" and kind == "végezred": last = "1873-08-07"
                def around(child, parent, note=""): claims[parent, (a, b, after, last), " ".join(x for x in (note, NOTES_1850[year]) if x)].add(child)
                if kind == "végezred": county = BANAT[c]
                elif kind == "ezred": county = unit(REGIMENTS[c][0], "county", "határőrezred", [(REGIMENTS[c][1], "hu"), (REGIMENTS[c][2], "ro")], full=True)
                elif kind == "vármegye": county = unit("h:varmegye-" + slug(c), "county", kind, [(c + " vármegye", "hu")], full=True)
                elif kind in ("szék", "vidék"):
                    id_, local, first, romanian = SEATS[c]
                    county = unit(id_, "county", local, [(first, "de" if local in ("Stuhl", "Distrikt") else "hu"), (romanian, "ro")], full=True)
                else: county = unit(f"h:{slug(kind)}-{slug(c)}", "county", kind, [(f"{c} {kind}", "hu"), (("Districtul militar " if kind == "katonai kerület" else "Prefectura ") + SEAT_TOWNS[c], "ro")], full=True)
                tail = slug(c) if kind == "vármegye" else county.removeprefix("h:")
                if r["town"]:
                    town = unit(f"h:varos-{slug(r['town'])}-{tail}", "commune", "oraș", [(r["town"], "hu")], skips=["district"])
                    around(r["today"], town); around(town, county)
                elif r["district"]:
                    d, w = r["district"], r["within"]; both = d.endswith(" +I"); d = d.removesuffix(" +I")
                    twice = len(above[year, kind, c, d]) > 1 or (year == "1839" and w.endswith("fiókszék") and d in ("Alsó", "Felső"))
                    sort = "alkörzet" if year == "1850" else "fiókszék" if d.endswith("fiókszék") else "szék" if d.endswith("Csikszék") else "járás"
                    full = d if sort in ("fiókszék", "szék") else (f"{w}, " if twice else "") + f"{d} {sort}"
                    base = d.removesuffix(" fiókszék") if sort == "fiókszék" else (w + " " if twice else "") + d
                    district = unit(f"h:{slug(sort)}-{slug(base)}-{tail}", "district", sort, [(full, "hu")], full=True)
                    around(r["today"], district, "A part of the village was under the First Romanian border regiment." if both else "")
                    part = "" if not w or twice else f"In the körzet of {w}." if year == "1850" else f"In the part of the county called {w}{'' if w.endswith('szék') else ' kerület'}."
                    around(district, county, part)
                else: around(r["today"], county, "One of the estates of the Seven Judges (Siebenrichtergüter)." if r["within"] == "Siebenrichter" else "")
        if name == "1850-1857":      # the land of the units of 1850, where the villages' own land would leave it open: issue 10
            for u, e in entities.items():
                if e["type"] == "katonai kerület": claims["h:transilvania", DAYS_1850["1850"], "The census of Transylvania in 1850 has the districts with the villages of the military frontier in them."].add(u)
                if e["type"] == "határőrezred": claims["h:granita-militara-transilvania", DAYS_1850["1850"], "A border regiment; the census of 1850 has its villages by regiment."].add(u)
        if name == "1839":      # the same for Transylvania's own counties, seats and districts (not the Partium): issue 12
            for u, e in entities.items():
                if e["level"] == "county" and u in LENK: claims["h:transilvania", LAND_1839, "Lenk's lexicon of Transylvania, of 1839, has it with its villages of the military frontier."].add(u)
        listed = [{"child": sorted(ks), "parent": p, "from": f"{a}..{b}", "to": f"{c}..{d}", "src": [src], **({"note": note} if note else {})} for (p, (a, b, c, d), note), ks in sorted(claims.items())]
        source = {**SOURCE, "changes": SOURCE["changes"].replace("the censuses of 1941 and 1966", what).replace("in today's spelling", "as in the source, one spelling for each")}
        size = write(out / f"varga/{name}.json", {"format": 1, "sources": {src: source}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
        count = lambda level: sum(e["level"] == level for e in entities.values())
        print(f"Varga {name}: {count('county')} counties, {count('district')} districts, {count('commune')} towns, {size/1e6:.1f} MB")


def census(out, name, rows, years, what, romanian=False):
    """rows: today, county, and district or town, for some of the years; years: the first possible day, the certain day, the day after it and the last possible day."""
    entities, claims, src = {}, defaultdict(set), "varga" + name[:4]
    county_type, district_type, county_id, district_id, town_id = ("județ", "plasă", "h:judet-", "h:plasa-", "h:oras-") if romanian else ("vármegye", "járás", "h:varmegye-", "h:jaras-", "h:varos-")
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro" if romanian else "hu"}], **more}); return id_
    for r in rows:
        name_ = r["county"]; full = {} if romanian else {"full": True}
        for year in r.get("years", "").split(" "):
            if year not in years: continue
            days = MERGED_1881 if (year, name_) == ("1880", "Krassó-Szörény") else years[year]
            def around(child, parent, note=""): claims[parent, days, " ".join(x for x in (note, NOTES.get(year, "")) if x)].add(child)
            county = unit(county_id + slug(name_), "county", county_type, name_ + ("" if romanian else " vármegye"), **full)
            if r["town"]:
                town = unit(f"{town_id}{slug(r['town'])}-{slug(name_)}", "commune", "oraș", r["town"], skips=["district"])
                around(r["today"], town)
                around(town, county, "A town with municipal rights (törvényhatósági jogú város): inside the county, but not under it." if r["town"] in MUNICIPAL and not romanian else "")
            else:
                district = unit(f"{district_id}{slug(r['district'])}-{slug(name_)}", "district", district_type, r["district"] + ("" if romanian else " járás"), **full)
                around(r["today"], district); around(district, county)
    if name == "1910":      # Ciugheș: OpenHistoricalMap has it in Romania, 3 km from the border
        for land in ("h:regatul-ungariei", "h:austro-ungaria"): claims[land, YEARS_1910, "In Hungary's census of 1910."].add("siruta:24007")
    listed = [{"child": sorted(ks), "parent": p, "from": f"{a}..{b}" if a != b else a, "to": f"{c}..{d}", "src": [src], **({"note": note} if note else {})} for (p, (a, b, c, d), note), ks in sorted(claims.items())]
    source = {**SOURCE, "changes": SOURCE["changes"].replace("the censuses of 1941 and 1966", what).replace("Names of units in today's spelling.", "Romanian names in today's spelling." if romanian else "Names of units as in the source.")}
    size = write(out / f"varga/{name}.json", {"format": 1, "sources": {src: source}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
    count = lambda level: sum(e["level"] == level for e in entities.values())
    districts = "plăși" if romanian else "járás"
    print(f"Varga {name}: {count('county')} counties, {count('district')} {districts}, {count('commune')} towns, {size/1e6:.1f} MB")
