"""Communes and counties of 15 July 1931 → site/data/tablou/1931.json.

The ministry's table lists every rural commune of the 71 counties with its villages and its seat, as regrouped by the law
published on 15 July 1931; a supplement lists the towns and the suburban communes. It was transcribed from the scan (the
method is in docs/sources-1930.md) into builders/tables/communes_1931.csv, one row for each village or town:

- no: the commune's number within its county, as printed; empty for the supplement, which has none;
- commune, village: as printed; seat: "yes" for the village of the seat, when it is one of those listed;
- today: the same place in the other files: a village today, a settlement of 1904, or a place of the census of 1956;
- match: how it was found (name, other name, hint, spelling, longer name, far, part, by hand). "part": several are one today.
  In Caliacra and Durostor (from the lists of changes in the Bulgarian Wikipedia) and Bessarabia (handbook of 1988, decree of 1945): "renamed"; "merged", into another
  village later, whose id it then has if both were in one commune; "deserted", so without `today`.
  Suburbs and villages that joined a place of another commune have no `today` either: joined_1931.csv says which place, with the source; the claim's note and links.json repeat it.
  A settlement of 1904 that joined another later keeps the id of 1904 and may be in that file too.

The table names no plasă, so none is given. A place without `today` gets an id of its own and no point on the map."""
import csv, re
from collections import Counter, defaultdict
from articles import key
from common import ROOT, slug, write
from wikidata import id_of

DAY = {"from": "1931-07-15", "to": "1931-07-16", "fromAttested": True, "toAttested": True, "src": ["tablou1931"]}
SOURCE = {
    "title": "Tablou de regruparea comunelor rurale, Ministerul de Interne, Direcțiunea Administrațiunii Locale, București, 1931",
    "url": "https://commons.wikimedia.org/wiki/File:1931_-_Tablou_de_regruparea_comunelor_rurale.pdf", "credit": "scan: dacoromanica.ro",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which village was in which commune and county was transcribed; places matched to today's by name and position.",
}
# Towns that RoHGIS writes otherwise: they are the same units, so they keep its ids.
TOWNS = {"Băile Govora": "govora", "Călărași Tg": "calarasi", "Carmen-Silva": "carmen-sylva", "Cerna-Vodă": "cernavoda", "Filipești-Târg": "filipestii-de-targ", "Gheorgheni": "gheorghieni", "Mercurea-Ciuc": "miercurea-ciuc",
         "Petroșeni": "petrosani", "R.-Sărat": "ramnicu-sarat", "R.-Vâlcea": "ramnicu-valcea", "Recița": "resita", "Roșiorii de Vede": "rosiori-de-vede", "Sft. Gheorghe": "sfantu-gheorghe", "Simleul-Silvaniei": "simleu-silvaniei",
         "Tg.-Jiu": "targu-jiu", "Tg.-Mureș": "targu-mures", "Tg.-Ocna": "targu-ocna", "Tg. Săcuesc": "targu-sacuesc", "Tighina": "bender", "Vâlcov": "vilcov", "Vălenii-de-Munte": "valeni"}


def build(out, items):
    """Returns the links of its communes to today's, and the places that joined another one, for links.json."""
    rows = list(csv.DictReader(open(ROOT / "builders/tables/communes_1931.csv", encoding="utf-8")))
    today = {id_of(q, it): it for q, it in items.items()}
    joined = {(r["county"], r["commune"], r["village"]): r for r in csv.DictReader(open(ROOT / "builders/tables/joined_1931.csv", encoding="utf-8"))}
    lost = joined.keys() - {(r["county"], r["commune"], r["village"]) for r in rows if r["match"] == "merged" and not r["today"] or r["today"].startswith("rohgis:")}
    if lost: raise SystemExit(f"joined_1931.csv: neither a merged place without an id nor a settlement of 1904: {lost}")
    entities, up, same, units, gone = {}, defaultdict(set), {}, {}, {}
    def unit(id_, level, kind, name, **more):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro"}], **more}); return id_

    unit("h:regatul-romaniei", "state", "stat", "Regatul României")
    halves, renamed = defaultdict(list), {(r["today"], r["village"]) for r in rows if r["match"] in ("renamed", "merged", "other name", "by hand", "hint", "far")}
    for r in rows:
        if r["today"]: halves[r["today"]].append(r["village"])
    # the names of 1931 are given where one is not today's (its other names there have no date); then all of them, if several villages are one today
    called = {r["today"] for r in rows if r["today"] in today and (len(halves[r["today"]]) < 2 or (r["today"], r["village"]) in renamed) and key(r["village"]) != key(today[r["today"]]["label"])}
    for r in rows:
        county = unit("h:judet-" + slug(r["county"]), "county", "județ", r["county"])
        up["h:regatul-romaniei", ""].add(county)
        town = r["kind"] == "town"
        which = (r["county"], r["no"], r["commune"], r["kind"])
        if which not in units:
            base = id_ = f"h:oras-{TOWNS.get(r['commune']) or slug(r['commune'])}-{slug(r['county'])}" if town else f"h:comuna-{slug(r['commune'])}-judet-{slug(r['county'])}"; n = 1
            while id_ in entities: n += 1; id_ = f"{base}-{n}"      # two communes of one name in a county: Banila in Storojineț
            units[which] = unit(id_, "commune", "oraș" if town else "comună", r["commune"], **({"skips": ["district"]} if town else {}))
            up[county, "A suburban commune." if r["kind"] == "suburban" else ""].add(id_)
        commune, name, place = units[which], r["village"], r["today"]
        if not place:
            place = base = f"h:sat-{slug(name)}-{commune[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
        several = list(dict.fromkeys(halves.get(place, [])))
        if place in called or place not in today and (len(halves.get(place, [])) < 2 or (place, name) in renamed) or place.startswith("h:"):
            names = entities[unit(place, "village", "oraș" if town else "sat", name)]["names"]
            if name not in [n["name"] for n in names]: names.append({"name": name, "lang": "ro"})      # several old villages are one today
        if not town and place in today and key(name) == key(today[place]["label"]) == key(r["commune"]):
            for p in today[place]["parents"]:
                if p in items and "Q659103" in items[p]["classes"] and key(items[p]["label"]) == key(name): same.setdefault(id_of(p, items[p]), commune)
        note = f"Part of it: the table lists {', '.join(several[:-1])} and {several[-1]}." if len(several) > 1 else ""
        if later := joined.get((r["county"], r["commune"], name)): note = f"Later joined to {later['into']} ({later['source']})."; gone[place] = [place, later["today"], later["source"]]
        up[commune, note].add(place)
    claims = [{"child": sorted(kids), "parent": p, **DAY, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / "tablou/1931.json", {"format": 1, "sources": {"tablou1931": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    kinds = Counter(k for *_, k in units)
    print(f"communes 1931: {len(rows)} places, {dict(kinds)}, {sum(not r['today'] for r in rows)} places not found, {len(same)} communes are communes today, {size/1e6:.1f} MB")
    return [[a, b, "name and seat"] for a, b in sorted(same.items())], [gone[p] for p in sorted(gone)]
