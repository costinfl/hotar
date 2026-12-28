"""Units of the villages of Transylvania, Banat, Crișana and Maramureș in the censuses of 1910, 1941 and 1966 → site/data/varga/1910.json and 1941-1966.json.

Árpád E. Varga's directory gives the units of each settlement at each census. builders/tables/varga.csv has what it says for 1941 and 1966,
and builders/tables/varga_1910.csv for 1910, one row for each place of today (how it was read: docs/sources-1938-1950.md). In 1941 the north was in Hungary (vármegye and járás,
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

YEARS_1910 = ("1901-01-01", "1910-12-31", "1911-01-01"); END_1918 = "1918-11-30"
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
    entities, claims = {}, defaultdict(set)
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "hu"}], **more}); return id_
    def around(child, parent, note=""): claims[parent, note].add(child)
    for r in csv.DictReader(open(ROOT / "builders/tables/varga_1910.csv", encoding="utf-8")):
        name = r["county"]; county = unit("h:varmegye-" + slug(name), "county", "vármegye", name + " vármegye", full=True)
        if r["town"]:
            town = unit(f"h:varos-{slug(r['town'])}-{slug(name)}", "commune", "oraș", r["town"], skips=["district"])
            around(r["today"], town); around(town, county, "A town with municipal rights (törvényhatósági jogú város): inside the county, but not under it." if r["town"] in MUNICIPAL else "")
        else:
            jaras = unit(f"h:jaras-{slug(r['district'])}-{slug(name)}", "district", "járás", r["district"] + " járás", full=True)
            around(r["today"], jaras); around(jaras, county)
    a, b, c = YEARS_1910
    listed = [{"child": sorted(ks), "parent": p, "from": f"{a}..{b}", "to": f"{c}..{END_1918}", "src": ["varga1910"], **({"note": note} if note else {})} for (p, note), ks in sorted(claims.items())]
    source = {**SOURCE, "changes": SOURCE["changes"].replace("the censuses of 1941 and 1966", "the census of 1910").replace("Names of units in today's spelling.", "Names of units as in the source.")}
    size = write(out / "varga/1910.json", {"format": 1, "sources": {"varga1910": source}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
    count = lambda level: sum(e["level"] == level for e in entities.values())
    print(f"Varga 1910: {count('county')} counties, {count('district')} járás, {count('commune')} towns, {size/1e6:.1f} MB")
