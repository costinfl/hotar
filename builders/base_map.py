"""Rivers, lakes and coast without modern borders or labels (Natural Earth, public domain) → site/data/base/water.json."""
import json
from common import ROOT, cached, write
from ohm_states import BOX, simplify

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
LAYERS = {"river": ["ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe"], "coast": ["ne_10m_coastline"], "lake": ["ne_10m_lakes", "ne_10m_lakes_europe"]}
SOURCE = {"title": "Natural Earth", "url": "https://www.naturalearthdata.com", "licence": "public domain", "changes": "Clipped and simplified."}


def runs(geometry):
    kind, c = geometry["type"], geometry["coordinates"]
    return [c] if kind == "LineString" else c if kind in ("MultiLineString", "Polygon") else [ring for polygon in c for ring in polygon]


def build(out):
    lines = []
    for kind, names in LAYERS.items():
        for name in names:
            for f in json.loads(cached(f"base/{name}.geojson", f"{URL}{name}.geojson", pause=0))["features"]:
                if not f["geometry"]: continue
                for run in runs(f["geometry"]):
                    part = []
                    for x, y, *_ in run + [[None, None]]:
                        if x is not None and BOX[0] <= y <= BOX[2] and BOX[1] <= x <= BOX[3]: part.append((y, x)); continue
                        if len(part) > 1: lines.append({"kind": kind, "line": [[round(a, 3), round(b, 3)] for a, b in simplify(part, 0.003)]})
                        part = []
    size = write(out / "base/water.json", {"format": 1, "sources": {"naturalearth": SOURCE}}, lines=lines)
    print(f"base: {len(lines)} lines, {size/1e6:.2f} MB")


if __name__ == "__main__":
    build(ROOT / "site/data")
