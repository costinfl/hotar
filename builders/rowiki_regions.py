"""Which region each raion was in, 1950-1968, from the articles of ro.wikipedia on the regions (CC BY-SA) → site/data/rowiki/regions.json.

builders/tables/regions.csv has one row for each list of raions: the region, the years of the list (the reforms of 1950, 1952, 1956 and 1960, and the
end in 1968; 1959 and 1964 where an article says so), the article with its revision, and the raions, by the names that they have in the census of 1956.
Two articles can give a raion to two regions in the same years (Vaslui 1952-1956): both are shown.

The articles do not say which villages a raion had. That is known only for 21 February 1956, from the census. A raion that is in the lists of
other years under the same name is taken to have had the same villages, but only as "possible": before and after that day its limits may have changed.
Where Varga's directory has a village in another raion in the census of 1966, that ends before the day of that census.
The regional towns, which were in no raion, go with the raion of their name or with the region whose seat they were."""
import csv, json
from collections import defaultdict
from common import ROOT, slug, write
from varga import rows as varga_rows

SOURCE = {
    "title": "Wikipedia în limba română, articolele regiunilor", "url": "https://ro.wikipedia.org/wiki/Regiunile_Republicii_Populare_Rom%C3%A2ne", "credit": "autorii Wikipediei",
    "licence": "CC BY-SA 4.0", "licence_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "changes": "Only the raions of each region and the years were taken. The days are those of the laws. The villages of a raion are those of the census of 1956.",
}
DAY = "1956-02-21"
# law 5/1950, decree 331/1952, decree 12/1956, law 3/1960, law 2/1968; a month where the day it took effect is not known
STARTS = {"1950": "1950-09", "1952": "1952-09", "1956": "1956-01-10", "1959": "1959", "1960": "1960-12", "1964": "1964", "1968": "1968-02-17"}
FULL = {"Autonomă Maghiară": ("h:regiune-autonoma-maghiara", [("Regiunea Autonomă Maghiară", "ro"), ("Magyar Autonóm Tartomány", "hu")]),
        "Mureș-Autonomă Maghiară": ("h:regiune-mures-autonoma-maghiara", [("Regiunea Mureș-Autonomă Maghiară", "ro"), ("Maros-Magyar Autonóm Tartomány", "hu")])}
# regional towns without a raion or region of their name in some years: the region by year
TOWNS = {"Orașul Stalin": {"1950": "Stalin", "1952": "Stalin", "1956": "Stalin", "1960": "Brașov"}, "Reșița": {"1960": "Banat"},
         "Techirghiol": "Constanța", "Vasile Roaită": "Constanța"}
ERAS = ["1950", "1952", "1956", "1960"]


def build(out):
    lists = list(csv.DictReader(open(ROOT / "builders/tables/regions.csv", encoding="utf-8")))
    census = json.loads((out / "census/1956.json").read_text(encoding="utf-8"))
    known, kids = {e["id"]: e for e in census["entities"]}, defaultdict(set)
    for c in census["claims"]: kids[c["parent"]] |= set(c["child"])
    level = lambda i: known[i]["level"] if i in known else "village"
    villages = lambda unit: {v for k in kids[unit] for v in (kids[k] if level(k) == "commune" else ())}
    entities, claims, regions, inside = {}, defaultdict(set), {}, defaultdict(set)      # inside: (era, raion) → regions

    def region(name):
        id_, names = FULL.get(name, ("h:regiune-" + slug(name), [(name, "ro")]))
        return entities.setdefault(id_, {"id": id_, "level": "region", "type": "regiune", "names": [{"name": n, "lang": l} for n, l in names], **({"full": True} if name in FULL else {})})["id"]

    raions = {i: r for r, ks in kids.items() if r in known and level(r) == "region" for i in ks if level(i) == "district"}
    rowiki = {e["id"] for e in json.loads((out / "rowiki/1950.json").read_text(encoding="utf-8"))["entities"]}
    for r in lists:
        for name in r["raions"].split("; "):
            raion = "h:raion-" + slug(name)
            for era in ERAS:
                if r["from"] <= era < r["to"]: inside[era, raion].add(region(r["region"]))
            if raion not in raions and raion not in rowiki: continue                # no place is known to have been in it
            entities[raion] = {"id": raion, "level": "district", "type": "raion", "names": [{"name": known[raion]["names"][0]["name"] if raion in known else name, "lang": "ro"}]}
            claims[region(r["region"]), STARTS[r["from"]], STARTS[r["to"]], f"Article „{r['article']}”, revision {r['revision']}."].add(raion)

    end = lambda era: {"1950": "1952-08", "1952": "1956-01-09", "1956": "1960-12", "1960": "1968-02-16"}[era]
    later = {r["today"]: "h:raion-" + slug(r["raion_1966"]) if r["raion_1966"] else "" for r in varga_rows() if r["region_1966"]}
    def around(child, parent, eras, note, until=None):
        """Known on the day of the census, possible in the other years from the first to the last of `eras`."""
        claims[parent, f"{STARTS[min(eras)]}..{DAY}", f"1956-02-22..{until or end(max(eras))}", note] |= child

    for raion, there in raions.items():
        entities.setdefault(raion, known[raion]); entities.setdefault(there, known[there])
        eras = {e for e in ERAS if inside[e, raion]} | {"1956"}
        note = "The villages that it had in the census of 1956; before and after, its limits may have been others."
        left = {v for v in villages(raion) if later.get(v, raion) != raion} if "1960" in eras else set()
        around(villages(raion) - left, raion, eras, note)
        if left: around(left, raion, eras, note, "1966-03-14")
        if not inside["1956", raion]: around({raion}, there, {"1956"}, "The region is that of the census of 1956.")
    towns = 0
    for there in {r for r in kids if r in known and level(r) == "region"}:
        for town in (k for k in kids[there] if level(k) == "commune"):
            name, towns, spots = known[town]["names"][0]["name"], towns + 1, kids[town]
            fixed = TOWNS.get(name, {})
            by_era = defaultdict(set)
            for era in ERAS:
                if there == "h:oras-bucuresti-republican": found = {there}; entities[there] = known[there]
                elif isinstance(fixed, str): found = inside[era, "h:raion-" + slug(fixed)]
                elif era in fixed: found = {region(fixed[era])}
                else: found = inside[era, "h:raion-" + slug(name)] or {region(r["region"]) for r in lists if r["region"] == name and r["from"] <= era < r["to"]}
                if era == "1956": found = {there}
                for f in found: by_era[f].add(era)
            for f, eras in by_era.items():
                entities.setdefault(f, known.get(f))
                note = "A town under the region itself, in the census of 1956; in the other years by the raion or the region of its name."
                if "1956" in eras: around(set(spots), f, eras, note)
                else:
                    for era in eras: claims[f, f"{STARTS[era]}..{end(era)}", f"{STARTS[era]}..{end(era)}", note] |= spots
    rows = [{"child": sorted(ks), "parent": p, "from": a, "to": b, "src": ["rowikiregions"], "note": note} for (p, a, b, note), ks in sorted(claims.items())]
    size = write(out / "rowiki/regions.json", {"format": 1, "sources": {"rowikiregions": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=rows)
    print(f"ro.wikipedia, regions 1950-1968: {len(lists)} lists, {sum(e['level'] == 'region' for e in entities.values())} regions, {sum(e['level'] == 'district' for e in entities.values())} raions, {towns} regional towns, {size/1e6:.1f} MB")
