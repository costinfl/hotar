"""Counties and seats of Hungary, Transylvania and Bukovina 1815-1849, Transylvania's Kreise 1851-1854 and Bukovina's districts
1868-1918 (HistoGIS, Austrian Academy of Sciences, CC BY 4.0) → site/data/histogis/1815-1918.json and areas.json.

builders/tables/histogis_units.csv says which unit each record is; a unit that is also on OpenHistoricalMap has the same id.
The source's last day is still in force, so `to` is the day after."""
import csv, json
from collections import defaultdict
from datetime import date, timedelta
from across import explain
from areas import inside_of
from common import ROOT, cached, write
from habsburg import unit_of
from ohm_states import simplify
from rohgis_1930 import arcs_of

SOURCE = {"title": "HistoGIS, Austrian Centre for Digital Humanities, Austrian Academy of Sciences", "url": "https://histogis.acdh.oeaw.ac.at", "licence": "CC BY 4.0",
          "licence_url": "https://creativecommons.org/licenses/by/4.0/", "changes": "Settlements placed by their point; borders simplified; names in the language of the unit's time, others added."}
NOTE = "The settlement's point is inside the area drawn by the source."
TYPES = {"szek": "szék", "stuhl": "Stuhl", "distrikt": "Distrikt", "videk": "vidék", "stadt": "Stadt", "kovarvidek": "vidék"}


def build(out, places, ohm_areas):
    entities, grouped, shapes = {}, defaultdict(set), []
    for row in csv.DictReader(open(ROOT / "builders/tables/histogis_units.csv", encoding="utf-8")):
        r = json.loads(cached(f"histogis/{row['id']}.json", f"https://histogis.acdh.oeaw.ac.at/api/tempspatial/{row['id']}/?format=json", pause=1))
        p, unit, kind = r["properties"], row["unit"], row["unit"][2:].split("-")[0]
        geometry = r["geometry"]["coordinates"] if r["geometry"]["type"] == "MultiPolygon" else [r["geometry"]["coordinates"]]
        rings = [[(round(y, 6), round(x, 6)) for x, y in ring] for polygon in geometry for ring in polygon]
        a, b = p["start_date"], (date.fromisoformat(p["end_date"]) + timedelta(1)).isoformat()
        level = "commune" if kind == "stadt" else "district" if kind == "bezirk" else "county"
        names = [{"name": row["name"], "lang": row["lang"]}] + [{"name": row[l], "lang": l} for l in ("ro", "de", "hu") if row[l] and l != row["lang"]]
        entities[unit] = {"id": unit, "level": level, "type": TYPES.get(kind) or unit_of(row["name"])[1], "names": names, "full": True, **({"skips": ["district"]} if kind == "stadt" else {})}
        inside = inside_of(rings)
        grouped[unit, a, b] |= {k for k, point in places.items() if inside(point)}
        # one map at a time: no second outline where OpenHistoricalMap has the unit for these years
        if not any(u == unit and x <= a[:4] and y[:4] >= b[:4] for u, x, y in ohm_areas): shapes.append({"unit": unit, "from": a, "to": b, "level": level, "rings": rings})
    claims = [{"child": sorted(kids), "parent": unit, "from": a, "to": b, "src": ["histogis"], "note": NOTE} for (unit, a, b), kids in sorted(grouped.items())]
    head = {"format": 1, "sources": {"histogis": SOURCE}}
    size = write(out / "histogis/1815-1918.json", head, entities=[entities[u] for u in sorted(entities)], claims=explain(claims))
    arcs, rings = arcs_of(shapes)
    def thin(line):
        line = list(line)
        if line[0] != line[-1]: return simplify(line, 0.0015)
        half = len(line) // 2
        return simplify(line[:half + 1], 0.0015)[:-1] + simplify(line[half:], 0.0015)
    areas = [{"unit": s["unit"], **({"county": s["unit"]} if s["level"] == "county" else {}), "from": s["from"], "to": s["to"], "rings": r} for s, r in zip(shapes, rings)]
    size2 = write(out / "histogis/areas.json", head, arcs=[[[round(y, 4), round(x, 4)] for y, x in thin(a)] for a in arcs], areas=areas)
    print(f"histogis: {len(entities)} units, {sum(map(len, grouped.values()))} settlements placed, {len(areas)} areas with {len(arcs)} arcs, {size/1e6:.1f} + {size2/1e6:.1f} MB")
