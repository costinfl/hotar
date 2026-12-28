"""Communes, raions and regions on 21 February 1956 → site/data/census/1956.json.

The census lists every village under its commune, raion and region. The list was transcribed from the scan (the method is
in docs/sources-1950-1968.md) into builders/tables/census_1956.csv, one row for each village or town:

- commune, village: as printed, in the spelling of 1956 (î, hyphens);
- today: the same place in the other files: a village today, or a settlement of 1904 that is no village today;
- match: how it was found (name, other name, spelling, 1904, part, by hand). "part": several places of the census are one today.
  From the law of 1968 and the decree of 1964 on names: "renamed"; "merged", into another village, whose id it then has if both were in one
  commune; "deserted" (abolished without joining another, or under the Iron Gates lake), so without `today`.
  Places that joined one of another commune, or that were communes of their own in 1931, have no `today` either: joined_1956.csv says
  which place, with the source; the claim's note and links.json repeat it.

A place without `today` gets an id of its own and no point on the map. Nothing is said about any other day."""
import csv, re
from collections import Counter, defaultdict
from articles import key, renamed
from common import ROOT, letters, of_1904, slug, write
from wikidata import id_of

DAY = {"from": "1956-02-21", "to": "1956-02-22", "fromAttested": True, "toAttested": True, "src": ["census1956"]}
SOURCE = {
    "title": "Recensămîntul populației din 21 februarie 1956, Direcția Centrală de Statistică",
    "url": "https://dspace.bcucluj.ro/handle/123456789/164628", "credit": "scan: Biblioteca Centrală Universitară „Lucian Blaga” Cluj-Napoca",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which village was in which commune, raion and region was transcribed; names of raions and regions in today's spelling.",
}
CAPITAL = "Orașul București"
NAMED = {"Ploești": "Ploiești", "Orașul Stalin": "Orașul Stalin"}                # not found by the spelling rule below
FULL = {"Autonomă Maghiară": ("h:regiune-autonoma-maghiara", [("Regiunea Autonomă Maghiară", "ro"), ("Magyar Autonóm Tartomány", "hu")])}


def spelling_1956(name): return re.sub(r"[ -]", "-", name.replace("â", "î").replace("Â", "Î"))


def modern_names(items):
    """Names of units in today's spelling: Tîrgu-Jiu → Târgu Jiu, as a place of that name is written today."""
    spelled = {spelling_1956(it["label"]): it["label"] for it in items.values()}
    return lambda name: NAMED.get(name) or spelled.get(spelling_1956(name)) or re.sub(r"(?<=\w)î(?=\w)", "â", name)


def build(out, items, settlements):
    """Returns the links of its communes to today's, and the places that joined another one, for links.json."""
    rows = list(csv.DictReader(open(ROOT / "builders/tables/census_1956.csv", encoding="utf-8")))
    today = {id_of(q, it): it for q, it in items.items()}
    later = {(r["raion"], r["commune"], r["village"]): r for r in csv.DictReader(open(ROOT / "builders/tables/joined_1956.csv", encoding="utf-8"))}
    lost = later.keys() - {(r["raion"], r["commune"], r["village"]) for r in rows if r["match"] == "merged" and not r["today"]} | {k for k, r in later.items() if r["today"] not in today}
    if lost: raise SystemExit(f"joined_1956.csv: not a merged place without an id, or not into a place of today: {lost}")
    modern, old = modern_names(items), of_1904(settlements)
    entities, up, same, gone = {}, defaultdict(set), {}, []
    def unit(id_, level, kind, name, **more):
        if entities.setdefault(id_, e := {"id": id_, "level": level, "type": kind, "names": name if isinstance(name, list) else [{"name": name, "lang": "ro"}], **more}) != e: raise SystemExit(f"two units of 1956 have one id: {id_}")
        return id_

    unit("h:rpr", "state", "republică", "Republica Populară Română")
    halves, joined = defaultdict(list), {r["today"] for r in rows if r["match"] in ("part", "merged")}
    for r in rows:
        if r["today"] in joined and r["village"]: halves[r["today"]].append(r["village"])
    # the names of 1956 are given where one is not today's (its other names there have no date); then all of them, if several villages are one today
    called = {r["today"] for r in rows if r["today"] in today and r["match"] != "part" and renamed(r["village"] or r["commune"], today[r["today"]]["label"])}
    # an "other name" that is today's but for its ending (Cîrligu, Cârlig), and the names that the map of 1904 has not (Strachina, there Stracova)
    called |= {r["today"] for r in rows if r["match"] == "other name" and r["today"] in today and letters(r["village"] or r["commune"]) != letters(today[r["today"]]["label"])}
    called |= {r["today"] for r in rows if r["today"] in old and r["match"] not in ("part", "merged") and letters(r["village"] or r["commune"]) not in old[r["today"]]}
    for r in rows:
        if r["region"] == CAPITAL: region = unit("h:oras-bucuresti-republican", "region", "oraș", "București")
        elif r["region"] in FULL:
            id_, names = FULL[r["region"]]; region = unit(id_, "region", "regiune", [{"name": n, "lang": l} for n, l in names], full=True)
        else: region = unit("h:regiune-" + slug(modern(r["region"])), "region", "regiune", modern(r["region"]))
        up["h:rpr"].add(region)
        raion = r["raion"] and unit("h:raion-" + slug(modern(r["raion"])), "district", "raion", modern(r["raion"]))
        if raion: up[region].add(raion)
        town = r["kind"] == "town"
        where = "raion-" + slug(modern(r["raion"])) if raion else region[2:]
        commune = unit(f"h:{'oras' if town else 'comuna'}-{slug(modern(r['commune']))}-{where}", "commune", "oraș" if town else "comună", modern(r["commune"]), **({} if raion else {"skips": ["district"]}))
        up[raion or region].add(commune)
        name, place = r["village"] or r["commune"], r["today"]
        if not place:
            place = base = f"h:sat-{slug(name)}-{commune[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
            unit(place, "village", "oraș" if town else "sat", name)
        elif place not in today and place not in old: raise SystemExit(f"census 1956: {place} ({name}) is not in Wikidata's list or on the map of 1904")
        if place in called and not (place in old and r["match"] == "merged"):
            names = entities.setdefault(place, {"id": place, "level": "village", "type": "sat", "names": []})["names"]    # several old villages can be one today
            if name not in [n["name"] for n in names]: names.append({"name": name, "lang": "ro"})
        if place in today:
            it = today[place]
            if not town and key(name) == key(it["label"]) == key(r["commune"]):
                for p in it["parents"]:
                    if p in items and "Q659103" in items[p]["classes"] and key(items[p]["label"]) == key(name): same[id_of(p, items[p])] = commune
        several = list(dict.fromkeys(halves.get(place, [])))
        note = f"Part of it: the census lists {', '.join(several[:-1])} and {several[-1]}." if len(several) > 1 else ""
        if j := later.get((r["raion"], r["commune"], r["village"])): note = f"Later joined to {j['into']} ({j['source']})."; gone.append([place, j["today"], j["source"]])
        up[commune, note].add(place) if note else up[commune].add(place)
    claims = [{"child": sorted(kids), "parent": p if isinstance(p, str) else p[0], **DAY, **({} if isinstance(p, str) else {"note": p[1]})} for p, kids in up.items()]
    size = write(out / "census/1956.json", {"format": 1, "sources": {"census1956": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    count = Counter(e["type"] if e["level"] != "village" else "no place today" for e in entities.values() if e["level"] != "village" or e["id"].startswith("h:"))
    print(f"census 1956: {len(rows)} places, {dict(count)}, {len(same)} communes are communes today, {size/1e6:.1f} MB")
    return [[a, b, "name and seat"] for a, b in sorted(same.items())], sorted(gone)
