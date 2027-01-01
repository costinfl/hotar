"""Communes and counties of 1941 → site/data/indicator/1941.json.

The alphabetical index of the *Indicatorul localităților din România* gives the commune and the county of every place of the census of
6 April 1941. Bessarabia and northern Bukovina, regained in July 1941, were counted in August-October. Northern Transylvania and southern
Dobruja were not in Romania. It was read from the scan (the method is in docs/sources-1938-1950.md) into builders/tables/communes_1941.csv:

- commune, village: as printed, misprints corrected where the book's errata or its other lines show them; town: whose suburb the commune is;
- page: the printed page of the index;
- today: the same place in the other files; match: how it was found. "1931": as a place of the table of 1931 with that name;
  "1931 spelling", "spelling": a name nearly the same, near by; "part": the same place as another one of the list; "other name": another name of it,
  mostly from the footnotes of the book; "longer name": one of the two has an addition; "by hand". A place that joined one of another commune
  later and has no `today` is in joined_1941.csv, with the source;
- unit: the commune's id, where it is not the one its name gives: the id it has in the table of 1931.

The index leaves the plăși out, so none is given. A place without `today` gets an id of its own and no point on the map."""
import csv
from collections import Counter, defaultdict
from articles import key
from common import ROOT, slug, write
from wikidata import id_of

CENSUS = {"from": "1941-04-06", "to": "1941-04-07", "fromAttested": True, "toAttested": True, "src": ["indicator1941"]}
AFTER = {"from": "1941-08-01..1941-10-31", "to": "1941-11-01", "fromAttested": True, "toAttested": True, "src": ["indicator1941"]}
EAST = {"Bălți", "Cahul", "Cetatea-Albă", "Chilia", "Hotin", "Ismail", "Lăpușna", "Orhei", "Soroca", "Tighina", "Cernăuți", "Storojineț"}       # counted in August-October
SOURCE = {
    "title": "Indicatorul localităților din România. Datele recensământului general din 6 aprilie 1941, Institutul Central de Statistică, București, 1943",
    "url": "https://bp-soroca.md/soroca/Indicatorul%20localitatilor%20din%20Romania%201941.pdf", "credit": "scan: cimec.ro",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which village was in which commune and county was transcribed; places matched to today's by name and position.",
}


def build(out, items, linked):
    """Returns the links of its communes to today's, where the table of 1931 (`linked`) has none, and the places that joined another one, for links.json."""
    rows = list(csv.DictReader(open(ROOT / "builders/tables/communes_1941.csv", encoding="utf-8")))
    today = {id_of(q, it): it for q, it in items.items()}
    later = {(r["county"], r["commune"], r["village"]): r for r in csv.DictReader(open(ROOT / "builders/tables/joined_1941.csv", encoding="utf-8"))}
    lost = later.keys() - {(r["county"], r["commune"], r["village"]) for r in rows if not r["today"]}
    if lost: raise SystemExit(f"joined_1941.csv: not a place without an id: {lost}")
    gone = []
    entities, up, same, units, halves, abroad = {}, defaultdict(set), {}, {}, defaultdict(list), defaultdict(list)
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro"}], **more}); return id_

    unit("h:regatul-romaniei", "state", "stat", "Regatul României")
    which = lambda r: (r["county"], r["commune"], r["kind"], r["unit"])
    for r in rows:
        if r["today"]: halves[r["today"]].append(r["village"]); abroad[which(r)].append(r["today"].startswith(("cuatm:", "katottg:")))
    has_today, joined = {a for a, *_ in linked}, {b for _, b, *_ in linked}
    for r in rows:
        county, town, w = unit("h:judet-" + slug(r["county"]), "county", "județ", r["county"]), r["kind"] == "town", which(r)
        # The Herța area and northern Bukovina are in counties that were otherwise counted in April
        late = r["county"] in EAST or 2 * sum(abroad[w]) > len(abroad[w])
        up["h:regatul-romaniei", r["county"] in EAST, ""].add(county)
        if w not in units:
            id_ = r["unit"] or (f"h:oras-{slug(r['commune'])}-{slug(r['county'])}" if town else f"h:comuna-{slug(r['commune'])}-judet-{slug(r['county'])}")
            if id_ in entities: raise SystemExit(f"communes_1941.csv: two communes with the id {id_}")
            units[w] = unit(id_, "commune", "oraș" if town else "comună", r["commune"], **({"skips": ["district"]} if town else {}))
            up[county, late, f"A suburban commune of {r['town']}." if r["town"] else ""].add(id_)
        commune, name, place = units[w], r["village"], r["today"]
        if not place:
            place = base = f"h:sat-{slug(name)}-{commune[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
        several = list(dict.fromkeys(halves.get(place, [])))
        if place not in today or key(name) != key(today[place]["label"]) and (len(several) < 2 or r["match"] == "other name"):
            names = entities[unit(place, "village", "oraș" if town else "sat", name)]["names"]
            if name not in [n["name"] for n in names]: names.append({"name": name, "lang": "ro"})
        if not town and commune not in joined and place in today and key(name) == key(today[place]["label"]) == key(r["commune"]):
            for p in today[place]["parents"]:
                if p in items and "Q659103" in items[p]["classes"] and key(items[p]["label"]) == key(name) and id_of(p, items[p]) not in has_today: same.setdefault(id_of(p, items[p]), commune)
        note = f"Part of it: the index lists {', '.join(several[:-1])} and {several[-1]}." if len(several) > 1 else ""
        if j := later.get((r["county"], r["commune"], name)): note = f"Later joined to {j['into']} ({j['source']})."; gone.append([place, j["today"], j["source"]])
        up[commune, late, note].add(place)
    claims = [{"child": sorted(kids), "parent": p, **(AFTER if late else CENSUS), **({"note": note} if note else {})} for (p, late, note), kids in up.items()]
    size = write(out / "indicator/1941.json", {"format": 1, "sources": {"indicator1941": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    print(f"communes 1941: {len(rows)} places, {dict(Counter(k for _, _, k, _ in units))}, {sum(not r['today'] for r in rows)} places not found, {len(same)} more communes are communes today, {size/1e6:.1f} MB")
    return [[a, b, "name and seat"] for a, b in sorted(same.items())], gone
