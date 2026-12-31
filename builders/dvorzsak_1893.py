"""Communes of Transylvania, Banat, Crișana and Maramureș about 1893, where the book of 1907 has none → site/data/dvorzsak/1893.json.

S. Moldovan and N. Togan (togan_1907.py) list only places with Romanian inhabitants. J. Dvorzsák's gazetteer of 1893 lists every commune of Hungary.
Read from the scan (the method is in docs/sources-1893.md) into builders/tables/dvorzsak_1893.csv, for the places that the book of 1907 does not have:

- county, district: the unit's name in Varga's lists of 1890 and 1900, so that the ids are the same; nr: the commune's number in the district's list;
- commune: its name, the word in brackets put first: "Borzsova (Csik-)" is Csik-Borzsova;
- village: empty for the village that gives the commune its name; else a hamlet that the book puts under it;
- today: the same place in the other files; head: for a hamlet, the village of its commune, where that commune is in the file of 1907;
- match: name; by hand; part (now more than one village)."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, plain, slug, write

# The preface is of 2 April 1893; the communes are those of the census of 31 December 1890, with the changes since. The next lists are of 1900 and later.
UNIT = {"from": "1891-01-01..1893-04-02", "to": "1893-04-03..1900-12-30", "src": ["dvorzsak1893"]}
VILLAGE = {**UNIT, "to": "1893-04-03..1918-11-30"}
SOURCE = {
    "title": "Dvorzsák János, Magyarország helységnévtára tekintettel a közigazgatási, népességi és hitfelekezeti viszonyokra, vol. II, Budapest 1893",
    "url": "https://archive.org/details/magyarorszghel01dvor", "credit": "Dvorzsák János",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only the communes that the book of 1907 does not have, with their district and county, were read; places matched to today's by name and position. Names of districts and counties as in Varga's lists. 2 April 1893, the date of the preface, stands for the book.",
}
# Bodzaforduló, Bodzavám and Szita-Bodza were joined after 1900 into one commune, Magyarbodza (Buzăul-ungar in the book of 1907)
JOINED = {"siruta:63599", "siruta:42192", "siruta:63697"}
LANDS = ("h:regatul-ungariei", "h:austro-ungaria")


def build(out):
    rows = list(csv.DictReader(open(ROOT / "builders/tables/dvorzsak_1893.csv", encoding="utf-8")))
    def read(path): return json.loads((out / path).read_text(encoding="utf-8"))
    names = defaultdict(set)
    for path in ("rohgis/1904.json", "wikidata/today.json", "tablou/1931.json", "census/1956.json", "rowiki/1950.json"):
        for e in read(path)["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]).replace("-", "") for n in e["names"] if n["lang"] in ("hu", "ro")}
    lost = [r["today"] for r in rows if r["today"] not in names]
    if lost: raise SystemExit(f"dvorzsak_1893.csv: not in the other files: {lost}")
    togan = read("togan/1907.json")
    kinds = {e["id"]: e["type"] for e in togan["entities"] if e["level"] == "commune"}
    of = {k: c["parent"] for c in togan["claims"] if c["parent"] in kinds for k in c["child"]}
    units = {e["id"] for e in read("varga/1880-1900.json")["entities"]}
    here = {r["today"] for r in rows if not r["village"]}
    if here & set(of) != JOINED: raise SystemExit(f"dvorzsak_1893.csv: has a commune in 1907: {sorted(here & set(of) ^ JOINED)}")

    entities, up = {}, defaultdict(set)
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "hu"}], **more}); return id_
    twice = Counter((r["commune"], r["county"]) for r in rows if not r["village"])
    communes = {}
    for r in rows:
        county = unit(f"h:varmegye-{slug(r['county'])}", "county", "vármegye", r["county"] + " vármegye", full=True)
        district = unit(f"h:jaras-{slug(r['district'])}-{slug(r['county'])}", "district", "járás", r["district"] + " járás", full=True)
        if not {county, district} <= units: raise SystemExit(f"dvorzsak_1893.csv: no such unit in 1890 or 1900: {r['district']}, {r['county']}")
        up[county, "", False].add(district)
        if r["head"]: commune = unit(of[r["head"]], "commune", kinds[of[r["head"]]], r["commune"])      # the same commune as in 1907
        else:
            commune = f"h:kozseg-{slug(r['commune'])}-" + (f"{slug(r['district'])}-" if twice[r["commune"], r["county"]] > 1 else "") + slug(r["county"])
            if commune in kinds: commune += "-1893"      # another commune of that name in 1907
            if not r["village"] and commune in communes: raise SystemExit(f"dvorzsak_1893.csv: twice {commune}")
            communes[unit(commune, "commune", "comună", r["commune"])] = True
        up[district, "", False].add(commune)
        name = r["village"] or r["commune"]
        if plain(name).replace("-", "") not in names[r["today"]]: unit(r["today"], "village", "sat", name)
        up[commune, f"The book lists {name}, which is more than one village today." if r["match"] == "part" else "", True].add(r["today"])
    for place in sorted({r["today"] for r in rows if r["today"].startswith("h:")}):      # no point, so no drawn border says it
        for land in LANDS: up[land, "", True].add(place)
    claims = [{"child": sorted(kids), "parent": p, **(VILLAGE if low else UNIT), **({"note": note} if note else {})} for (p, note, low), kids in up.items()]
    for c in [c for c in claims if JOINED & set(c["child"])]: c["to"] = "1893-04-03..1907-12-30"
    size = write(out / "dvorzsak/1893.json", {"format": 1, "sources": {"dvorzsak1893": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    print(f"communes 1893: {len(communes)}, {sum(bool(r['village']) for r in rows)} hamlets, {size/1e6:.2f} MB")
