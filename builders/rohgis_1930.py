"""Counties, plăși and towns of 1930 with their areas (RoHGIS, CC BY 4.0) → site/data/rohgis/1930.json and 1930-areas.json.

The layer plasi_interb has 494 areas. "Rang" II (322) are plăși; "Rang" III (172) are the towns, which were outside the
plăși: their populations add up to the urban population of each county, not to the rural one. So a town is a commune-level
unit directly in its county, and a place inside it has no plasă.

The population columns are not used: several values are copied from the neighbour (Câmpina, Mangalia/Medgidia, Zimnicea)."""
import sqlite3, struct
from collections import Counter, defaultdict
from math import cos, hypot, radians
from common import STORE, cached, slug, write
from ohm_states import simplify
from stereo70 import to_wgs84

URL = "https://gitlab.com/m8ro/rohgis/-/raw/master/date_geografice/date_rohgis_v01.gpkg"
FILE = "rohgis/date_rohgis_v01.gpkg"
YEAR = {"from": "1930-01-01", "to": "1931-01-01", "fromAttested": True, "toAttested": True, "src": ["rohgis1930"]}
SOURCE = {
    "title": "RoHGIS, Județele și plășile din Regatul României, 1930", "url": "https://rohgis.ro", "file": "https://gitlab.com/m8ro/rohgis",
    "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "changes": "Areas converted to WGS84 and simplified; settlements placed by their point.",
}
INSIDE = "The settlement's point is inside the area drawn by the source."
CLOSE = "The settlement's point is less than 500 m from the edge of the area, so the neighbouring unit is possible."
EDGE = "The settlement's point is just outside the area drawn by the source (less than 1 km)."


def polygons(blob):
    """GeoPackage geometry → a list of polygons, each a list of rings of (east, north)."""
    at = 8 + [0, 32, 48, 48, 64][(blob[3] >> 1) & 7]
    def read(at):
        end = "<" if blob[at] else ">"
        kind, count = struct.unpack_from(end + "II", blob, at + 1)
        at += 9
        if kind == 6:
            out = []
            for _ in range(count):
                part, at = read(at); out += part
            return out, at
        if kind != 3: raise ValueError(f"geometry type {kind}")
        rings = []
        for _ in range(count):
            n = struct.unpack_from(end + "I", blob, at)[0]; at += 4
            v = struct.unpack_from(f"{end}{2 * n}d", blob, at); at += 16 * n
            rings.append(list(zip(v[::2], v[1::2])))
        return [rings], at
    return read(at)[0]


def load():
    """[{id, name, county, town, rings}] and {county: directorate}"""
    cached(FILE, URL, tries=8)
    db = sqlite3.connect(f"file:{STORE / FILE}?mode=ro", uri=True)
    counties = dict(db.execute('SELECT "Nume", "Directorat" FROM jud_interb'))
    units = []
    for name, county, rank, geom in db.execute('SELECT "Nume", "Județ", "Rang", geom FROM plasi_interb ORDER BY "Județ", "Rang", "Nume"'):
        if rank not in ("II", "III") or county not in counties: raise SystemExit(f"plasi_interb has changed: {name}, {county}, {rank}")
        kind = "oras" if rank == "III" else "plasa"
        units.append({"id": f"h:{kind}-{slug(name)}-{slug(county)}", "name": name, "county": county, "town": rank == "III", "rings": [r for p in polygons(geom) for r in p]})
    if len({u["id"] for u in units}) != len(units): raise SystemExit("two units of 1930 have one id")
    return units, counties


def arcs_of(units):
    """Borders cut where three units meet, so that neighbours share a line and stay together when it is simplified.
    Gives the arcs (lists of points) and, for each unit, its rings as arc numbers (~n is arc n backwards)."""
    sides = defaultdict(set)
    for i, u in enumerate(units):
        for ring in u["rings"]:
            for a, b in zip(ring, ring[1:]): sides[min(a, b), max(a, b)].add(i)
    around = defaultdict(set)
    for (a, b), who in sides.items():
        for p in (a, b): around[p].add(frozenset(who))
    node = {p for p, kinds in around.items() if len(kinds) > 1}
    arcs, number, rings_of = [], {}, []
    for u in units:
        rings = []
        for ring in u["rings"]:
            points = ring[:-1]
            starts = [i for i, p in enumerate(points) if p in node]
            if not starts:
                i = points.index(min(points)); starts = [i]           # a unit inside another one: one closed line
            out = []
            for a, b in zip(starts, starts[1:] + [starts[0] + len(points)]):
                line = tuple(points[k % len(points)] for k in range(a, b + 1))
                if line in number: out.append(number[line])
                elif line[::-1] in number: out.append(~number[line[::-1]])
                else: number[line] = len(arcs); out.append(len(arcs)); arcs.append(line)
            rings.append(out)
        rings_of.append(rings)
    return arcs, rings_of


def thin(line, metres=120):
    """Simplified; a closed line is cut in two first, so that it keeps its shape."""
    if line[0] != line[-1]: return simplify(list(line), metres)
    far = max(range(len(line)), key=lambda i: hypot(line[i][0] - line[0][0], line[i][1] - line[0][1]))
    return simplify(list(line[:far + 1]), metres)[:-1] + simplify(list(line[far:]), metres)


class Finder:
    """Which unit a WGS84 point is in, on the full borders, and how far it is from the closest edge (metres)."""
    CELL = 0.02

    def __init__(self, units):
        self.units, self.bands, self.grid = units, defaultdict(list), defaultdict(set)
        done = {}
        for i, u in enumerate(units):
            for ring in u["rings"]:
                points = []
                for p in ring:
                    if p not in done: done[p] = to_wgs84(*p)
                    points.append(done[p])
                for (y1, x1), (y2, x2) in zip(points, points[1:]):
                    for band in range(int(min(y1, y2) * 50), int(max(y1, y2) * 50) + 1): self.bands[band].append((y1, x1, y2, x2, i))
                    for cy in range(int(min(y1, y2) / self.CELL), int(max(y1, y2) / self.CELL) + 1):
                        for cx in range(int(min(x1, x2) / self.CELL), int(max(x1, x2) / self.CELL) + 1): self.grid[cy, cx].add((y1, x1, y2, x2, i))
        self.wgs = done

    def at(self, point):
        y, x = point
        crossed = Counter(i for y1, x1, y2, x2, i in self.bands[int(y * 50)] if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
        return next((i for i, n in crossed.items() if n % 2), None)

    def edges(self, point):
        """{unit: metres to its edge}, for the units within about 1.5 km."""
        y, x = point
        kx, ky = 111200 * cos(radians(y)), 111200
        out = {}
        cy, cx = int(y / self.CELL), int(x / self.CELL)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for y1, x1, y2, x2, i in self.grid.get((cy + dy, cx + dx), ()):
                    ax, ay, bx, by = (x1 - x) * kx, (y1 - y) * ky, (x2 - x) * kx, (y2 - y) * ky
                    size = (bx - ax) ** 2 + (by - ay) ** 2
                    t = max(0, min(1, -(ax * (bx - ax) + ay * (by - ay)) / size)) if size else 0
                    d = hypot(ax + t * (bx - ax), ay + t * (by - ay))
                    if d < out.get(i, 1e9): out[i] = d
        return out

    def place(self, point):
        """(unit, note) or (None, None)"""
        here, edges = self.at(point), self.edges(point)
        if here is not None: return here, CLOSE if any(d < 500 for i, d in edges.items() if i != here) else INSIDE
        close = min(edges.items(), key=lambda e: e[1], default=(None, 1e9))
        return (close[0], EDGE) if close[1] < 1000 else (None, None)


def build(out, places, units, counties, finder):
    """places: {id: point}"""
    entities = [{"id": "h:regatul-romaniei", "level": "state", "type": "stat", "names": [{"name": "Regatul României", "lang": "ro"}]}]
    county_id, region_id = lambda c: "h:judet-" + slug(c), lambda d: "h:directorat-" + slug(d)
    entities += [{"id": region_id(d), "level": "region", "type": "directorat", "names": [{"name": d, "lang": "ro"}]} for d in sorted(set(counties.values()))]
    entities += [{"id": county_id(c), "level": "county", "type": "județ", "names": [{"name": c, "lang": "ro"}]} for c in sorted(counties)]
    entities += [{"id": u["id"], "level": "commune" if u["town"] else "district", "type": "oraș" if u["town"] else "plasă", "names": [{"name": u["name"], "lang": "ro"}], **({"skips": ["district"]} if u["town"] else {})} for u in units]
    inside, missing = defaultdict(list), []
    for place, point in sorted(places.items()):
        i, note = finder.place(point)
        if i is None: missing.append(place)
        else: inside[units[i]["id"], note].append(place)
    claims = [{"child": kids, "parent": unit, **YEAR, "note": note} for (unit, note), kids in sorted(inside.items())]
    up = defaultdict(list)
    for u in units: up[county_id(u["county"])].append(u["id"])
    for c, d in sorted(counties.items()): up[region_id(d)].append(county_id(c))
    up["h:regatul-romaniei"] = [region_id(d) for d in sorted(set(counties.values()))]
    claims += [{"child": sorted(kids), "parent": parent, **YEAR} for parent, kids in up.items()]
    head = {"format": 1, "sources": {"rohgis1930": SOURCE}}
    size = write(out / "rohgis/1930.json", head, entities=entities, claims=claims)

    arcs, rings = arcs_of(units)
    lines = [[[round(v, 4) for v in finder.wgs[p]] for p in thin(a)] for a in arcs]
    areas = [{"unit": u["id"], "county": county_id(u["county"]), "from": YEAR["from"], "to": YEAR["to"], "rings": r} for u, r in zip(units, rings)]
    size2 = write(out / "rohgis/1930-areas.json", {**head, "rim": "state"}, arcs=lines, areas=areas)
    count = Counter(note for (_, note), kids in inside.items() for _ in kids)
    print(f"rohgis 1930: {len(counties)} counties, {sum(not u['town'] for u in units)} plăși, {sum(u['town'] for u in units)} towns, {len(arcs)} arcs with {sum(map(len, lines))} points; "
          f"{len(places)} places: {count[INSIDE]} inside, {count[CLOSE]} close to an edge, {count[EDGE]} just outside, {len(missing)} not in any: {missing[:8]}; {size/1e6:.1f} + {size2/1e6:.1f} MB")
    return missing
