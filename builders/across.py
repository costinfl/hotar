"""Places whose point falls on the wrong side of a border drawn by OpenHistoricalMap or HistoGIS (issue 10).

A directory of the time, read by Varga E. Árpád, says on which side each was. In the tests against the drawn borders such a place
counts as its nearest neighbour on the right side; the note of the claim says so. Its point on the map is not changed.
Only points up to 1 km from the border are here, and one that is wrong in Wikidata. Where a source really has the place in another
unit, both stay: docs/sources-1850-1873.md."""
ACROSS = {  # place: (its neighbour, the neighbour's name, why)
    "siruta:53238": ("siruta:51895", "Maciova", "the gazetteers of 1863 and 1873 and the censuses have it in Krassó, and the censuses of Transylvania of 1850 and 1857 do not have it"),
    "siruta:51065": ("siruta:52927", "Padina Matei", "the descriptions of 1839 and the gazetteers of 1863 and 1873 have it in the county of Krassó, not in the regiment"),
    "siruta:57369": ("siruta:57396", "Cara", "it is in Hungary's census of 31 January 1941"),
    "siruta:58437": ("siruta:58400", "Mănăstireni", "it is in Romania's census of 6 April 1941"),
    "siruta:56595": ("siruta:56611", "Dângău Mare", "it is in Romania's census of 6 April 1941"),
    "siruta:31903": ("siruta:31896", "Hotar", "it is in Romania's census of 6 April 1941"),
}
MISPLACED = {"siruta:107635": ("siruta:107617", "Ciocotiș", "its point in Wikidata is about 22 km from its commune")}
ALL = {**ACROSS, **MISPLACED}


def stand_in(places, table=ALL):
    """The points for the tests against drawn borders."""
    if missing := {i for i, (n, _, _) in table.items() if n not in places}: raise SystemExit(f"no neighbour for {missing}")
    return {**places, **{i: places[n] for i, (n, _, _) in table.items() if i in places}}


def explain(claims):
    """Takes these places out of the claims and gives each its own, with the reason."""
    out = []
    for c in claims:
        mine = [k for k in c["child"] if k in ALL]
        rest = [k for k in c["child"] if k not in ALL]
        if rest: out.append({**c, "child": rest})
        for k in mine:
            _, name, why = ALL[k]
            what = "The settlement's point falls just across the border drawn by the source" if k in ACROSS else "The settlement's point is wrong"
            tail = c.get("note", "").split(".", 1)[1] if "." in c.get("note", "") else ""
            out.append({**c, "child": [k], "note": f"{what}; it counts as {name}, its neighbour: {why}.{tail}"})
    return out
