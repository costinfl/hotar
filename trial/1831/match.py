"""Trial: match the villages of 1831 to Hotar's places (RoHGIS 1904, then the dictionary's and today's villages).

    python match.py rows.json out.json [county ...]
"""
import collections, json, math, re, sys, unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "site" / "data"
DROP = r"^(catunu?l?|cat|satul?|slobozia|adunatii(?: ot)?|osebitii|ungurenii ot|deosebiti ot|mosia)\s+"


def fold(t):
    t = re.sub(r"(?<=[^\W\d])\d+(?:\s\d)*$", "", t.strip())           # a footnote number stuck to the name
    t = t.lower().replace("î", "i").replace("â", "i")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", t)).strip()


def key(t):   # endings that changed: -ul/-u/-, -ii/-i, -eoaia, d'intre; sî/su
    ws = [re.sub(r"(ului|ul|ii|le|a|u|i)$", "", w) if len(w) > 4 else w for w in fold(t).split()]
    return " ".join(ws).replace("ea", "e").replace("rn", "m")   # the scan reads rn as m


def close(a, b):
    if a == b: return 0
    if min(len(a), len(b)) < 5 or abs(len(a) - len(b)) > 1: return 9
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def km(a, b): return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 78.5)


def places():
    out = []
    for f, tag in (("rohgis/1904.json", "1904"), ("wikidata/today.json", "today")):
        for e in json.load(open(DATA / f))["entities"]:
            if e["level"] == "village" and e.get("coord"):
                for n in e["names"]:
                    if n["lang"] == "ro": out.append((e["id"], tag, n["name"], key(n["name"]), e["coord"]))
    return out


def median(cs): return tuple(sorted(c[i] for c in cs)[len(cs) // 2] for i in (0, 1))


def main(rows, only):
    """Both readings of a name are tried, the page's own first."""
    first = run([dict(r) for r in rows], only)
    if not any("village2" in r for r in rows): return first
    again = run([{**r, "village": r.get("village2") or r["village"], "estate": r.get("estate2") or r["estate"]} for r in rows], only)
    good = lambda r: {"name": 0, "name without its kind": 1, "almost the name": 2, "part of a village": 3, "a village later divided": 4, "the estate's name": 5}.get(r["how"], 9)
    return [a if good(a) <= good(b) else {**b, "village": a["village"], "estate": a["estate"]} for a, b in zip(first, again)]


def run(rows, only):
    P = places(); by = collections.defaultdict(list)
    for p in P: by[p[3]].append(p)
    rows = [r for r in rows if not only or r["county"] in only]
    names = lambda r: [n for n in (r["village"], r["estate"]) if len(fold(n)) > 2]
    # where a county lies: the median of the names that occur once in RoHGIS
    once = {k: v[0][4] for k, v in by.items() if len({p[0] for p in v if p[1] == "1904"}) == 1}
    centre = {c: median([once[key(r["village"])] for r in rows if r["county"] == c and key(r["village"]) in once]) for c in {r["county"] for r in rows}}
    unit = {}
    for u in {(r["county"], r["unit"]) for r in rows}:
        near = [once[key(r["village"])] for r in rows if (r["county"], r["unit"]) == u and key(r["village"]) in once and km(once[key(r["village"])], centre[u[0]]) < 90]
        unit[u] = median(near) if near else centre[u[0]]
    for r in rows:
        r["match"] = None
        at = unit[(r["county"], r["unit"])]
        name = r["village"] if len(fold(r["village"])) > 2 else r["estate"]
        if len(fold(name)) < 3: r["how"] = "name lost in the scan"; continue
        k = key(name); short = key(re.sub(DROP, "", fold(name)))
        first = key(re.split(r"\s(?:de|din|ot|si)\s", re.sub(DROP, "", fold(name)))[0])
        steps = [("name", {k}), ("name without its kind", {short}), ("almost the name", None),
                 ("part of a village", {first} if len(first) > 4 else set()), ("a village later divided", "prefix"),
                 ("the estate's name", {key(r["estate"])} if len(fold(r["estate"])) > 3 else set())]
        for how, keys in steps:
            if keys == "prefix":
                hits = [p for p in P if len(first) > 4 and p[3].startswith(first + " ") and km(p[4], at) < 30]
                hits = sorted((km(p[4], at), p[1] != "1904", p) for p in hits)
                if hits: r["match"], r["how"], r["matched"], r["km"], r["others"] = hits[0][2][0], how, hits[0][2][2], round(hits[0][0], 1), 0; break
                continue
            hits = [p for x in keys for p in by.get(x, [])] if keys is not None else [p for p in P if p[3][:1] == k[:1] and close(p[3], k) == 1 and km(p[4], at) < 40]
            hits = sorted((km(p[4], at), p[1] != "1904", p) for p in hits if km(p[4], at) < 45)
            if hits:
                best = hits[0]
                same = [h for h in hits if km(h[2][4], best[2][4]) < 4]
                pick = min(same, key=lambda h: (h[1], h[0]))[2]
                r["match"], r["how"], r["matched"], r["km"] = pick[0], how, pick[2], round(best[0], 1)
                r["others"] = len({p[2][0] for p in hits if km(p[2][4], best[2][4]) >= 4 and p[2][1] == "1904"})
                break
        else: r["how"] = "not found"
    return rows


if __name__ == "__main__":
    rows = main(json.load(open(sys.argv[1]))["rows"], sys.argv[3:])
    json.dump(rows, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
    for c in dict.fromkeys(r["county"] for r in rows):
        R = [r for r in rows if r["county"] == c]
        print(c, len(R), "matched", sum(bool(r["match"]) for r in R), dict(collections.Counter(r["how"] for r in R)), "ambiguous", sum(r.get("others", 0) > 0 for r in R))
