"""Phase 0 data trial. Writes trial/results.json; trial/REPORT.md explains it.

For five areas: what Wikidata knows about their villages, and which dated borders (OpenHistoricalMap, RoHGIS) contain
those villages in sample years. Nothing downloaded is kept, only counts and unit names.
"""
import collections, io, json, re, time, traceback, unicodedata, urllib.parse, zipfile
import numpy as np
from common import AREAS, YEARS, fetch, sparql

R = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "wikidata": {}, "ohm": {}, "rohgis": {}, "errors": []}
LANGS = "ro hu de en uk ru bg sr sk pl cs tr crh gag yi he rue hy el la mo".split()
SAMPLE = 60   # villages per area tested against the borders


def guarded(name, f, *args):
    started = time.time()
    try:
        print("==", name, flush=True)
        return f(*args)
    except Exception:
        R["errors"].append(f"{name}: {traceback.format_exc().strip().splitlines()[-1][:400]}")
        print(traceback.format_exc()[-1500:], flush=True)
    finally:
        R.setdefault("seconds", {})[name] = round(time.time() - started)
        json.dump(R, open("trial/results.json", "w"), ensure_ascii=False, indent=1)


def qid(uri): return uri.rsplit("/", 1)[-1]
def latin(text): return all("LATIN" in unicodedata.name(c, "") for c in text if c.isalpha())
def fold(text): return "".join(c for c in unicodedata.normalize("NFD", text) if c.isalnum()).casefold()


def batches(ids, size=200):
    ids = sorted(ids)
    for k in range(0, len(ids), size):
        yield "VALUES ?item { " + " ".join("wd:" + i for i in ids[k:k + size]) + " }"


def wikidata(area, unit):
    # small queries: everything inside the unit with its classes, then which classes are settlements, then batches
    types = collections.defaultdict(set)
    for r in sparql(f"SELECT ?item ?type WHERE {{ ?item wdt:P131+ wd:{unit} . ?item wdt:P31 ?type }}"):
        types[qid(r["type"])].add(qid(r["item"]))
    settled = set()
    for values in batches(types):
        settled |= {qid(r["item"]) for r in sparql(f"SELECT DISTINCT ?item WHERE {{ {values} ?item wdt:P279* wd:Q486972 }}")}
    v = {i: {"coord": None, "names": {}, "parents": [], "ended": False} for t in settled for i in types[t]}
    langs = ",".join(f'"{l}"' for l in LANGS)
    for values in batches(v):
        for r in sparql(f"SELECT ?item ?coord ?end WHERE {{ {values} OPTIONAL {{ ?item wdt:P625 ?coord }} OPTIONAL {{ ?item wdt:P576 ?end }} }}"):
            e = v[qid(r["item"])]
            m = re.match(r"(?i)\s*point\s*\(\s*([-\d.eE]+)\s+([-\d.eE]+)", r.get("coord", ""))
            if m: e["coord"] = (float(m[2]), float(m[1]))
            e["ended"] |= "end" in r
        for r in sparql(f"SELECT ?item ?name WHERE {{ {values} {{ ?item rdfs:label ?name }} UNION {{ ?item skos:altLabel ?name }} FILTER(LANG(?name) IN ({langs})) }}"):
            v[qid(r["item"])]["names"].setdefault(r["name@"], set()).add(r["name"])
        for r in sparql(f"SELECT ?item ?parent ?from ?to WHERE {{ {values} ?item p:P131 ?s . ?s ps:P131 ?parent . OPTIONAL {{ ?s pq:P580 ?from }} OPTIONAL {{ ?s pq:P582 ?to }} }}"):
            v[qid(r["item"])]["parents"].append((qid(r["parent"]), r.get("from", "")[:10], r.get("to", "")[:10]))
    dated = [e for e in v.values() if any(f or t for _, f, t in e["parents"])]
    ended = [e for e in v.values() if any(t for _, _, t in e["parents"])]
    def covers(e, y): return any((f or t) and (not f or f[:4] <= str(y)) and (not t or t[:4] > str(y)) for _, f, t in e["parents"])
    def other(e):
        own = {fold(n) for n in e["names"].get("ro", ())}
        return any(latin(n) and fold(n) not in own for l, ns in e["names"].items() if l not in ("ro", "en") for n in ns)
    R["wikidata"][area] = {
        "qid": unit, "settlements": len(v), "with_coordinates": sum(1 for e in v.values() if e["coord"]),
        "no_longer_exist": sum(e["ended"] for e in v.values()), "with_another_latin_name": sum(other(e) for e in v.values()),
        "with_non_latin_name": sum(any(not latin(n) for ns in e["names"].values() for n in ns) for e in v.values()),
        "by_language": {l: sum(l in e["names"] for e in v.values()) for l in LANGS if any(l in e["names"] for e in v.values())},
        "with_dated_parent": len(dated), "with_past_parent": len(ended),
        "dated_parent_in_year": {str(y): sum(covers(e, y) for e in v.values()) for y in YEARS},
        "commonest_start_dates": collections.Counter(f for e in v.values() for _, f, _ in e["parents"] if f).most_common(6),
    }
    print(json.dumps(R["wikidata"][area], ensure_ascii=False), flush=True)
    placed = sorted((q, e["coord"]) for q, e in v.items() if e["coord"])
    return [p for p in placed[::max(1, len(placed) // SAMPLE)]][:SAMPLE]


def edges(lines):
    """Lists of (lat, lon) → one array of segments."""
    parts = [np.hstack([a[:-1], a[1:]]) for a in (np.asarray(l, float) for l in lines) if len(a) > 1]
    return np.vstack(parts) if parts else np.empty((0, 4))


def inside(segments, lat, lon):
    """Even-odd test over unordered segments, along two rays; None when they disagree (the border is not closed)."""
    y1, x1, y2, x2 = segments.T
    with np.errstate(divide="ignore", invalid="ignore"):
        east = np.count_nonzero(((y1 > lat) != (y2 > lat)) & (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1))
        north = np.count_nonzero(((x1 > lon) != (x2 > lon)) & (lat < (y2 - y1) * (lon - x1) / (x2 - x1) + y1))
    return east % 2 == 1 if east % 2 == north % 2 else None


def ohm(points):
    url = "https://overpass-api.openhistoricalmap.org/api/interpreter"
    def ask(q): return json.loads(fetch(url, urllib.parse.urlencode({"data": q}).encode()))["elements"]
    rels = ask('[out:json][timeout:280];relation["boundary"="administrative"](43.3,20.2,48.7,30.5);out tags bb;')
    want = {r["id"]: r for r in rels if r["tags"].get("admin_level") in "2 3 4 5 6 7 8".split()
            and (r["tags"].get("end_date") or "9999") >= "1775" and not str(r["tags"].get("end_date", "")).startswith("-")}
    R["ohm"]["relations"] = len(rels)
    R["ohm"]["relations_from_1775"] = dict(collections.Counter(r["tags"]["admin_level"] for r in want.values()))
    R["ohm"]["licence_tags"] = dict(collections.Counter(r["tags"].get("license", "(none: CC0)") for r in want.values()))
    def boxed(b, lat, lon): return b["minlat"] <= lat <= b["maxlat"] and b["minlon"] <= lon <= b["maxlon"]
    hit = [i for i, r in want.items() if any(boxed(r["bounds"], *c) for ps in points.values() for _, c in ps)]
    R["ohm"]["tested"] = len(hit)
    holds, broken = collections.defaultdict(list), collections.Counter()
    for k in range(0, len(hit), 25):
        time.sleep(3)
        for r in ask(f'[out:json][timeout:280];relation(id:{",".join(map(str, hit[k:k + 25]))});out geom;'):
            seg = edges([[(n["lat"], n["lon"]) for n in m.get("geometry") or [] if n] for m in r.get("members", [])
                         if m["type"] == "way" and m.get("role") in ("outer", "inner", "")])
            for area, ps in points.items():
                for q, (lat, lon) in ps:
                    if not boxed(r["bounds"], lat, lon): continue
                    is_in = inside(seg, lat, lon)
                    if is_in is None: broken[r["id"]] += 1
                    elif is_in: holds[(area, q)].append(r["id"])
        print(k, "of", len(hit), flush=True)
    R["ohm"]["not_closed"] = [f"{i} {want[i]['tags'].get('name')} {want[i]['tags'].get('start_date')}–{want[i]['tags'].get('end_date')}" for i in broken]
    R["ohm"]["areas"] = {}
    for area, ps in points.items():
        table = {}
        for y in YEARS:
            day, levels = f"{y}-07-01", collections.defaultdict(collections.Counter)
            for q, _ in ps:
                for i in holds[(area, q)]:
                    t = want[i]["tags"]
                    if (t.get("start_date") or "0000") <= day < (t.get("end_date") or "9999"):
                        levels[t["admin_level"]][t.get("name", "?")] += 1
            table[str(y)] = {l: dict(c.most_common(4)) for l, c in sorted(levels.items())}
        R["ohm"]["areas"][area] = {"villages": len(ps), "years": table}


def rohgis(points):
    for number in (29579, 29576, 29573):
        body = fetch(f"http://geo-spatial.org/vechi/file_download/{number}")
        name = str(number)
        if body[:2] == b"PK":
            z = zipfile.ZipFile(io.BytesIO(body)); name = next(n for n in z.namelist() if n.lower().endswith("json")); body = z.read(name)
        g = json.loads(body.decode("utf-8-sig"))
        crs = (g.get("crs") or {}).get("properties", {}).get("name", "")
        entry = R["rohgis"][name] = {"file": number, "features": len(g["features"]), "geometry": g["features"][0]["geometry"]["type"], "crs": crs,
                                     "example": {k: v for k, v in g["features"][0]["properties"].items()}}
        def rings(geo): return [r for p in ([geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]) for r in p] if "Polygon" in geo["type"] else []
        shapes = [(f["properties"], edges([[(c[1], c[0]) for c in r] for r in rings(f["geometry"])])) for f in g["features"] if f["geometry"]]
        first = next((s for _, s in shapes if len(s)), None)
        if first is None: continue
        move = lambda lat, lon: (lat, lon)
        if abs(first[0][0]) > 90:
            import pyproj
            code = "EPSG:3857" if "3857" in crs else "EPSG:4284" if "4284" in crs else "EPSG:3844" if "3844" in crs else "EPSG:31700"
            entry["read_as"] = code
            t = pyproj.Transformer.from_crs("EPSG:4326", code, always_xy=True)
            move = lambda lat, lon: t.transform(lon, lat)[::-1]
        entry["areas"] = {}
        for area, ps in points.items():
            c = collections.Counter()
            for _, (lat, lon) in ps:
                y, x = move(lat, lon)
                hits = [" / ".join(str(v) for k, v in p.items() if isinstance(v, str))[:70] for p, s in shapes if inside(s, y, x)]
                c[" + ".join(hits) or "(none)"] += 1
            entry["areas"][area] = dict(c.most_common(12))
        y, x = move(44.8267, 26.494)
        entry["Sălciile"] = [p for p, s in shapes if inside(s, y, x)]


def salciile():
    rows = sparql("""SELECT ?item ?type ?parent ?parentName ?from ?to ?siruta WHERE { VALUES ?name { "Sălciile"@ro "Comuna Sălciile, Prahova"@ro "Sălciile, Prahova"@ro }
      ?item rdfs:label ?name . OPTIONAL { ?item wdt:P31/rdfs:label ?type FILTER(LANG(?type)="en") } OPTIONAL { ?item wdt:P843 ?siruta }
      OPTIONAL { ?item p:P131 ?s . ?s ps:P131 ?parent . OPTIONAL { ?parent rdfs:label ?parentName FILTER(LANG(?parentName)="ro") } OPTIONAL { ?s pq:P580 ?from } OPTIONAL { ?s pq:P582 ?to } } }""")
    R["wikidata_salciile"] = [{k: qid(v) if v.startswith("http") else v for k, v in r.items() if "@" not in k} for r in rows]


points = {}
for area, unit in AREAS.items():
    points[area] = guarded(f"wikidata {area}", wikidata, area, unit) or []
guarded("salciile", salciile)
guarded("rohgis", rohgis, points)
guarded("openhistoricalmap", ohm, points)
print("errors:", R["errors"])
