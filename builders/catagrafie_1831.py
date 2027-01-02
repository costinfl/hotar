"""Plăși, plaiuri and counties of Wallachia in 1831 → site/data/catagrafie/1831.json.

The census of 1831 (Obșteasca catagrafie) lists the villages of the 18 counties by plasă or plai. The originals burned in 1944,
except those of Dolj; the tables were rebuilt from the state archives and printed in 1999. Which village was in which plasă was read
from the scan (the method is in docs/sources-1831.md) into builders/tables/catagrafie_1831.csv, one row for each village:

- county, kind, unit: as printed (Saac is Săcuieni, Slam Râmnic is Râmnicu Sărat); no: its row in the plasă;
- village: as printed, in today's letters (ș, ț); a row with two villages is two rows with one number, if one of them was found;
- today: the same place in the other files: a village today, or a settlement of 1904;
- match: how it was found: name; spelling (Vârbicioara, Verbicioara); nearest (two places of the name are near, this one is nearer);
  part (Murta de Jos and Murta de Sus are Murta); longer name; without its kind (Cătunul Surlari, Surlari); dictionary (a dictionary of
  1892–1902 says that it is another name of the place); joined (a dictionary says that it has become a part of the place); owner (the
  census adds the owner: Cațichea Mitropoliei, Cațichea); article (an article of the Romanian Wikipedia says that it is another name of
  the place) and article joined (that it has become a part of it); divided (one village then, two or three now: their ids, with | between
  them).
  Without `today`: several (which one is not clear), far (the only place of the name is too far away), taken (another row is that
  place), other state (the only place of the name was in Moldavia or Dobrogea), or empty: not found.

There were no communes before 1864, so none is given. A place without `today` gets an id of its own and no point on the map."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, plain, slug, write

DAY = {"from": "1831-01-01", "to": "1832-01-01", "fromAttested": True, "toAttested": True, "src": ["catagrafie1831"]}     # the year is known, not the day
SOURCE = {
    "title": "Catagrafia obștească a Țării Românești din 1831, ed. I. Donat, I. Pătroiu, D. Ciobotea, Craiova, 1999",
    "url": "https://archive.org/details/catagrafia-tarii-romanesti-din-1831", "credit": "Ion Donat, Ion Pătroiu, Dinică Ciobotea",
    "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "changes": "Only which village was in which plasă and county was read; places matched to today's by name and position.",
}
COUNTIES = {"Saac": ("sacuieni", ["Săcuieni", "Saac"]), "Slam Râmnic": ("ramnicu-sarat", ["Râmnicu Sărat", "Slam Râmnic"])}     # as named in the other files, then as printed


def known(out):
    """The names of the places in the files that are already built."""
    names = defaultdict(set)
    for path in ("rohgis/1904.json", "wikidata/today.json"):
        for e in json.loads((out / path).read_text(encoding="utf-8"))["entities"]:
            if e["level"] == "village": names[e["id"]] |= {plain(n["name"]) for n in e["names"] if n["lang"] == "ro"}
    return names


def build(out):
    rows = list(csv.DictReader(open(ROOT / "builders/tables/catagrafie_1831.csv", encoding="utf-8")))
    names = known(out)
    lost = [p for r in rows for p in r["today"].split("|") if p and p not in names]
    if lost: raise SystemExit(f"catagrafie_1831.csv: not in the other files: {lost}")
    entities, up, here = {}, defaultdict(set), defaultdict(list)
    def unit(id_, level, kind, *called):
        entities.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": n, "lang": "ro"} for n in called]}); return id_

    unit("h:tara-romaneasca", "state", "principat", "Țara Românească")
    for r in rows:
        for p in filter(None, r["today"].split("|")): here[p].append(r["village"])
    for r in rows:
        where, called = COUNTIES.get(r["county"], (slug(r["county"]), [r["county"]]))
        county = unit(f"h:judet-{where}", "county", "județ", *called)
        district = unit(f"h:{slug(r['kind'])}-{slug(r['unit'])}-{where}", "district", r["kind"], r["unit"])
        up["h:tara-romaneasca", ""].add(county); up[county, ""].add(district)
        name, place, note = r["village"], r["today"], ""
        if r["match"] == "divided":
            for p in place.split("|"):
                names_ = entities[unit(p, "village", "sat")]["names"]
                if plain(name) not in names[p] and name not in [n["name"] for n in names_]: names_.append({"name": name, "lang": "ro"})
                up[district, f"The census lists {name}, one village where there are {len(place.split('|'))} today."].add(p)
            continue
        if not place:
            place = base = f"h:sat-{slug(name)}-{district[2:]}"; n = 1
            while place in entities: n += 1; place = f"{base}-{n}"
            unit(place, "village", "sat", name)
        else:
            several = list(dict.fromkeys(here[place]))
            if plain(name) not in names[place]:
                old = entities[unit(place, "village", "sat")]["names"]
                if name not in [n["name"] for n in old]: old.append({"name": name, "lang": "ro"})
            if len(several) > 1: note = f"Part of it: the census lists {', '.join(several[:-1])} and {several[-1]}."
            elif len(here[place]) > 1: note = f"Part of it: the census lists {name} {len(here[place])} times."
            elif r["match"] in ("part", "longer name", "without its kind", "owner"): note = f"The census lists {name}."
            elif r["match"] == "dictionary": note = f"The census lists {name}: another name of it, by a dictionary of 1892–1902."
            elif r["match"] == "article": note = f"The census lists {name}: another name of it, by the Romanian Wikipedia."
            elif r["match"] == "article joined": note = f"The census lists {name}, which later became a part of it, by the Romanian Wikipedia."
            elif r["match"] == "joined": note = f"The census lists {name}, which later became a part of it, by a dictionary of 1892–1902."
            elif r["match"] == "nearest": note = "Matched by name; another place of this name is not much farther away."
        up[district, note].add(place)
    claims = [{"child": sorted(kids), "parent": p, **DAY, **({"note": note} if note else {})} for (p, note), kids in up.items()]
    size = write(out / "catagrafie/1831.json", {"format": 1, "sources": {"catagrafie1831": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=claims)
    kinds = Counter(e["type"] for e in entities.values() if e["level"] != "village")
    print(f"census 1831: {len(rows)} villages, {dict(kinds)}, {sum(not r['today'] for r in rows)} not found, {size/1e6:.1f} MB")
