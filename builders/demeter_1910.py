"""Settlements of 1910 in the counties of Hungary that are in Romania today: Hungarian name of 1912, járás and vármegye → site/data/demeter/1910.json.

From the database of settlements of GISta Hungarorum, by permission of Gábor Demeter, CC BY 4.0 (NOTICE.md). builders/tables/demeter_1910.csv:
id_1910 is the database's own number; name, county, district as there; today: the same place in the other files; also: other places of today that the
settlement takes in; match: how it was found (docs/sources-1938-1950.md). His positions and the present names are used only to find the places."""
import csv, json
from collections import defaultdict
from common import ROOT, plain, slug, write
from varga import YEARS_1910

SOURCE = {
    "title": "GISta Hungarorum: settlements of Hungary in 1910", "url": "https://www.gistory.hu/g/en/gistory/index", "credit": "Gábor Demeter, GISta Hungarorum",
    "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "changes": "Only the Hungarian names, districts and counties of the settlements in today's Romania were taken, and matched to today's places. The spelling of seven districts follows Varga's lists.",
}
# The same district, spelled otherwise in Varga's list
SPELLED = {"Resicabányai": "Resiczabányai", "Alvinci": "Alvinczi", "Torockói": "Toroczkói", "Oravicabányai": "Oraviczabányai", "Balázsfalvi": "Balázsfalvai", "Felvinci": "Felvinczi", "Verseci": "Verseczi"}
LANDS = ("h:regatul-ungariei", "h:austro-ungaria")


def build(out):
    rows = list(csv.DictReader(open(ROOT / "builders/tables/demeter_1910.csv", encoding="utf-8")))
    index = {p.relative_to(out).as_posix() for p in out.glob("*/*.json")} - {"demeter/1910.json"}
    hungarian = defaultdict(set)
    for path in sorted(index):
        for e in json.loads((out / path).read_text(encoding="utf-8")).get("entities", []):
            if e["level"] == "village": hungarian[e["id"]] |= {plain(n["name"]).replace("-", "") for n in e["names"] if n["lang"] == "hu"}
    lost = [i for r in rows for i in [r["today"], *r["also"].split()] if i not in hungarian]
    if lost: raise SystemExit(f"demeter_1910.csv: not in the other files: {lost}")
    units = {e["id"]: e for e in json.loads((out / "varga/1910.json").read_text(encoding="utf-8"))["entities"]}
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    for r in rows: here[r["today"]].append(r["name"])
    for r in rows:
        county, name = f"h:varmegye-{slug(r['county'])}", SPELLED.get(r["district"], r["district"])
        parent = f"h:jaras-{slug(name)}-{slug(r['county'])}" if name else f"h:varos-{slug(r['name'])}-{slug(r['county'])}"      # a town outside the districts
        for i in (county, parent):
            if i not in units: raise SystemExit(f"demeter_1910.csv: no such unit in Varga's list: {i}")
            entities[i] = units[i]
        up[county, ""].add(parent)
        shared = here[r["today"]]
        up[parent, f"The source lists {' and '.join(shared)}, one place today." if len(shared) > 1 else ""].add(r["today"])
        for i in r["also"].split(): up[parent, f"In the source as a part of {r['name']}."].add(i)
        if len(shared) == 1 and plain(r["name"]).replace("-", "") not in hungarian[r["today"]]:
            entities[r["today"]] = {"id": r["today"], "level": "village", "type": "sat", "names": [{"name": r["name"], "lang": "hu"}]}
    for place in {i for i in here if i.startswith("h:")}:      # no point, so no drawn border says it
        for land in LANDS: up[land, ""].add(place)
    days = {"from": "{}..{}".format(*YEARS_1910[:2]), "to": "{}..{}".format(*YEARS_1910[2:])}
    claims = [{"child": sorted(kids), "parent": p, **days, "src": ["demeter1910"], **({"note": note} if note else {})} for (p, note), kids in sorted(up.items())]
    size = write(out / "demeter/1910.json", {"format": 1, "sources": {"demeter1910": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    print(f"GISta Hungarorum 1910: {len(rows)} settlements, {sum(e['level'] == 'village' for e in entities.values())} new Hungarian names, {size/1e6:.2f} MB")
