"""The Habsburg lands 1774-1918 on OpenHistoricalMap (CC0) → site/data/ohm/provinces.json and areas.json.

Provinces, counties and districts are dated relations; a unit has a new relation whenever its border changed. A place is in a
unit from the first to the last relation that contains it, if they follow each other without a gap. Units are named as in their
own time (Kolozs vármegye, Bezirk Kotzmann); other names are listed with them.

Not used, because the dates or the level are unsafe: the uezds of Bessarabia, járás Nagyhalmágy, the halves of Austria-Hungary."""
import json, re, urllib.parse
from collections import defaultdict
from datetime import date
from across import explain
from areas import chain, inside_of
from banat_1924 import UNTIL
from common import cached, slug, write
from ohm_states import LANGUAGES, SOURCE, pieces, simplify

BOX = (43.0, 19.8, 49.0, 30.8)
PROVINCES = {  # unit: (type, relations)
    "h:transilvania": ("principat", [2878295, 2983121, 2829384]),
    "h:bucovina": ("ducat", [2746380, 2746379, 2684081, 2746401]),
    "h:galitia": ("regat", [2748049, 2746470, 2983296, 2746378, 2684080, 2746381]),
    "h:regatul-ungariei": ("regat", [2964455, 2829140, 2983281, 2694213, 2694212, 2746838, 2692352, 2800214]),
    "h:banatul-timisoarei": ("provincie", [2747562]),
    "h:voivodina-si-banatul": ("voievodat", [2694215]),
    "h:granita-militara-banat": ("graniță militară", [2746839, 2746840, 2746841]),
    "h:granita-militara-transilvania": ("graniță militară", [2983124]),
    "h:district-oradea": ("district", [2829354, 2829213]),
    "h:district-kosice": ("district", [2829356, 2829355]),
}
NAMES = {  # where the relation's own names are missing or about one version only
    "h:district-oradea": {"de": "Großwardein District", "ro": "Districtul Oradea", "hu": "Nagyváradi kerület"},
    "h:district-kosice": {"de": "Kaschau District", "ro": "Districtul Cașovia", "hu": "Kassai kerület"},
    "h:imperiul-austriac": {"ro": "Imperiul Austriac", "hu": "Osztrák Császárság", "de": "Kaiserthum Oesterreich", "en": "Austrian Empire", "tr": "Avusturya İmparatorluğu", "crh": "Avstriya İmperiyası", "he": "האימפריה האוסטרית"},
    "h:monarhia-habsburgica": {"ro": "Monarhia Habsburgică", "hu": "Habsburg Monarchia", "de": "Habsburgermonarchie", "en": "Habsburg Monarchy", "tr": "Habsburg Monarşisi", "crh": "Habsburg Monarhiyası", "he": "המונרכיה ההבסבורגית"},
}
AUSTRIA = [2831267, 2831261, 2806826, 2916013, 2961012, 2961013, 2692025, 2916014, 2806951, 2747007, 2852314, 2746346, 2694155, 2746345]
AUSTRIA_HUNGARY = [2692702, 2746402, 2692361]
COUNTIES = [  # Hungary, Transylvania, the Banat and Bukovina: one line for each unit
    2829225, 2829740, 2829223, 2829224, 2829534, 2829450, 2746744, 2746745, 2829205, 2829208, 2829206, 2747453, 2747438, 2747452, 2747440, 2747451, 2747439,
    2928927, 2928938, 2928931, 2928934, 2928928, 2928925, 2928932, 2928929, 2928936, 2928937, 2928930, 2928926, 2928939, 2928935, 2928933,
    2747448, 2747447, 2747635, 2747633, 2747431, 2747429, 2747432, 2747430, 2747435, 2747434, 2829358, 2829353, 2829357, 2829716, 2829719, 2829717,
    2829380, 2829383, 2829382, 2829381, 2928940, 2829407, 2747636, 2747450, 2747449, 2747632, 2747634, 2747308, 2747307, 2747437, 2829351, 2829352, 2747306, 2747305,
]
DISTRICTS = [2931103, 2931169, 2931168, 2931110, 2931165, 2931007, 2931139, 2931167, 2931166, 2931009, 2931106, 2931109, 2931115, 2931107, 2931104, 2931140, 2931008, 2747706, 2747563]
CITY = [2931006]
# the short names of Bukovina's districts in Romanian; the source has the German ones only
ROMANIAN = {"kotzmann": "Cozmeni", "dorna": "Dorna", "gurahumora": "Gura Humorului", "kimpolung": "Câmpulung", "putilla": "Putila", "radautz": "Rădăuți", "sadagura": "Sadagura", "sereth": "Siret",
            "solka": "Solca", "storoschinetz": "Storojineț", "suczawa": "Suceava", "waskoutz-am-czeremosz": "Vășcăuți", "wysznitz": "Vijnița", "zastawna": "Zastavna", "czernowitz-umgebung": "Cernăuți (rural)"}
INSIDE = "The settlement's point is inside the border drawn by the source."
TRIANON = " The source ends the Hungarian county with the Treaty of Trianon; here it ends when Romania took over the administration, from 1 December 1918 to 1919."
SERBIAN = " The source ends the Hungarian county with the Treaty of Trianon; here it ends in 1918-1919, under Serbian administration."
TAKEN_OVER = "1918-12-01..1919-12-31"


def unit_of(name):
    """(id, type) from the name in its own time"""
    if m := re.fullmatch(r"(.+) vármegye", name): return "h:varmegye-" + slug(m[1]), "vármegye"
    if m := re.fullmatch(r"Bezirk (.+)", name): return "h:bezirk-" + slug(m[1].replace("ß", "ss")), "Bezirk"
    if m := re.fullmatch(r"Kreis (.+)|(Bukowiner) Kreis", name): return "h:kreis-" + slug((m[1] or m[2]).replace("ß", "ss")), "Kreis"
    if m := re.fullmatch(r"(.+) District", name): return "h:district-" + slug(m[1].replace("ß", "ss")), "District"
    if name == "Stadt Magistrat Czernowitz": return "h:stadt-czernowitz", "Stadt"
    return "h:" + slug(name.replace("ß", "ss")), "vidék" if name.endswith("vidék") else "Grenzregiment"


def load():
    wanted = sorted({r for _, rs in PROVINCES.values() for r in rs} | set(AUSTRIA + AUSTRIA_HUNGARY + COUNTIES + DISTRICTS + CITY))
    found = {}
    for k in range(0, len(wanted), 25):
        ids = wanted[k:k + 25]
        query = f"[out:json][timeout:110];relation(id:{','.join(map(str, ids))});out geom({','.join(map(str, BOX))});"
        body = cached(f"ohm/habsburg/{ids[0]}-{len(ids)}.json", "https://overpass-api.openhistoricalmap.org/api/interpreter", data=urllib.parse.urlencode({"data": query}).encode())
        found.update({e["id"]: e for e in json.loads(body)["elements"]})
    if missing := set(wanted) - set(found): raise SystemExit(f"OpenHistoricalMap did not return {missing}")
    for e in found.values():
        licence = e["tags"].get("license", "")
        if licence and "CC0" not in licence.upper(): raise SystemExit(f"relation {e['id']} has the licence {licence}")
    return found


def follows(end, start):
    """Does a version that starts on `start` continue one that ends on `end`? "1918" and "1919" do; so do two days next to each other."""
    if end == start: return True
    if len(end) == len(start) == 4: return int(start) - int(end) == 1
    if len(end) == len(start) == 10: return abs((date.fromisoformat(start) - date.fromisoformat(end)).days) <= 1
    return end[:4] == start[:4]


EARLY = {2746470, 2964455, 2747562, 2746380, 2748049, 2829140, 2878295}          # relations that start before 1804


def crown(within):
    """The places in the lands of the crown until 1804, with the military frontiers."""
    lands = {r for u in ("h:transilvania", "h:bucovina", "h:galitia", "h:regatul-ungariei", "h:banatul-timisoarei") for r in PROVINCES[u][1]}
    return set().union(*(within[r] for r in lands & EARLY | {2746839, 2983124}))


def build(out, places):
    found = load()
    span = {i: (e["tags"]["start_date"], e["tags"].get("end_date")) for i, e in found.items()}
    within = {}
    for i, e in found.items():
        rings = [run for m in e["members"] if m["type"] == "way" and m["role"] in ("outer", "inner", "") for run in pieces(m) if len(run) > 1]
        inside = inside_of(rings)
        within[i] = {k for k, p in places.items() if inside(p)}

    entities, versions, order = {}, defaultdict(list), []
    def entity(id_, level, type_, relations, main=None, **more):
        e = entities.get(id_)
        if not e:
            e = entities[id_] = {"id": id_, "level": level, "type": type_, "names": [], "xref": {"ohm": []}, **more}; order.append(id_)
        for r in relations:
            tags = found[r]["tags"]; e["xref"]["ohm"].append(r); versions[id_].append(r)
            names = [(main, tags["name"])] if main else []
            for lang, name in names + [(l, tags.get(f"name:{l}")) for l in LANGUAGES]:
                if name and id_ not in NAMES and not any(n["lang"] == lang for n in e["names"]): e["names"].append({"name": name.replace("ş", "ș").replace("ţ", "ț"), "lang": lang})
        if id_ in NAMES and not e["names"]: e["names"] = [{"name": n, "lang": l} for l, n in NAMES[id_].items()]
    for unit, (kind, relations) in PROVINCES.items(): entity(unit, "region", kind, relations, exonyms=True)
    for group, level in ((COUNTIES, "county"), (DISTRICTS, "district"), (CITY, "commune")):
        for r in sorted(group, key=lambda r: span[r][0]):
            name = found[r]["tags"]["name"]; unit, kind = unit_of(name)
            entity(unit, "county" if kind == "Grenzregiment" else level, kind, [r], "hu" if kind in ("vármegye", "vidék") else "de", full=True, **({"skips": ["district"]} if group is CITY else {}))
            short = unit.removeprefix("h:bezirk-")
            if short in ROMANIAN and not any(n["lang"] == "ro" for n in entities[unit]["names"]): entities[unit]["names"].append({"name": "Districtul " + ROMANIAN[short], "lang": "ro"})
    entity("h:imperiul-austriac", "state", "stat", AUSTRIA); entity("h:austro-ungaria", "state", "stat", AUSTRIA_HUNGARY)

    grouped = defaultdict(list)            # (unit, from, to) → places
    for unit, relations in versions.items():
        relations = sorted(relations, key=lambda r: span[r][0])
        for place in set().union(*(within[r] for r in relations)):
            runs = []
            for r in relations:
                if place not in within[r]: continue
                a, b = span[r]
                if runs and follows(runs[-1][1], a): runs[-1][1] = b
                else: runs.append([a, b])
            for a, b in runs: grouped[unit, a, b].append(place)
    # Until 1804 the source shows the lands of the crown as states of their own; the Empire starts with the first relation of 1805.
    crown_ = crown(within)
    bukovina = within[2746380]
    entities["h:monarhia-habsburgica"] = {"id": "h:monarhia-habsburgica", "level": "state", "type": "stat", "names": [{"name": n, "lang": l} for l, n in NAMES["h:monarhia-habsburgica"].items()]}
    claims = []
    lands_note = "The source shows the lands of the Habsburg crown as separate states until 11 August 1804; they had one ruler."
    claims.append({"child": sorted(crown_ - bukovina), "parent": "h:monarhia-habsburgica", "to": "1804-08-11", "src": ["ohm"], "note": lands_note})
    claims.append({"child": sorted(bukovina), "parent": "h:monarhia-habsburgica", "from": "1774", "to": "1804-08-11", "src": ["ohm"], "note": lands_note})
    for (unit, a, b), kids in sorted(grouped.items()):
        claim = {"child": sorted(kids), "parent": unit, "from": a, "to": b, "src": ["ohm"], "note": INSIDE}
        if unit == "h:imperiul-austriac" and a == "1805-12-26": claim |= {"from": "1804-08-11", "note": INSIDE + " The Empire was proclaimed on 11 August 1804; the source has its borders from 1805."}
        if unit.startswith("h:varmegye") and b >= "1920": claim |= {"to": TAKEN_OVER, "note": INSIDE + TRIANON}
        serbian = [k for k in claim["child"] if k in UNTIL] if claim.get("to") == TAKEN_OVER else []
        if serbian:
            claims.append({**claim, "child": serbian, "note": INSIDE + SERBIAN})
            claim["child"] = [k for k in claim["child"] if k not in UNTIL]
        claims.append(claim)
    entities["h:imperiul-austriac"]["names"] = [{"name": n, "lang": l} for l, n in NAMES["h:imperiul-austriac"].items()]
    used = {c["parent"] for c in claims}
    entities = {i: e for i, e in entities.items() if i in used}
    size = write(out / "ohm/provinces.json", {"format": 1, "sources": {"ohm": SOURCE}}, entities=list(entities.values()), claims=explain(claims))

    # areas: the ways of the source are already shared between neighbours
    number, arcs, areas, open_ = {}, [], [], []
    for r in COUNTIES + DISTRICTS + CITY:
        if not within[r]: continue
        lines = {}
        for m in found[r]["members"]:
            if m["type"] != "way": continue
            runs = [run for run in pieces(m) if len(run) > 1]
            if len(runs) != 1 or len(runs[0]) != len(m["geometry"]): lines = None; break
            if m["ref"] not in number:
                number[m["ref"]] = len(arcs); arcs.append(runs[0])
            lines[number[m["ref"]]] = arcs[number[m["ref"]]]
        rings = lines and chain(lines)
        unit = unit_of(found[r]["tags"]["name"])[0]
        if not rings: open_.append(f"{found[r]['tags']['name']} {span[r][0]}"); continue
        areas.append({"unit": unit, **({"county": unit} if r in COUNTIES else {}), "from": span[r][0], "to": min(span[r][1], "1919-12-31") if unit.startswith("h:varmegye") else span[r][1], "rings": rings})
    def thin(line):
        if line[0] != line[-1]: return simplify(line, 0.0015)
        half = len(line) // 2
        return simplify(line[:half + 1], 0.0015)[:-1] + simplify(line[half:], 0.0015)
    size2 = write(out / "ohm/areas.json", {"format": 1, "sources": {"ohm": SOURCE}}, arcs=[[[round(y, 4), round(x, 4)] for y, x in thin(a)] for a in arcs], areas=areas)
    print(f"ohm, provinces: {len(found)} relations, {len(entities)} units, {len(claims)} claims, {len(areas)} areas with {len(arcs)} arcs, not closed: {open_}; {len(crown_)} places in Habsburg lands in 1804; {size/1e6:.1f} + {size2/1e6:.1f} MB")
    return within, {(a["unit"], a["from"], a["to"]) for a in areas}
