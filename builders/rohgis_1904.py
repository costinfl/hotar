"""Old Kingdom settlements of 1904-1913 with their 1904 commune (RoHGIS, CC BY 4.0) → site/data/rohgis/1904.json.

rd_c is the 1904 commune: two digits for the county, three for the commune; 00 means that no commune was found. The file
has no commune names (the dictionary gives them) and no plasă. The type column is "tip", not "categ" as documented."""
import csv, io
from collections import defaultdict
from common import ROOT, cached, slug, write

URL = "https://gitlab.com/m8ro/rohgis/-/raw/master/date_geografice/rohgis_setro_0413.csv"
COUNTIES = {c["code"]: c["name"] for c in csv.DictReader(open(ROOT / "builders/tables/counties_1904.csv", encoding="utf-8"))}
YEAR = {"from": "1904-01-01", "to": "1905-01-01", "fromAttested": True, "toAttested": True, "src": ["rohgis"]}
SOURCE = {
    "title": "RoHGIS, Baza de date geospațiale a așezărilor din Vechiul Regat, 1904–1913",
    "url": "https://rohgis.ro", "file": "https://gitlab.com/m8ro/rohgis", "licence": "CC BY 4.0",
    "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "changes": "Converted from CSV; commune codes turned into dated claims for 1904.",
}


ALONE = "The source gives the commune only a code. It is named here after its one settlement."


def load():
    rows = list(csv.DictReader(io.StringIO(cached("rohgis/rohgis_setro_0413.csv", URL, tries=8).decode("utf-8-sig"))))
    for r in rows:
        r["id"] = "rohgis:" + r["rd_a"]
        r["coord"] = [float(r["lat"]), float(r["long"])] if r["lat"] and r["long"] else None
        r["county"] = r["rd_c"][:2] if r["rd_c"][:2] in COUNTIES else None
        r["commune"] = f"rohgis:c{r['rd_c']}" if r["county"] else None
    return rows


def county_id(code): return "h:judet-" + slug(COUNTIES[code])


def build(out, rows=None, linked=()):
    """`linked`: communes that have their name from the dictionary."""
    rows, communes, counties = rows or load(), defaultdict(list), defaultdict(set)
    entities = [{"id": county_id(c), "level": "county", "type": "județ", "names": [{"name": n, "lang": "ro"}]} for c, n in COUNTIES.items()]
    for r in rows:
        if r["commune"]:
            communes[r["commune"]].append(r["id"]); counties[r["county"]].add(r["commune"])
        entity = {"id": r["id"], "level": "village", "type": "oraș" if r["tip"] == "06" else "sat",
                  "names": [{"name": n.strip(), "lang": "ro"} for n in [r["nume"], *r["nume_alt"].split(",")] if n.strip()]}
        if r["coord"]: entity["coord"] = r["coord"]
        entities.append(entity)
    name = {r["id"]: r["nume"] for r in rows}
    alone = {c: name[v[0]] for c, v in communes.items() if len(v) == 1 and c not in linked}      # a commune of one settlement has its name
    entities += [{"id": c, "level": "commune", "type": "comună", "names": [{"name": alone[c], "lang": "ro"}] if c in alone else [], "code": c[-5:]} for c in sorted(communes)]
    claims = [{"child": sorted(v), "parent": c, **YEAR, **({"note": ALONE} if c in alone else {})} for c, v in sorted(communes.items())]
    claims += [{"child": sorted(v), "parent": county_id(c), **YEAR} for c, v in sorted(counties.items())]
    size = write(out / "rohgis/1904.json", {"format": 1, "sources": {"rohgis": SOURCE}}, entities=entities, claims=claims)
    print(f"rohgis: {len(rows)} settlements, {len(communes)} communes, {len(alone)} named after their one settlement, {sum(not r['commune'] for r in rows)} without a commune, {size/1e6:.1f} MB")
    return rows


if __name__ == "__main__":
    build(ROOT / "site/data")
