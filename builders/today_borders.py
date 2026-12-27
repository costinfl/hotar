"""Today's borders of Romania and its neighbours → site/data/ohm/borders-today.json and base/today.json.

They are on the map on every date, as a solid line, so that no border of the past can be taken for a claim about the present.

- Around Romania: the borders of borders-1913.json that are still in force (OpenHistoricalMap), so that they lie exactly on the lines of the
  past. The parts at sea (territorial waters) are left out.
- The rest of the neighbours' shapes: Natural Earth. Its default file draws who holds a territory. Here the borders are those that the General
  Assembly of the United Nations upheld (resolution 68/262: Crimea is in Ukraine), from Natural Earth's version for Ukraine. Transnistria is in
  Moldova in both. That version has no line between Serbia and Kosovo, whose status is disputed; the line is added from the default file as
  `disputed` and drawn with dots: the map takes no side."""
import json
from collections import defaultdict
from abroad import STATES as ABROAD
from common import cached, write
from ohm_states import BOX, simplify

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
SHAPES = {"Romania", "Hungary", "Serbia", "Bulgaria", "Ukraine", "Moldova"}
NEAR = 0.08          # degrees: where OpenHistoricalMap has the same border, Natural Earth's coarser line is left out
SOURCE = {"title": "Natural Earth", "url": "https://www.naturalearthdata.com", "licence": "public domain", "changes": "Borders of six states, joined to those of OpenHistoricalMap; simplified."}
LABELS = [  # names of the page's languages; where the map writes them
    ({"ro": "România", "hu": "Románia", "de": "Rumänien", "en": "Romania", "tr": "Romanya", "crh": "Romaniya", "rmy": "Rumuniya", "he": "רומניה"}, [46.2, 22.9]),
    ({"ro": "Ungaria", "hu": "Magyarország", "de": "Ungarn", "en": "Hungary", "tr": "Macaristan", "crh": "Macaristan", "rmy": "Ungariya", "he": "הונגריה"}, [46.75, 19.9]),
    ({"ro": "Serbia", "hu": "Szerbia", "de": "Serbien", "en": "Serbia", "tr": "Sırbistan", "crh": "Sırbistan", "rmy": "Serbiya", "he": "סרביה"}, [44.0, 20.9]),
    (ABROAD["h:bulgaria"], [42.5, 25.2]), (ABROAD["h:ucraina"], [49.2, 30.6]), (ABROAD["h:moldova"], [46.3, 28.75]),
]


def rings(feature):
    g = feature["geometry"]
    return [r for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]) for r in p]


def borders(features):
    """{pair of states: set of edges}: an edge that two states share is a border, one of a single state is a coast."""
    owners = defaultdict(set)
    for f in features:
        for r in rings(f):
            for a, b in zip(r, r[1:]): owners[frozenset(((a[1], a[0]), (b[1], b[0])))].add(f["properties"]["NAME"])
    out = defaultdict(set)
    for edge, who in owners.items():
        if len(edge) == 2: out[tuple(sorted(who))].add(edge)
    return out


def chains(edges):
    """The edges as lines, each as long as it can be."""
    at = defaultdict(set)
    for e in edges:
        for p in e: at[p].add(e)
    left, out = set(edges), []
    def walk(p):
        line = [p]
        while nexts := sorted((e for e in at[p] if e in left), key=sorted):
            left.discard(nexts[0]); p = next(q for q in nexts[0] if q != p); line.append(p)
        return line
    for p in sorted(at, key=lambda q: (len(at[q]) == 2, q)):
        while any(e in left for e in at[p]): out.append(walk(p))
    return out


class Points:
    """Which of many points is the nearest to one, within NEAR."""
    def __init__(self, points):
        self.cells = defaultdict(list)
        for p in points: self.cells[int(p[0] / NEAR), int(p[1] / NEAR)].append(p)
    def nearest(self, p):
        i, j = int(p[0] / NEAR), int(p[1] / NEAR)
        found = [((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2, q) for a in (-1, 0, 1) for b in (-1, 0, 1) for q in self.cells[i + a, j + b]]
        return min(found)[1] if found and min(found)[0] <= NEAR ** 2 else None


def dense(line, step=0.01):
    for (a, b), (c, d) in zip(line, line[1:]):
        n = int(max(abs(c - a), abs(d - b)) / step) + 1
        for k in range(n + 1): yield (a + (c - a) * k / n, b + (d - b) * k / n)


def build(out):
    get = lambda name: json.loads(cached(f"base/{name}.geojson", f"{URL}{name}.geojson", pause=0))["features"]
    upheld, held = get("ne_10m_admin_0_countries_ukr"), get("ne_10m_admin_0_countries")
    pairs = borders(upheld)
    past = json.loads((out / "ohm/borders-1913.json").read_text(encoding="utf-8"))

    land = Points([p for who, edges in pairs.items() if set(who) & SHAPES and len(who) > 1 for e in edges for p in dense(sorted(e))])
    around = []
    for l in past["lines"]:
        part = []
        if "to" in l: continue
        for p in l["line"] + [None]:
            if p and land.nearest(p): part.append(p); continue
            if len(part) > 1: around.append({"kind": "border", "line": part})
            part = []
    drawn = Points([p for l in around for p in dense(l["line"])])
    rest = []
    def add(kind, edges):
        for line in chains({e for e in edges if not all(drawn.nearest(p) for p in e)}):
            line = simplify(line, 0.004) if line[0] != line[-1] else simplify(line[:len(line) // 2 + 1], 0.004)[:-1] + simplify(line[len(line) // 2:], 0.004)
            if kind != "coast": line = [q for q in (drawn.nearest(line[0]),) if q] + line + [q for q in (drawn.nearest(line[-1]),) if q]
            rest.append({"kind": kind, "line": [[round(a, 3), round(b, 3)] for a, b in line]})
    for who, edges in sorted(pairs.items()):
        if not set(who) & SHAPES: continue
        if len(who) > 1: add("border", edges)
        else: add("coast", {e for e in edges if not all(BOX[0] <= y <= BOX[2] and BOX[1] <= x <= BOX[3] for y, x in e)})       # base/water.json has the coast there
    add("disputed", borders(held)[("Kosovo", "Serbia")])

    a = write(out / "ohm/borders-today.json", {"format": 1, "sources": past["sources"]}, lines=around)
    b = write(out / "base/today.json", {"format": 1, "sources": {"naturalearth": SOURCE}}, lines=rest,
              labels=[{"names": [{"name": n, "lang": l} for l, n in names.items()], "at": at} for names, at in LABELS])
    print(f"today's borders: {len(around)} lines around Romania, {len(rest)} beyond, {(a + b)/1e6:.2f} MB")


if __name__ == "__main__":
    from common import ROOT
    build(ROOT / "site/data")
