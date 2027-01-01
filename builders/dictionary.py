"""Plasă and commune around 1900, from the *Marele dicționar geografic* (1898-1902) → site/data/dictionary/c1900.json.

The articles are not dated, so every claim is "possible" for 1898-1902. A commune's plasă is decided by a vote among
the articles of the commune and of its villages; the plăși that lose the vote are kept as claims, without the mark.
Returns the links to RoHGIS's settlements and communes, for links.json."""
import csv, re
from collections import Counter, defaultdict
from common import ROOT, km, slug, write
from articles import COUNTIES, close, key, load

WHEN = {"from": "1898..1902", "to": "1898..1902", "src": ["dictionary"]}
NAMES = {c["code"]: c["name"] for c in COUNTIES}
SOURCE = {
    "title": "Marele dicționar geografic al Romîniei, 1898–1902", "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "url": "https://mariuscomper.uk/satul-tau-la-1900/", "credit": "Marius Comper",
    "changes": "The book (Lahovari, Brătianu, Tocilescu) is in the public domain; the split into articles is by Marius Comper. Only the plasă, commune and county were extracted from the articles.",
}
PLASI, PLAI = defaultdict(list), set()
for row in csv.DictReader(open(ROOT / "builders/tables/plasi_1900.csv", encoding="utf-8")):
    PLASI[row["county"]].append((row["name"], [key(n) for n in [row["name"], *row["also_read_as"].split(";")] if n]))
    if row["type"] == "plai": PLAI.add((row["county"], row["name"]))


def plasa_of(county, read):
    """The plasă of the reviewed table that a reading stands for, or None. "Siretul" is not enough where there are two."""
    k, options = key(read), PLASI.get(county, [])
    exact = [name for name, keys in options if k in keys]
    if exact: return exact[0]
    near = [name for name, keys in options if any(close(k, other) for other in keys)]
    return near[0] if len(near) == 1 else None


def is_plai(county, name): return (county, name) in PLAI


def county_by_plasa(article):
    """For the few articles whose county cannot be read: the county, if only one has a plasă of the name read."""
    k = article.plasa and key(article.plasa)
    found = [c for c, options in PLASI.items() if any(k in keys for _, keys in options)] if k else []
    return found[0] if len(found) == 1 else None


def find(name, by_key):
    """The communes that a reading of a commune's name can stand for."""
    k = key(name)
    if k in by_key: return by_key[k]
    near = [o for o in by_key if close(k, o)]
    return by_key[near[0]] if len(near) == 1 else []


def read(settlements):
    """Communes and villages of the dictionary, each village with its commune where the article names one we can identify."""
    fixes = {(int(r["article"]), r["field"]): r["value"] for r in csv.DictReader(open(ROOT / "builders/tables/dictionary_fixes.csv", encoding="utf-8"))}
    articles = [a._replace(county=fixes[a.n, "county"]) if (a.n, "county") in fixes else a if a.county else a._replace(county=county_by_plasa(a)) for a in load()]
    articles = [a for a in articles if a.county]
    in_rohgis = defaultdict(set)
    for r in settlements:
        if r["county"]:
            for n in [r["nume"], *r["nume_alt"].split(",")]: in_rohgis[r["county"]].add(key(n))
    communes, by_key = {}, defaultdict(lambda: defaultdict(list))
    for a in sorted((a for a in articles if a.level == "commune"), key=lambda a: (a.kind != "com. rur.", a.n)):
        k, plasa = key(a.names[0]), a.plasa and plasa_of(a.county, a.plasa)
        same = [d for d in by_key[a.county][k] if a.kind != "com. rur." or not plasa or not communes[d]["own"] or communes[d]["own"] == plasa]
        if same: continue                                    # a town has two articles, "oraş" and "com. urb."
        d = f"dict:{a.n}"
        communes[d] = {"id": d, "name": a.names, "county": a.county, "own": plasa, "votes": Counter([plasa] if plasa else []), "villages": [], "at": (a.volume, a.page), "type": "comună" if a.kind != "oraş" else "oraș"}
        by_key[a.county][k].append(d)
    villages = [{"id": f"dict:{a.n}", "name": a.names, "county": a.county, "plasa": a.plasa and plasa_of(a.county, a.plasa), "read": a.commune, "commune": None, "at": (a.volume, a.page), "type": {"cătun": "cătun", "tîrg": "târg"}.get(a.kind, "sat")}
                for a in articles if a.level == "village"]
    # a commune without an article of its own counts if two articles name it, or if one does and a settlement has its name
    unknown = defaultdict(list)
    for v in villages:
        if v["read"] and not find(v["read"], by_key[v["county"]]): unknown[v["county"], key(v["read"])].append(v)
    for (county, k), group in sorted(unknown.items()):
        if len(k) > 3 and (len(group) > 1 or k in in_rohgis[county]):
            name = Counter(v["read"] for v in group).most_common(1)[0][0].replace("ş", "ș").replace("ţ", "ț").replace("Ş", "Ș").replace("Ţ", "Ț")
            d = f"dict:c-{slug(NAMES[county])}-{slug(name)}"
            if d in communes: continue
            communes[d] = {"id": d, "name": [name], "county": county, "own": None, "votes": Counter(), "villages": [], "at": None, "type": "comună"}
            by_key[county][k].append(d)
    for v in villages:
        options = find(v["read"], by_key[v["county"]]) if v["read"] else []
        if len(options) > 1: options = [d for d in options if v["plasa"] and communes[d]["own"] == v["plasa"]]
        if fixed := fixes.get((int(v["id"][5:]), "commune")): options = [f"dict:{fixed}"]
        if len(options) == 1:
            v["commune"] = options[0]
            communes[options[0]]["villages"].append(v)
            if v["plasa"]: communes[options[0]]["votes"][v["plasa"]] += 1
    return communes, villages


def by_hand(communes):
    """{dictionary id: RoHGIS commune} from builders/tables/communes_1904.csv; its names correct what the scan misread."""
    pairs = {}
    for r in csv.DictReader(open(ROOT / "builders/tables/communes_1904.csv", encoding="utf-8")):
        d, code = r["dictionary"], r["rohgis"]
        if d not in communes: raise SystemExit(f"communes_1904.csv: {d} is not a commune of the dictionary")
        if d in pairs or code in pairs.values(): raise SystemExit(f"communes_1904.csv: {code} or {d} is there twice")
        if communes[d]["county"] != code[8:10]: raise SystemExit(f"communes_1904.csv: {code} and {d} are in two counties")
        if r["name"] != communes[d]["name"][0]: communes[d]["name"] = [r["name"]]
        pairs[d] = code
    return pairs


def link(communes, villages, settlements):
    """[dictionary id, RoHGIS id] pairs. Names are compared inside one county; the commune settles equal names."""
    here, by_code = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for r in settlements:
        if not r["county"]: continue
        r["keys"] = {key(n) for n in [r["nume"], *r["nume_alt"].split(",")] if n.strip()}
        for k in r["keys"]: here[r["county"]][k].append(r)
        by_code[r["commune"]].append(r)
    count = Counter((v["county"], key(v["name"][0])) for v in villages)
    # 1. how strongly each 1904 commune and each dictionary commune belong together
    score = defaultdict(Counter)
    for v in villages:
        found = here[v["county"]].get(key(v["name"][0]), [])
        if v["commune"] and len(found) == 1 and count[v["county"], key(v["name"][0])] == 1: score[found[0]["commune"]][v["commune"]] += 1
    for d, c in communes.items():
        found = {r["commune"] for r in here[c["county"]].get(key(c["name"][0]), [])}
        for code in found: score[code][d] += 1.5 if len(found) == 1 else 0.6
        if not found:                                        # commune Bengești: villages Bengeștii de Sus and Bengeștii de Jos
            k = key(c["name"][0])
            found = {r["commune"] for o, rows in here[c["county"]].items() if len(k) > 4 and re.match(re.escape(k) + "i?(de|din)", o) for r in rows}
            if len(found) == 1: score[found.pop()][d] += 1.5
    back = defaultdict(Counter)
    for code, options in score.items():
        for d, n in options.items(): back[d][code] = n
    def first(options):
        top = options.most_common(2)
        return top[0][0] if top and top[0][1] >= 1.5 and (len(top) == 1 or top[0][1] > top[1][1]) else None
    pairs = {d: code for code in score if (d := first(score[code])) and first(back[d]) == code}
    decided = by_hand(communes)
    pairs = {d: code for d, code in pairs.items() if d not in decided and code not in decided.values()} | decided
    # what is left: the same name, or one or two letters apart, if it fits only one commune on each side
    for same_key in (lambda a, b: a == b, close):
        free_codes = {code: {k for r in rows for k in r["keys"]} for code, rows in by_code.items() if code not in set(pairs.values())}
        fits = {d: [code for code, ks in free_codes.items() if code[8:10] == c["county"] and any(same_key(key(c["name"][0]), k) for k in ks)] for d, c in communes.items() if d not in pairs}
        wanted = Counter(code for codes in fits.values() for code in codes)
        pairs.update({d: codes[0] for d, codes in fits.items() if len(codes) == 1 and wanted[codes[0]] == 1})
    # 2. villages: in the linked commune first, then by a name that is unique in the county and not far from the commune
    linked, taken, rejected = {}, set(), 0
    def near(r, v):
        code = pairs.get(v["commune"])
        if not code or not r["coord"]: return True
        return any(o["coord"] and km(o["coord"], r["coord"]) < 10 for o in by_code[code])
    for step in ("commune", "commune-spelling", "county"):
        for v in villages:
            if v["id"] in linked: continue
            ks, code = {key(n) for n in v["name"]}, pairs.get(v["commune"])
            if step == "county":
                found = [r for k in ks for r in here[v["county"]].get(k, [])]
                if len(found) != 1 or count[v["county"], key(v["name"][0])] != 1: continue
                if not near(found[0], v): rejected += 1; continue
            else: found = [r for r in by_code.get(code, []) if (ks & r["keys"] if step == "commune" else any(close(a, b) for a in ks for b in r["keys"]))]
            if len(found) == 1 and found[0]["id"] not in taken: linked[v["id"]] = found[0]["id"]; taken.add(found[0]["id"])
    return pairs, linked, rejected, by_code


def build(out, settlements):
    communes, villages = read(settlements)
    pairs, linked, rejected, by_code = link(communes, villages, settlements)
    entities, claims, used, tally = [], [], defaultdict(set), Counter()
    county = lambda c: "h:judet-" + slug(NAMES[c])
    plasa = lambda c, name: f"h:{'plai' if is_plai(c, name) else 'plasa'}-{slug(name)}-{slug(NAMES[c])}"
    def names(item): return [{"name": n, "lang": "ro"} for n in item["name"]]
    def xref(item): return {"xref": {"dictionary": "vol. {}, p. {}".format(*item["at"])}} if item["at"] else {}
    taken, by_commune = set(linked.values()), defaultdict(list)
    for v in villages:
        up = v["commune"] or (v["plasa"] and plasa(v["county"], v["plasa"])) or county(v["county"])
        if not v["commune"] and not v["plasa"] and v["id"] not in linked: continue       # "see …" and nothing else
        entities.append({"id": v["id"], "level": "village", "type": v["type"], "names": names(v), **xref(v)})
        if v["plasa"]: used[v["county"]].add(v["plasa"])
        by_commune[up].append(v["id"])
    claims += [{"child": sorted(ids), "parent": up, **WHEN} for up, ids in sorted(by_commune.items())]
    for d, c in sorted(communes.items()):
        entities.append({"id": d, "level": "commune", "type": c["type"], "names": names(c), **xref(c)})
        inside, k = by_code.get(pairs.get(d), []), key(c["name"][0])
        seats = [r for r in inside if k in r["keys"]] or [r for r in inside if any(close(k, o) for o in r["keys"])]
        seats = [r["id"] for r in seats if r["id"] not in taken] if len(seats) == 1 else []
        if len(seats) == 1:
            tally["seat"] += 1
            claims.append({"child": seats[0], "parent": d, **WHEN, "note": "The dictionary has an article for the commune only; the village has the commune's name."})
        votes, total = c["votes"].most_common(), sum(c["votes"].values())
        tally["none" if not votes else "agreed" if len(votes) == 1 else "conflict"] += 1
        if not votes: claims.append({"child": d, "parent": county(c["county"]), **WHEN})
        lead = [p for p, n in votes if n == votes[0][1]]
        winner = lead[0] if len(lead) == 1 else c["own"] if c["own"] in lead else None
        for p, n in votes:
            used[c["county"]].add(p)
            claim = {"child": d, "parent": plasa(c["county"], p), **WHEN}
            if len(votes) > 1:
                claim["note"] = f"{n} of {total} articles about the commune and its villages name this plasă."
                if p == winner: claim["preferred"] = True
                if p == winner and len(lead) > 1: claim["note"] += " The commune's own article does."
            claims.append(claim)
    for c in sorted(used):
        entities.append({"id": county(c), "level": "county", "type": "județ", "names": [{"name": NAMES[c], "lang": "ro"}]})
        for p in sorted(used[c]):
            entities.append({"id": plasa(c, p), "level": "district", "type": "plai" if is_plai(c, p) else "plasă", "names": [{"name": p, "lang": "ro"}]})
        claims.append({"child": [plasa(c, p) for p in sorted(used[c])], "parent": county(c), **WHEN})
    size = write(out / "dictionary/c1900.json", {"format": 1, "sources": {"dictionary": SOURCE}}, entities=entities, claims=claims)
    same = [[b, a, "name, commune and county"] for a, b in sorted(linked.items())] + [[b, a, "name and villages"] for a, b in sorted(pairs.items())]
    print(f"dictionary: {len(communes)} communes ({tally['agreed']} one plasă, {tally['conflict']} conflicts, {tally['none']} none), {len(villages)} villages, "
          f"{sum(bool(v['commune']) for v in villages)} with a commune; linked {len(linked)} villages + {tally['seat']} seats, {len(pairs)} of {len(by_code)} communes; {rejected} too far; {size/1e6:.1f} MB")
    return same, {"communes": communes, "villages": villages, "pairs": pairs, "linked": linked}


if __name__ == "__main__":
    import rohgis_1904
    build(ROOT / "site/data", rohgis_1904.load())
