"""Units of the villages of Transylvania, Banat, Crișana and Maramureș in the censuses from 1880 to 1920, of 1941 and 1966 → site/data/varga/.

Árpád E. Varga's directory gives the units of each settlement at each census. builders/tables/varga.csv has what it says for 1941 and 1966,
builders/tables/varga_1910.csv for 1910 and varga_1880.csv for 1880, 1890, 1900 and 1920, one row for each place of today (how it was read: docs/sources-1938-1950.md). In 1941 the north was in Hungary (vármegye and járás,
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
    listed = [{"child": sorted(ks), "parent": p, "from": f"{a}..{b}" if a != b else a, "to": f"{c}..{d}", "src": [src], **({"note": note} if note else {})} for (p, (a, b, c, d), note), ks in sorted(claims.items())]
    source = {**SOURCE, "changes": SOURCE["changes"].replace("the censuses of 1941 and 1966", what).replace("Names of units in today's spelling.", "Romanian names in today's spelling." if romanian else "Names of units as in the source.")}
    size = write(out / f"varga/{name}.json", {"format": 1, "sources": {src: source}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
    count = lambda level: sum(e["level"] == level for e in entities.values())
    districts = "plăși" if romanian else "járás"
    print(f"Varga {name}: {count('county')} counties, {count('district')} {districts}, {count('commune')} towns, {size/1e6:.1f} MB")
