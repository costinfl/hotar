"""The states from 1913 to today on OpenHistoricalMap (CC0) → site/data/ohm/states-1913.json and borders-1913.json.

A state has a new relation whenever its border changed; a place is in it from the first to the last relation that contains it,
if they follow each other. Two states can have the same place at once: from August 1941 to April 1944 the source has Bessarabia
and northern Bukovina both in Romania, which administered them, and in the Soviet Union, which claimed them. Both are given.

What the source leaves open stays open:
- it has no border of Romania between 1 April 1944 and 9 March 1945. A place that is in Romania before and after is "possible" between;
- Hungary's wartime border ends in "1944", without a day; northern Transylvania is in Romania again from 9 March 1945;
- the borders of 1940 begin on the day of the award or the treaty, not on the day on which the new administration arrived."""
import json, urllib.parse
from collections import defaultdict
from abroad import STATES as NAMES_TODAY
from across import explain
from banat_1924 import LATE, UNTIL
from common import cached, km, write
from habsburg import INSIDE, follows
from ohm_states import LANGUAGES, SOURCE, pieces, simplify

BOX = (43.0, 19.8, 49.0, 30.8)
KINGDOM = [2693260, 2693464, 2693259, 2693258, 2693257, 2693256, 2693255, 2877966]
UNITS = {  # unit: (level, type, relations)
    "h:regatul-romaniei": ("state", "stat", KINGDOM),
    "h:rpr": ("state", "republică", [2877964, 2877965]),
    "h:rsr": ("state", "republică", [2877968]),
    "h:romania": ("state", "stat", [2877967, 2692837]),
    "h:ungaria-regat": ("state", "stat", [2747817, 2692359]),
    "h:urss": ("state", "stat", [2848258, 2848256, 2848811, 2848812, 2851156, 2852346, 2957472, 2851943, 2851275, 2851155, 2958981, 2959038, 2742312, 2959039, 2870172,
                                 2959439, 2959350, 2959348, 2959437, 2959438]),
    "h:moldova": ("state", "republică", [2692836]),
    "h:ucraina": ("state", "republică", [2692220]),
    "h:bulgaria-tarat": ("state", "stat", [2855603, 2695478, 2920397, 2848877]),
    "h:bulgaria-populara": ("state", "republică", [2848876]),
    "h:bulgaria": ("state", "republică", [2692865]),
    "h:rss-moldoveneasca": ("region", "republică unională", [2694777]),
    "h:rss-ucraineana": ("region", "republică unională", [2694811, 2694807, 2694806, 2694779]),
}
EASTWARD = {"h:ungaria-regat"}       # the box cuts off the west of Hungary; it cuts off the east of the Soviet Union and of Romania in 1941
NAMES = {  # where the source has none, or a longer form than the usual one
    "h:rpr": {"ro": "Republica Populară Română", "tr": "Romanya Halk Cumhuriyeti", "crh": "Romaniya Halq Cumhuriyeti", "he": "הרפובליקה העממית הרומנית"},
    "h:rsr": {"ro": "Republica Socialistă România", "crh": "Romaniya Sotsialistik Cumhuriyeti"},
    "h:regatul-romaniei": {"ro": "Regatul României", "crh": "Romaniya Qırallığı"},
    "h:ungaria-regat": {"ro": "Regatul Ungariei", "crh": "Macaristan Qırallığı", "he": "ממלכת הונגריה"},
    "h:urss": {"ro": "Uniunea Sovietică", "crh": "Sovetler Birligi"},
    "h:bulgaria-tarat": {"ro": "Regatul Bulgariei", "crh": "Bulğaristan Çarlığı"},
    "h:bulgaria-populara": {"ro": "Republica Populară Bulgaria", "hu": "Bolgár Népköztársaság", "de": "Volksrepublik Bulgarien", "tr": "Bulgaristan Halk Cumhuriyeti", "crh": "Bulğaristan Halq Cumhuriyeti", "he": "הרפובליקה העממית של בולגריה"},
    "h:rss-moldoveneasca": {"ro": "RSS Moldovenească", "hu": "Moldáv SZSZK", "de": "Moldauische SSR", "tr": "Moldova SSC", "crh": "Moldova SSC", "he": "הרפובליקה הסובייטית הסוציאליסטית המולדבית"},
    "h:rss-ucraineana": {"ro": "RSS Ucraineană", "hu": "Ukrán SZSZK", "de": "Ukrainische SSR", "tr": "Ukrayna SSC", "crh": "Ukraina SSC", "he": "הרפובליקה הסובייטית הסוציאליסטית האוקראינית"},
}
LABELS = {  # where the map writes the name of a neighbour, on its land without places of ours: from, to, point
    "h:ungaria-regat": [["1940-08-30", "1944", [47.3, 20.6]]], "h:urss": [["1940-06-28", "1941-08-19", [48.75, 28.6]], ["1944-04-01", "1991-12-26", [48.75, 28.6]]],
    "h:ucraina": [["1991-12-26", None, [48.75, 28.6]]],
    "h:bulgaria-tarat": [["1940-09-07", "1946-09-15", [43.3, 25.2]]], "h:bulgaria-populara": [["1946-09-15", "1990-11-15", [43.3, 25.2]]], "h:bulgaria": [["1990-11-15", None, [43.3, 25.2]]],
}
HOLE = ("1944-04-01", "1945-03-09")
OPEN = " The source has no border of Romania between 1 April 1944 and 9 March 1945; the place is inside before and after."
TWICE = " From 1941 to 1944 the source has the place in Romania, which administered it, and in the Soviet Union, which claimed it."


def load():
    wanted, found = sorted({r for _, _, rs in UNITS.values() for r in rs}), {}
    for k in range(0, len(wanted), 12):
        ids = wanted[k:k + 12]
        query = f"[out:json][timeout:110];relation(id:{','.join(map(str, ids))});out geom({','.join(map(str, BOX))});"
        body = cached(f"ohm/states/{ids[0]}-{len(ids)}.json", "https://overpass-api.openhistoricalmap.org/api/interpreter", data=urllib.parse.urlencode({"data": query}).encode())
        found.update({e["id"]: e for e in json.loads(body)["elements"]})
    if missing := set(wanted) - set(found): raise SystemExit(f"OpenHistoricalMap did not return {missing}: delete store/ohm/states and run again")
    for e in found.values():
        licence = e["tags"].get("license", "")
        if licence and "CC0" not in licence.upper(): raise SystemExit(f"relation {e['id']} has the licence {licence}")
    return found


def tester(relation, eastward):
    """Even-odd rule along a ray to the west, or to the east: the side on which the box does not cut the state."""
    bands, side = defaultdict(list), 1 if eastward else -1
    for m in relation["members"]:
        if m["type"] != "way" or m["role"] not in ("outer", "inner", ""): continue
        for run in pieces(m):
            for (y1, x1), (y2, x2) in zip(run, run[1:]):
                for band in range(int(min(y1, y2) * 50), int(max(y1, y2) * 50) + 1): bands[band].append((y1, x1, y2, x2))
    def inside(point):
        y, x = point
        return sum((y1 > y) != (y2 > y) and side * x < side * ((x2 - x1) * (y - y1) / (y2 - y1) + x1) for y1, x1, y2, x2 in bands[int(y * 50)]) % 2 == 1
    return inside


def runs_of(relations, span, within, place):
    """[from, to] for each time that the place is in the state without a break."""
    runs = []
    for r in relations:
        if place not in within[r]: continue
        a, b = span[r]
        if runs and follows(runs[-1][1], a): runs[-1][1] = b
        else: runs.append([a, b])
    return runs


def build(out, places):
    found = load()
    span = {i: (e["tags"]["start_date"], e["tags"].get("end_date")) for i, e in found.items()}
    within = {}
    for unit, (_, _, relations) in UNITS.items():
        relations.sort(key=lambda r: span[r][0])
        for r in relations:
            inside = tester(found[r], unit in EASTWARD); within[r] = {k for k, p in places.items() if inside(p)}
    # today's register says in which country a place is; a rounded point can fall across a border river, so its nearest neighbour in the country counts
    moved = {}
    for prefix, r in (("cuatm:", 2692836), ("katottg:", 2692220), ("siruta:", 2692837), ("ekatte:", 2692865)):
        own = [k for k in places if k.startswith(prefix)]; right = [k for k in own if k in within[r]]
        for k in own:
            if k not in within[r]: moved[k] = min(right, key=lambda o: km(places[o], places[k]))
    for r in within: within[r] = {k for k in within[r] if k not in moved} | {k for k, o in moved.items() if o in within[r]}
    twice = within[2693255] & within[2851156]
    entities, grouped = [], defaultdict(list)
    for unit, (level, kind, relations) in UNITS.items():
        names = dict(NAMES_TODAY.get(unit) or NAMES.get(unit, {}))
        for r in relations:
            for lang in LANGUAGES:
                if name := found[r]["tags"].get(f"name:{lang}"): names.setdefault(lang, name)
        entities.append({"id": unit, "level": level, "type": kind, "names": [{"name": n, "lang": l} for l, n in names.items()], "xref": {"ohm": relations, "wikidata": found[relations[-1]]["tags"].get("wikidata")}, **({"exonyms": True} if level == "region" else {})})
        for place in set().union(*(within[r] for r in relations)):
            runs = runs_of(relations, span, within, place)
            for i, (a, b) in enumerate(runs):
                note = INSIDE if place not in moved else f"The settlement's point is rounded and falls across the border drawn by the source; the state is that of {moved[place]}, the nearest place in its country."
                if unit == "h:regatul-romaniei":
                    if place in UNTIL and a < "1924": a = UNTIL[place]; note += LATE
                    if b == HOLE[0] and i + 1 < len(runs) and runs[i + 1][0] == HOLE[1]: b = "..".join(HOLE); note += OPEN
                    elif a == HOLE[1] and i and runs[i - 1][1] == HOLE[0]: a = "..".join(HOLE); note += OPEN
                if place in twice and unit in ("h:regatul-romaniei", "h:urss") and (b or "9") > "1941-08-19" and a < "1944-04-01": note += TWICE
                grouped[unit, a, b or "", note].append(place)
    claims = [{"child": sorted(kids), "parent": unit, "from": a, **({"to": b} if b else {}), "src": ["ohm"], "note": note} for (unit, a, b, note), kids in sorted(grouped.items())]
    head = {"format": 1, "sources": {"ohm": SOURCE}}
    size = write(out / "ohm/states-1913.json", head, entities=entities, claims=explain(claims))

    lines, dates = {}, defaultdict(list)
    for unit, (level, _, relations) in UNITS.items():
        if level != "state": continue
        for r in relations:
            for m in found[r]["members"]:
                if m["type"] != "way": continue
                dates[m["ref"]].append(span[r])
                if m["ref"] not in lines: lines[m["ref"]] = [[[round(y, 4), round(x, 4)] for y, x in simplify(run)] for run in pieces(m) if len(run) > 1]
    def union(list_):
        merged = []
        for a, b in sorted(list_, key=lambda s: s[0]):
            if merged and (merged[-1][1] is None or a <= merged[-1][1] or follows(merged[-1][1], a) or merged[-1][1] == HOLE[0] and a == HOLE[1]):
                if merged[-1][1] and (b is None or b > merged[-1][1]): merged[-1][1] = b
            else: merged.append([a, b])
        return merged
    borders = [{"from": a, **({"to": b} if b else {}), "line": run} for ref in sorted(lines) for run in lines[ref] for a, b in union(dates[ref])]
    labels = [{"unit": unit, "from": a, **({"to": b} if b else {}), "at": at} for unit, list_ in LABELS.items() for a, b, at in list_]
    size2 = write(out / "ohm/borders-1913.json", head, lines=borders, labels=labels)
    print(f"ohm, states since 1913: {len(found)} relations, {len(entities)} units, {len(claims)} claims, {len(moved)} points across a border, {len(twice)} places in two states in 1942, {len(borders)} border lines; {size/1e6:.1f} + {size2/1e6:.1f} MB")
