"""The states of 1775-1918 outside the Habsburg lands on OpenHistoricalMap (CC0): Wallachia, Moldavia, Bessarabia and Dobrogea
→ site/data/ohm/states-1775.json and borders-1775.json. What was checked, and what stays open: docs/sources-1775-1881.md.

- Wallachia, Moldavia, the United Principalities and Bulgaria were states of their own under the Ottoman Empire until 1878 (Bulgaria: 1908).
  The source draws them inside the Empire. Here the place has the principality as its state, and the note names the Empire.
- The source draws Moldavia from 1812. West of the Prut it was Moldavia before too. Between the Prut and the Dniester a part was
  Moldavia and a part was under direct Ottoman rule, and no source used here has the line between them: both are "possible".
- Two borders are drawn roughly: around the Ottoman districts of Brăila, Giurgiu and Turnu, and through Bessarabia in 1856.
  Places beside them are "possible" on both sides.
- The days are those of the treaties, not of the new administration."""
import json, math, urllib.parse
from collections import defaultdict
from across import explain
from common import cached, write
from ohm_states import LANGUAGES, SOURCE, RELATIONS as LATER, load as load_later, period, pieces, simplify
from states_1940 import BOX, tester

WALLACHIA = [2929116, 2929117]
MOLDAVIA = [2694163, 2746689]
UNITED = [2746400, 2692354]
OTTOMAN = [2746686, 2857707, 2746685, 2746683, 2980078, 2851368, 2961281, 2687310, 2746688, 2979963, 2698256]
RUSSIA = [2746684, 2851959, 2746527, 2958069, 2961282, 2851277, 2851278, 2888555, 2851287, 2851286, 2965978, 2692535, 2851140, 2851358, 2961276, 2851357, 2851351, 2851276, 2851154]
RUSSIA_1917, BULGARIA, BULGARIA_1908 = 2869933, 2854742, 2742283
ISLANDS = 2961282                        # Russia with the islands of the Danube, 1829-1856
UNITS = {  # unit: (type, relations, names that the source lacks or has in a longer form)
    "h:tara-romaneasca": ("principat", WALLACHIA, {"hu": "Havasalföld", "crh": "Eflaq Prensligi"}),
    "h:tara-moldovei": ("principat", MOLDAVIA, {"hu": "Moldvai Fejedelemség", "crh": "Boğdan Prensligi", "he": "נסיכות מולדביה"}),
    "h:principatele-unite": ("principat", UNITED, {"ro": "Principatele Unite", "hu": "Egyesült Fejedelemségek", "de": "Vereinigte Fürstentümer", "en": "United Principalities", "tr": "Birleşik Prenslikler", "crh": "Birleşken Prenslikler", "he": "הנסיכויות המאוחדות"}),
    "h:imperiul-otoman": ("stat", OTTOMAN, {}), "h:imperiul-rus": ("stat", RUSSIA, {}),
    "h:republica-rusa": ("republică", [RUSSIA_1917], {"crh": "Rusiye Cumhuriyeti"}),
    "h:bulgaria-principat": ("principat", [BULGARIA], {"en": "Principality of Bulgaria", "hu": "Bolgár Fejedelemség", "crh": "Bulğaristan Prensligi", "he": "נסיכות בולגריה"}),
    "h:bulgaria-tarat": ("stat", [BULGARIA_1908], {}),
}
LABELS = [  # where the map writes the names, until those of ohm/states.json begin
    ("h:tara-romaneasca", None, "1859-02-05", [44.55, 25.0]), ("h:tara-moldovei", None, "1859-02-05", [46.75, 27.1]), ("h:principatele-unite", "1859-02-05", "1881-03-26", [44.55, 25.0]),
    ("h:imperiul-otoman", None, "1878-07-13", [44.55, 28.3]), ("h:imperiul-rus", "1812-07-05", "1881-02-24", [47.35, 28.6]),
    ("h:monarhia-habsburgica", None, "1804-08-11", [46.6, 23.6]), ("h:imperiul-austriac", "1804-08-11", "1867-05-29", [46.6, 23.6]), ("h:austro-ungaria", "1867-05-29", "1878-07-13", [46.6, 23.6]),
]
INSIDE = "The settlement's point is inside the border drawn by the source."
VASSAL = " The principality was under the suzerainty of the Ottoman Empire, and the source draws it inside the Empire too."
FREE = " The principality was under the suzerainty of the Ottoman Empire until 1878."
EARLIER = " The source draws Moldavia only from 1812; the treaty of Bucharest left the land west of the Prut as it was."
BETWEEN = INSIDE + " Before 1812 a part of the land between the Prut and the Dniester was Moldavia, and a part was under direct Ottoman rule (Hotin, Bender, Akkerman, Chilia, Ismail and the Budjak). The source has no border between them, so both are possible."
ROUGH_1829 = INSIDE + " The settlement is beside the border of the Ottoman districts of Brăila, Giurgiu and Turnu, which the source draws roughly; until 1829 both sides are possible."
ROUGH_1856 = INSIDE + " The settlement is beside the border of 1856 through Bessarabia, which the source draws roughly; until 1878 both sides are possible."
SOUTH = " The source has the south of Bessarabia in both states from 3 March (San Stefano) to 13 July 1878 (Berlin)."
BULGARIAN = INSIDE + " The source has the principality's border until 1885 only; the place was in Bulgaria before and after. The principality was under the suzerainty of the Ottoman Empire until 1908."
AWAY = " The source has the place in Bulgaria until 10 August and in Romania from 30 August 1913."
OLD, Y1812, Y1829, Y1856, Y1859, Y1878, Y1881 = "1538", "1812-07-05", "1829-09-14", "1856-03-30", "1859-02-05", "1878-07-13", "1881-03-26"


def load():
    wanted, found = sorted({r for _, rs, _ in UNITS.values() for r in rs}), {}
    for k in range(0, len(wanted), 12):
        ids = wanted[k:k + 12]
        query = f"[out:json][timeout:110];relation(id:{','.join(map(str, ids))});out geom({','.join(map(str, BOX))});"
        body = cached(f"ohm/states-1775/{ids[0]}-{len(ids)}.json", "https://overpass-api.openhistoricalmap.org/api/interpreter", data=urllib.parse.urlencode({"data": query}).encode())
        found.update({e["id"]: e for e in json.loads(body)["elements"]})
    if missing := set(wanted) - set(found): raise SystemExit(f"OpenHistoricalMap did not return {missing}: delete store/ohm/states-1775 and run again")
    for e in found.values():
        licence = e["tags"].get("license", "")
        if licence and "CC0" not in licence.upper(): raise SystemExit(f"relation {e['id']} has the licence {licence}")
    return found


def ways(relation): return {m["ref"]: m for m in relation["members"] if m["type"] == "way"}


def beside(lines, limit):
    """Is a point nearer than `limit` km to one of these lines?"""
    parts = [(run[i], run[i + 1]) for m in lines for run in pieces(m) for i in range(len(run) - 1)]
    def test(point):
        y, x = point; c = math.cos(math.radians(y))
        for (y1, x1), (y2, x2) in parts:
            if min(y1, y2) > y + .1 or max(y1, y2) < y - .1: continue
            ax, ay, dx, dy = (x1 - x) * c, y1 - y, (x2 - x1) * c, y2 - y1
            t = max(0, min(1, -(ax * dx + ay * dy) / ((dx * dx + dy * dy) or 1)))
            if math.hypot(ax + t * dx, ay + t * dy) * 111.2 < limit: return True
        return False
    return test


def build(out, places, habsburg, in_kingdom):
    """habsburg: the places in the lands of the Habsburg crown, which have their states from habsburg.py;
    in_kingdom: the settlements of the map of 1904, whose state in 1881-1913 is in ohm/states.json"""
    found = load()
    places = {k: p for k, p in places.items() if k not in habsburg}
    def within(r, eastward=False):
        inside = tester(found[r], eastward); return {k for k, p in places.items() if inside(p)}
    old, wallachia = (within(r) for r in WALLACHIA)
    west, moldavia = (within(r) for r in MOLDAVIA)
    russia, islands = within(2746684), within(ISLANDS)
    romania, bulgaria = within(UNITED[1]), within(BULGARIA)
    south, danube, dobrogea = moldavia - west, islands - russia, romania - wallachia - west
    # every place has one state in each period; anything else is a change in the source and has to be looked at
    for name, parts in {"1829-1856": (wallachia, west, russia, dobrogea, bulgaria), "1878": (romania, russia, bulgaria)}.items():
        if sum(map(len, parts)) != len(places) or set().union(*parts) != set(places): raise SystemExit(f"states of {name}: {sum(map(len, parts))} for {len(places)} places")
    if not (old <= wallachia and south <= russia and danube <= dobrogea): raise SystemExit("states of 1775-1881: the parts do not fit")
    a, b = ways(found[WALLACHIA[0]]), ways(found[WALLACHIA[1]])
    test = beside([m for r, m in a.items() if r not in b], 2); rough_1829 = {k for k in wallachia if test(places[k])}
    a, b, c = ways(found[MOLDAVIA[0]]), ways(found[MOLDAVIA[1]]), ways(found[2851278])
    test = beside([m for r, m in b.items() if r not in a and r in c], 1); rough_1856 = {k for k in russia if test(places[k])}

    claims = []
    def claim(kids, unit, a, b, note, **more):
        if kids: claims.append({"child": sorted(kids), "parent": unit, **({"from": a} if a else {}), **({"to": b} if b else {}), **more, "src": ["ohm"], "note": note})
    W, M, P, T, R = "h:tara-romaneasca", "h:tara-moldovei", "h:principatele-unite", "h:imperiul-otoman", "h:imperiul-rus"
    raia = wallachia - old
    claim(old - rough_1829, W, OLD, Y1859, INSIDE + VASSAL)
    claim(raia - rough_1829, W, Y1829, Y1859, INSIDE + VASSAL); claim(raia - rough_1829, T, None, Y1829, INSIDE)
    claim(rough_1829, W, f"{OLD}..{Y1829}", Y1859, ROUGH_1829 + VASSAL); claim(rough_1829, T, None, f"{OLD}..{Y1829}", ROUGH_1829)
    claim(west, M, None, Y1859, INSIDE + EARLIER + VASSAL)
    claim(russia, M, None, f"{OLD}..{Y1812}", BETWEEN); claim(russia, T, None, f"{OLD}..{Y1812}", BETWEEN)
    claim(south - rough_1856, M, Y1856, Y1859, INSIDE + VASSAL); claim(south - rough_1856, P, Y1859, Y1878, INSIDE + VASSAL)
    claim(rough_1856, M, f"{Y1856}..{Y1859}", Y1859, ROUGH_1856 + VASSAL); claim(rough_1856, P, f"{Y1859}..{Y1878}", Y1878, ROUGH_1856 + VASSAL)
    claim(wallachia | west, P, Y1859, Y1881, INSIDE + FREE); claim(dobrogea, P, Y1878, Y1881, INSIDE)
    claim((wallachia | west | dobrogea) - in_kingdom, "h:regatul-romaniei", Y1881, "1913-08-30", INSIDE + " The settlement is not on the map of 1904.", toAttested=True)
    claim((dobrogea | bulgaria) - danube, T, None, Y1878, INSIDE); claim(danube, T, None, Y1829, INSIDE); claim(danube, T, Y1856, Y1878, INSIDE)
    claim(danube, R, Y1829, Y1856, INSIDE + " The treaty of Adrianople gave Russia the islands between the arms of the Danube.")
    END = found[RUSSIA_1917]["tags"]["start_date"]
    claim(russia - south - rough_1856, R, Y1812, END, INSIDE)
    claim(south - rough_1856, R, Y1812, Y1856, INSIDE); claim(south - rough_1856, R, f"1878-03-03..{Y1878}", END, INSIDE + SOUTH)
    claim(rough_1856, R, Y1812, f"{Y1856}..{Y1878}", ROUGH_1856); claim(rough_1856, R, f"{Y1856}..{Y1878}", END, ROUGH_1856)
    claim(russia, "h:republica-rusa", END, found[RUSSIA_1917]["tags"]["end_date"], INSIDE)
    claim(bulgaria, "h:bulgaria-principat", Y1878, "1908-10-05", BULGARIAN); claim(bulgaria, "h:bulgaria-tarat", "1908-10-05", "1913-08-10..1913-08-30", INSIDE + AWAY)

    entities = []
    for unit, (kind, relations, more) in UNITS.items():
        names = dict(more)
        for r in reversed(relations):
            for lang in LANGUAGES:
                if name := found[r]["tags"].get(f"name:{lang}"): names.setdefault(lang, name.replace("ş", "ș").replace("ţ", "ț"))
        entities.append({"id": unit, "level": "state", "type": kind, "names": [{"name": n, "lang": l} for l, n in names.items()], "xref": {"ohm": relations, "wikidata": found[relations[-1]]["tags"].get("wikidata")}})
    head = {"format": 1, "sources": {"ohm": SOURCE}}
    size = write(out / "ohm/states-1775.json", head, entities=entities, claims=explain(claims))

    # the lines; from 1878 and 1881 ohm/borders.json has those of the later relations
    later, lines, dates = defaultdict(lambda: "9999"), {}, defaultdict(list)
    for r, e in load_later().items():
        for ref in ways(e): later[ref] = min(later[ref], period(e)[0])
    for relations in (WALLACHIA, MOLDAVIA, UNITED, OTTOMAN, RUSSIA):
        for r in relations:
            t = found[r]["tags"]
            for ref, m in ways(found[r]).items():
                a, b = t["start_date"], min(t["end_date"], Y1881, later[ref]) if t["end_date"] != "1881-03-14" else min(Y1881, later[ref])
                if a >= b: continue
                dates[ref].append([a, b])
                if ref not in lines: lines[ref] = [[[round(y, 4), round(x, 4)] for y, x in simplify(run)] for run in pieces(m) if len(run) > 1]
    def union(list_):
        merged = []
        for a, b in sorted(list_):
            if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        return merged
    borders = [{"from": a, "to": b, "line": run} for ref in sorted(lines) for run in lines[ref] for a, b in union(dates[ref])]
    labels = [{"unit": u, **({"from": a} if a else {}), "to": b, "at": at} for u, a, b, at in LABELS]
    size2 = write(out / "ohm/borders-1775.json", head, lines=borders, labels=labels)
    print(f"ohm, states since 1775: {len(found)} relations, {len(claims)} claims for {len(places)} places: Wallachia {len(wallachia)} ({len(raia)} of them Ottoman until 1829, {len(rough_1829)} beside that border), Moldavia {len(west)}, "
          f"Bessarabia {len(russia)} (south {len(south)}, beside the border of 1856 {len(rough_1856)}), Dobrogea {len(dobrogea)} (islands {len(danube)}) and {len(bulgaria)}; {len(borders)} border lines; {size/1e6:.1f} + {size2/1e6:.1f} MB")
