"""State borders 1881-1913 around the Old Kingdom, and the settlements inside Romania's (OpenHistoricalMap, CC0)
→ site/data/ohm/states.json and site/data/ohm/borders.json.

Known errors in this source are corrected here, each with its reason. A border is drawn as lines: neighbouring states are
cut at the edge of the map."""
import json, urllib.parse
from collections import defaultdict
from common import ROOT, cached, write

BOX = (43.0, 21.0, 49.0, 30.6)
ROMANIA = 2692219
# Every state relation that touches the Old Kingdom between 1881 and 1913.
RELATIONS = {
    ROMANIA: "h:regatul-romaniei", 2692353: "h:serbia-principat", 2692716: "h:serbia-regat", 2692361: "h:austro-ungaria", 2746402: "h:austro-ungaria",
    2698118: "h:imperiul-otoman", 2803191: "h:imperiul-otoman", 2692584: "h:imperiul-otoman", 2742283: "h:bulgaria-tarat",
    2961278: "h:imperiul-rus", 2851585: "h:imperiul-rus", 2961212: "h:imperiul-rus", 2851153: "h:imperiul-rus", 2851152: "h:imperiul-rus", 2849760: "h:imperiul-rus",
}
LABEL = {"h:regatul-romaniei": [44.55, 25.0], "h:austro-ungaria": [46.6, 23.6], "h:imperiul-rus": [47.35, 28.6],
         "h:imperiul-otoman": [43.25, 25.4], "h:bulgaria-tarat": [43.25, 25.4], "h:serbia-principat": [43.9, 21.6], "h:serbia-regat": [43.9, 21.6]}
NOTE = {"h:imperiul-otoman": "bulgaria-1878-1908"}   # shown by the site next to the label: see lang.js
FROM = {ROMANIA: ("1881-03-26", "1881-03-14", "The Kingdom was proclaimed on 14 March 1881 in the Julian calendar; the source gives the Julian day.")}
# names that the source does not have
MORE = {
    "h:regatul-romaniei": {"crh": "Romaniya Qırallığı"}, "h:serbia-principat": {"hu": "Szerb Fejedelemség", "crh": "Sırbistan Prensligi"},
    "h:serbia-regat": {"crh": "Sırbistan Qırallığı"}, "h:austro-ungaria": {"he": "אוסטרו-הונגריה"}, "h:imperiul-otoman": {"hu": "Oszmán Birodalom", "crh": "Osmanlı İmperiyası"},
    "h:bulgaria-tarat": {"crh": "Bulğaristan Çarlığı"}, "h:imperiul-rus": {"ro": "Imperiul Rus", "hu": "Orosz Birodalom", "tr": "Rusya İmparatorluğu", "crh": "Rusiye İmperiyası", "he": "האימפריה הרוסית"},
}
LANGUAGES = ["ro", "hu", "de", "en", "tr", "crh", "rmy", "he", "ru", "uk", "bg", "sr"]
SOURCE = {"title": "OpenHistoricalMap", "url": "https://www.openhistoricalmap.org", "licence": "CC0 1.0",
          "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/", "changes": "Borders clipped and simplified; missing state names added."}


def load():
    query = f"[out:json][timeout:110];relation(id:{','.join(map(str, RELATIONS))});out geom({','.join(map(str, BOX))});"
    body = cached("ohm/states-1881-1913.json", "https://overpass-api.openhistoricalmap.org/api/interpreter", data=urllib.parse.urlencode({"data": query}).encode())
    found = {e["id"]: e for e in json.loads(body)["elements"]}
    missing = set(RELATIONS) - set(found)
    if missing: raise SystemExit(f"OpenHistoricalMap did not return {missing}: delete store/ohm/states-1881-1913.json and run again")
    for e in found.values():
        licence = e["tags"].get("license", "")
        if licence and "CC0" not in licence.upper() and "public domain" not in licence.lower(): raise SystemExit(f"relation {e['id']} has the licence {licence}")
    return found


def pieces(member):
    """A way's points as [lat, lon] runs; outside the box the source gives no point."""
    run = []
    for p in member.get("geometry", []):
        if p: run.append((p["lat"], p["lon"]))
        elif run: yield run; run = []
    if run: yield run


def tester(relation):
    """Is a point inside? Even-odd rule over all border lines, so they need no order; lines are looked up by latitude band."""
    bands = defaultdict(list)
    for m in relation["members"]:
        if m["type"] != "way" or m["role"] not in ("outer", "inner", ""): continue
        for run in pieces(m):
            for (y1, x1), (y2, x2) in zip(run, run[1:]):
                for band in range(int(min(y1, y2) * 50), int(max(y1, y2) * 50) + 1): bands[band].append((y1, x1, y2, x2))
    def inside(point):
        y, x = point
        return sum((y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1 for y1, x1, y2, x2 in bands[int(y * 50)]) % 2 == 1
    return inside


def simplify(line, tolerance=0.002):
    if len(line) < 3: return line
    (y1, x1), (y2, x2) = line[0], line[-1]
    size = ((y2 - y1) ** 2 + (x2 - x1) ** 2) ** .5
    def off(p):
        if size == 0: return ((p[0] - y1) ** 2 + (p[1] - x1) ** 2) ** .5
        return abs((x2 - x1) * (y1 - p[0]) - (x1 - p[1]) * (y2 - y1)) / size
    i = max(range(1, len(line) - 1), key=lambda k: off(line[k]))
    return simplify(line[:i + 1], tolerance)[:-1] + simplify(line[i:], tolerance) if off(line[i]) > tolerance else [line[0], line[-1]]


def period(e):
    """OHM's end day is the last day in force; Hotar's `to` is the day of the change."""
    a = FROM[e["id"]][0] if e["id"] in FROM else e["tags"]["start_date"]
    b = "1913-08-30" if e["id"] == ROMANIA else e["tags"]["end_date"]
    return a, b


ACROSS = {"rohgis:006864": ("Bunești (today Șes)", "Uncești")}      # on the map of 1904, in Romania; the drawn border runs just past its point


def build(out, settlements):
    found = load()
    entities, spans = {}, defaultdict(list)
    lines, dates = {}, defaultdict(list)
    for e in found.values():
        t, unit = e["tags"], RELATIONS[e["id"]]
        kept = entities.setdefault(unit, {"id": unit, "level": "state", "type": "stat", "names": [], "coord": LABEL[unit], "xref": {"ohm": []}})
        kept["xref"]["ohm"].append(e["id"]); kept["xref"]["wikidata"] = t.get("wikidata")
        if unit in NOTE: kept["note"] = NOTE[unit]
        for lang in LANGUAGES:
            name = t.get(f"name:{lang}")
            if name and {"name": name, "lang": lang} not in kept["names"]: kept["names"].append({"name": name, "lang": lang})
        a, b = period(e); spans[unit].append([a, b])
        for m in e["members"]:
            if m["type"] != "way": continue
            dates[m["ref"]].append([a, b])
            if m["ref"] not in lines: lines[m["ref"]] = [[[round(y, 4), round(x, 4)] for y, x in simplify(run)] for run in pieces(m) if len(run) > 1]

    def union(list_):
        merged = []
        for a, b in sorted(list_):
            if merged and a[:4] <= merged[-1][1][:4]: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        return merged
    for unit, e in entities.items():
        e["spans"] = union(spans[unit])
        have = {n["lang"] for n in e["names"]}
        e["names"] += [{"name": n, "lang": l} for l, n in MORE.get(unit, {}).items() if l not in have]
    borders = [{"from": a, "to": b, "line": run} for ref in sorted(lines) for run in lines[ref] for a, b in union(dates[ref])]

    placed = [r for r in settlements if r["coord"]]
    inside = tester(found[ROMANIA])
    within = [r for r in placed if inside(r["coord"])]
    ids = {r["id"] for r in within}
    a, b = period(found[ROMANIA])
    claims = [{"child": [r["id"] for r in within], "parent": "h:regatul-romaniei", "from": a, "to": b, "fromAsWritten": FROM[ROMANIA][1], "toAttested": True, "src": ["ohm"],
               "note": "The settlement's point is inside the border drawn by the source. " + FROM[ROMANIA][2]}]
    for place, (name, neighbour) in ACROSS.items():
        if place in ids: raise SystemExit(f"{place} {name} is inside the border now: take it out of ACROSS")
        claims.append({**claims[0], "child": [place], "note": f"The settlement's point falls just across the border drawn by the source; it counts as {neighbour}, on the right side: the map of 1904 has it in Romania. {FROM[ROMANIA][2]}"})
        ids.add(place)
    head = {"format": 1, "sources": {"ohm": SOURCE}}
    size = write(out / "ohm/states.json", head, entities=list(entities.values()), claims=claims)
    size += write(out / "ohm/borders.json", head, lines=borders)
    outside = [r["nume"] + " " + str(r["coord"]) for r in placed if r["id"] not in ids]
    print(f"ohm: {len(entities)} states, {len(borders)} border lines, {len(within)} settlements inside Romania, {len(outside)} outside: {outside[:12]}, {size/1e6:.1f} MB")


if __name__ == "__main__":
    import rohgis_1904
    build(ROOT / "site/data", rohgis_1904.load())
