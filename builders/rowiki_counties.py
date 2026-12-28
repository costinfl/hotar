"""Ținuturi of 1938-1940 and the counties until 1950, from the articles of ro.wikipedia (CC BY-SA) → site/data/rowiki/counties.json.

builders/tables/tinuturi.csv: which counties each ținut had, by the articles on the ținuturi. A county that was divided by a border of 1940 is given until that day.

The articles on the counties say that they lasted until the reform of 6 September 1950. Which villages a county had is known for 15 July 1931,
from the table of the Ministry, and by its point on the map of 1930 for a place that the table does not name; from then on they are "possible". Of the villages south of the border of 1940 for which Varga gives both censuses,
nearly all were in the same county in 1930 and in 1941, but for the changes made here:
- the lands that went to the Soviet Union, Hungary and Bulgaria in 1940 (by the borders of OpenHistoricalMap), which Romania had again from 1941 to 1944, or from 1945;
- Cluj-Turda, 1940-1946, from Turda and what was left of Cluj; and the villages that Varga has in another county in 1941;
- the villages around Ostrov, from Durostor back to Constanța in 1940."""
import csv, json
from collections import Counter, defaultdict
from common import ROOT, slug, write
from varga import counties_1931, rows

SOURCE = {
    "title": "Wikipedia în limba română, articolele ținuturilor și ale județelor interbelice", "url": "https://ro.wikipedia.org/wiki/%C8%9Ainut", "credit": "autorii Wikipediei",
    "licence": "CC BY-SA 4.0", "licence_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "changes": "Only the counties of each ținut and the years of the counties were taken. The villages of a county are those of the table of 1931.",
}
LAST = "1950-09-05"
CEDED = {"h:urss": "1940-06-28", "h:ungaria-regat": "1940-08-30", "h:bulgaria-tarat": "1940-09-07"}
CLUJ = "Articles on the counties of Cluj and Turda: what was left of Cluj was joined to Turda, until 1946."
DRAWN = "The county of 1930, by the place's point on the map; the counties lasted until 1950, but their limits may have changed."
NOTE = "The county of 1931; the counties lasted until 1950, but their limits may have changed."



def counties_1930(out):
    """The county of each place by its point on the map of 1930, if there is only one."""
    d = json.loads((out / "rohgis/1930.json").read_text(encoding="utf-8")); level, up = {e["id"]: e["level"] for e in d["entities"]}, defaultdict(set)
    for c in d["claims"]:
        for k in c["child"]: up[k].add(c["parent"])
    above = lambda i: {i} if level.get(i) == "county" else {c for p in up[i] for c in above(p)}
    found = {k: above(k) for k in list(up) if level.get(k, "village") == "village"}
    return {k: next(iter(c)) for k, c in found.items() if len(c) == 1}


def build(out):
    entities, claims, then = {}, defaultdict(set), counties_1931(out)
    names = {e["id"]: e for e in json.loads((out / "tablou/1931.json").read_text(encoding="utf-8"))["entities"] if e["level"] == "county"}
    names["h:judet-cluj-turda"] = {"id": "h:judet-cluj-turda", "level": "county", "type": "județ", "names": [{"name": "Cluj-Turda", "lang": "ro"}]}
    for r in csv.DictReader(open(ROOT / "builders/tables/tinuturi.csv", encoding="utf-8")):
        t = "h:tinut-" + slug(r["tinut"]); entities[t] = {"id": t, "level": "region", "type": "ținut", "names": [{"name": r["tinut"], "lang": "ro"}]}
        for c in r["counties"].split("; "):
            c = "h:judet-" + slug(c); entities[c] = names[c]
            claims[t, r["from"], r["to"], f"Article „{r['article']}”, revision {r['revision']}."].add(c)
    state = {}
    for c in json.loads((out / "ohm/states-1913.json").read_text(encoding="utf-8"))["claims"]:
        if c["parent"] in CEDED and c["from"] == CEDED[c["parent"]]:
            for k in c["child"]: state[k] = c["parent"]
    now = {r["today"]: "h:judet-" + slug(r["county_1941"]) for r in rows() if r["state_1941"] == "RO"}
    north = {r["today"] for r in rows() if r["state_1941"] == "HU"}
    ends, count = lambda a, b: (f"{a}..{b}", f"{a}..{b}"), Counter()
    drawn = {k: c for k, c in counties_1930(out).items() if k not in then}
    for place, county in (then | drawn).items():
        note, first = (DRAWN, "1930-12-31") if place in drawn else (NOTE, "1931-07-15")
        lost = state.get(place) or ("h:ungaria-regat" if place in north else "h:urss" if place.startswith(("cuatm:", "katottg:")) else "h:bulgaria-tarat" if place.startswith("ekatte:") else None)
        to, later = LAST, []
        if lost:
            to = CEDED[lost]
            if lost == "h:urss": later = [(county, *ends("1941-08-19", "1944-03-31"), note)]
            if lost == "h:ungaria-regat": later = [(county, *ends("1945-03-09", LAST), note)]
        elif county in ("h:judet-durostor", "h:judet-caliacra"):
            to = "1940-09-07"; later = [("h:judet-constanta", *ends("1940-09-08", LAST), "Article „Județul Constanța (interbelic)”: the places around Ostrov were in Durostor until 1940.")]
        elif now.get(place, county) != county or county in ("h:judet-cluj", "h:judet-turda"):
            to, turda = "1940-09-12", now.get(place, "h:judet-cluj-turda") == "h:judet-cluj-turda"
            later = [(county, *ends("1946" if turda else "1945-03-09", LAST), note)]
            if turda: later.append(("h:judet-cluj-turda", *ends("1940-09-13", "1946"), CLUJ))
        count[lost or ("moved" if later else "stayed")] += 1
        for parent, a, b, text in [(county, first, ("1931-01-01" if place in drawn else "1931-07-16") + f"..{to}", note), *later]:
            entities[parent] = names[parent]; claims[parent, a, b, text].add(place)
    listed = [{"child": sorted(ks), "parent": p, "from": a, "to": b, **({"fromAttested": True} if a in ("1931-07-15", "1930-12-31") else {}), "src": ["rowikicounties"], "note": note} for (p, a, b, note), ks in sorted(claims.items())]
    size = write(out / "rowiki/counties.json", {"format": 1, "sources": {"rowikicounties": SOURCE}}, entities=[entities[i] for i in sorted(entities)], claims=listed)
    print(f"ro.wikipedia, counties 1931-1950: {sum(e['level'] == 'region' for e in entities.values())} ținuturi, {sum(e['level'] == 'county' for e in entities.values())} counties, {dict(count)}, {size/1e6:.1f} MB")
