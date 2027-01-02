"""Builds site/data/ from the sources. Downloads are kept in store/, so a second run needs no network.

    python builders/build.py            # everything that may be published
    python builders/build.py --local    # also sources without a confirmed licence; writes to store/site-data, never to site/

Each source has its own folder and licence. To drop one, delete its line below and its folder, and build again."""
import json, shutil, sys, time
from datetime import datetime, timezone
import abroad, across, arbore_1904, banat_1924, base_map, catagrafie_1820, catagrafie_1831, catagrafie_1832, census_1817, census_1956, counties_1818, demeter_1910, dictionary, dvorzsak_1893, grigorovitza_1896, habsburg, histogis, indicator_1941, law_1968, link, ohm_states, places_1859, rohgis_1904, rohgis_1930, rowiki_1950, rowiki_counties, rowiki_regions, states_1775, states_1940, tablou_1931, today_borders, togan_1907, varga, wikidata
from common import ROOT, STORE

FILES = [  # path, what it holds
    ("rohgis/1904.json", "units"), ("dictionary/c1900.json", "units"), ("wikidata/today.json", "units"), ("wikidata/abroad.json", "units"), ("curated/salciile.json", "units"), ("curated/banat-1924.json", "units"),
    ("ohm/states.json", "units"), ("rohgis/1930.json", "units"), ("rohgis/1930-areas.json", "areas"),
    ("ohm/provinces.json", "units"), ("ohm/states-1775.json", "units"), ("ohm/states-1913.json", "units"), ("ohm/areas.json", "areas"), ("histogis/1815-1918.json", "units"), ("histogis/areas.json", "areas"), ("catagrafie/1831.json", "units"), ("istrati/1832.json", "units"), ("istrati/1820.json", "units"), ("trudy/1817.json", "units"), ("tyragetia/1812.json", "units"), ("tyragetia/1818.json", "units"), ("piadyshev/1829.json", "units"), ("budjak/1827.json", "units"), ("vsori/1849.json", "units"), ("anrm/1833.json", "units"), ("spiski/1859.json", "units"), ("arbore/1904.json", "units"), ("census/1956.json", "units"), ("tablou/1931.json", "units"), ("indicator/1941.json", "units"), ("rowiki/1950.json", "units"), ("rowiki/regions.json", "units"), ("rowiki/counties.json", "units"), ("varga/1839.json", "units"), ("varga/1850-1857.json", "units"), ("varga/1863-1873.json", "units"), ("varga/1880-1900.json", "units"), ("varga/1910.json", "units"), ("demeter/1910.json", "units"), ("dvorzsak/1893.json", "units"), ("togan/1907.json", "units"), ("grigorovitza/1896.json", "units"), ("varga/1920.json", "units"), ("varga/1941-1966.json", "units"), ("law/1968.json", "units"), ("law/1981.json", "units"), ("law/since-1981.json", "units"), ("law/decree-249-1970.json", "units"), ("law/decree-377-1970.json", "units"), ("law/decree-197-1972.json", "units"), ("law/decree-519-1973.json", "units"), ("law/decree-706-1973.json", "units"), ("law/decree-99-1974.json", "units"), ("law/decree-194-1974.json", "units"), ("law/decree-132-1975.json", "units"), ("law/decree-310-1976.json", "units"), ("law/decree-233-1977.json", "units"), ("law/decree-287-1977.json", "units"), ("law/decree-393-1977.json", "units"), ("law/decree-281-1979.json", "units"), ("law/decree-282-1979.json", "units"), ("law/decree-15-1981.json", "units"), ("law/decree-60-1981.json", "units"), ("ohm/borders-1775.json", "borders"), ("ohm/borders.json", "borders"), ("ohm/borders-1913.json", "borders"), ("base/water.json", "base"), ("ohm/borders-today.json", "today"), ("base/today.json", "today"),
]
# What the slider offers: where, first and last year, the day to show for a single year, the levels known.
PERIODS = [
    {"area": "areaAll", "from": 1775, "last": 1917, "levels": ["state"]},
    {"area": "areaHabsburg", "from": 1775, "last": 1814, "levels": ["region", "state"]},
    {"area": "areaHabsburg", "from": 1815, "last": 1849, "levels": ["county", "region", "state"]},
    {"area": "areaWallachia", "from": 1831, "last": 1831, "day": "1831-07-01", "levels": ["district", "county", "state"]},
    {"area": "areaMoldavia", "from": 1820, "last": 1820, "day": "1820-07-01", "levels": ["district", "county", "state"]},
    {"area": "areaMoldavia", "from": 1832, "last": 1832, "day": "1832-07-01", "levels": ["district", "county", "state"]},
    {"area": "areaTransylvania", "from": 1839, "last": 1839, "day": "1839-01-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaHabsburg", "from": 1850, "last": 1875, "levels": ["region", "state"]},        # counties only in part
    {"area": "areaHabsburg", "from": 1876, "last": 1918, "levels": ["county", "region", "state"]},
    {"area": "areaBessarabia", "from": 1812, "last": 1858, "levels": ["county", "region", "state"]},
    {"area": "areaBessarabia", "from": 1817, "last": 1817, "day": "1817-07-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaBessarabia", "from": 1859, "last": 1859, "day": "1859-07-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaKingdom", "from": 1898, "last": 1902, "day": "1900-07-01", "levels": ["commune", "district", "county", "state"]},
    {"area": "areaBessarabia", "from": 1900, "last": 1904, "day": "1902-07-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaKingdom", "from": 1904, "last": 1904, "day": "1904-07-01", "levels": ["commune", "county", "state"]},
    {"area": "areaPrincipality", "from": 1850, "last": 1850, "day": "1850-10-31", "levels": ["district", "county", "region", "state"]},
    {"area": "areaPrincipality", "from": 1855, "last": 1860, "day": "1857-10-31", "levels": ["district", "county", "region", "state"]},
    {"area": "areaTransylvania", "from": 1861, "last": 1869, "day": "1863-01-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaTransylvania", "from": 1870, "last": 1875, "day": "1873-01-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaTransylvania", "from": 1876, "last": 1900, "day": "1890-12-31", "levels": ["district", "county", "region", "state"]},
    {"area": "areaTransylvania", "from": 1893, "last": 1893, "day": "1893-04-02", "levels": ["commune", "district", "county", "region", "state"]},
    {"area": "areaBukovina", "from": 1896, "last": 1896, "day": "1896-12-31", "levels": ["commune", "district", "region", "state"]},
    {"area": "areaTransylvania", "from": 1907, "last": 1907, "day": "1907-12-31", "levels": ["commune", "district", "county", "region", "state"]},
    {"area": "areaTransylvania", "from": 1901, "last": 1918, "day": "1910-12-31", "levels": ["district", "county", "region", "state"]},
    {"area": "areaAll", "from": 1919, "last": int(time.strftime("%Y")), "levels": ["state"]},
    {"area": "areaTransylvania", "from": 1919, "last": 1925, "day": "1920-12-31", "levels": ["district", "county", "state"]},
    {"area": "areaAll", "from": 1930, "last": 1930, "day": "1930-07-01", "levels": ["district", "county", "region", "state"]},
    {"area": "areaAll", "from": 1931, "last": 1931, "day": "1931-07-15", "levels": ["commune", "county", "state"]},
    {"area": "areaRomania", "from": 1932, "last": 1949, "day": "1941-04-06", "levels": ["county", "state"]},
    {"area": "areaAll", "from": 1939, "last": 1939, "day": "1939-07-01", "levels": ["county", "region", "state"]},
    {"area": "areaRomania", "from": 1941, "last": 1941, "day": "1941-04-06", "levels": ["commune", "county", "state"]},
    {"area": "areaTransylvania", "from": 1941, "last": 1941, "day": "1941-04-06", "levels": ["district", "county", "state"]},
    {"area": "areaRomania", "from": 1950, "last": 1967, "day": "1954-01-01", "levels": ["district", "region", "state"]},
    {"area": "areaRomania", "from": 1956, "last": 1956, "day": "1956-02-21", "levels": ["commune", "district", "region", "state"]},
    {"area": "areaTransylvania", "from": 1961, "last": 1967, "day": "1966-03-15", "levels": ["commune", "district", "region", "state"]},
    {"area": "areaRomania", "from": 1968, "last": 1989, "day": "1981-07-27", "levels": ["commune", "county", "state"]},
    {"area": "areaAll", "now": True, "levels": ["commune", "county", "state"]},
]
LOCAL = []  # sources whose licence is not confirmed: (path, what, builder). See NOTICE.md; none is needed for the site.


def main():
    local = "--local" in sys.argv
    out = STORE / "site-data" if local else ROOT / "site/data"
    if not local and LOCAL: print(f"not built, licence not confirmed: {[l[0] for l in LOCAL]}")
    settlements = rohgis_1904.load()
    from_dictionary, old = dictionary.build(out, settlements)
    rohgis_1904.build(out, settlements, set(old["pairs"].values()))
    ohm_states.build(out, settlements)
    base_map.build(out)
    items = wikidata.load(quiet=True)
    units, counties = rohgis_1930.load()
    finder = rohgis_1930.Finder(units)
    others, units_abroad, above = abroad.load(wikidata.LANGUAGES)
    area = {q: finder.at(sorted(it["coords"])[0]) for q, it in others.items() if it["coords"]}
    others = {q: it for q, it in others.items() if area.get(q) is not None}      # only what was in Romania in 1930
    old_kingdom = {q: it for q, it in others.items() if units[area[q]]["county"] == "Dorohoi"}       # the Herța area, now in Ukraine
    linked_1931, joined = tablou_1931.build(out, items)
    linked_1941, joined_1941 = indicator_1941.build(out, items, linked_1931)
    linked_1956, joined_1956 = census_1956.build(out, items, settlements)
    linked_1966 = varga.build(out, items)
    varga.build_1910(out)
    varga.build_1850(out)
    varga.build_1880(out)
    same = link.build(out, settlements, items | old_kingdom, from_dictionary + linked_1956 + linked_1966 + linked_1931 + linked_1941 + law_1968.build(out, items, settlements), joined + joined_1941 + joined_1956 + arbore_1904.joined())
    rowiki_1950.build(out, items)
    rowiki_regions.build(out)
    wikidata.build(out, items, {q for q, it in items.items() if it["level"] == "village"})
    catagrafie_1831.build(out)
    wikidata.build_abroad(out, others, units_abroad, above)
    catagrafie_1832.build(out)
    catagrafie_1820.build(out)
    togan_1907.build(out)
    dvorzsak_1893.build(out)
    grigorovitza_1896.build(out)
    arbore_1904.build(out)
    places_1859.build(out)
    census_1817.build(out)
    counties_1818.build(out)
    places = {wikidata.id_of(q, it): sorted(it["coords"])[0] for q, it in (items | others).items() if it["level"] == "village" and it["coords"]}
    places |= {r["id"]: r["coord"] for r in settlements if r["coord"] and r["id"] not in same}
    rohgis_1930.build(out, places, units, counties, finder)
    then = {r["id"]: r["coord"] for r in settlements}
    places |= {wikidata.id_of(same[r][0], (items | others)[same[r][0]]): then[r] for r in same if then.get(r)}      # nearer to the time than today's point
    places = across.stand_in(places)
    within, drawn = habsburg.build(out, places)
    states_1775.build(out, places, habsburg.crown(within), {wikidata.id_of(same[r][0], (items | others)[same[r][0]]) if r in same else r for r in then})
    states_1940.build(out, places)
    rowiki_counties.build(out)
    today_borders.build(out)
    histogis.build(out, places, drawn)
    (out / "curated").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "tests/fixtures/salciile.json", out / "curated/salciile.json")
    banat_1924.build(out)
    demeter_1910.build(out)      # last: it adds only the Hungarian names that no other file has
    files = list(FILES)
    if local:
        for path, what, builder in LOCAL: builder(out, settlements); files.append((path, what))
    listing = []
    for path, what in files:
        body = json.loads((out / path).read_text(encoding="utf-8"))
        listing.append({"path": path, "what": what, "bytes": (out / path).stat().st_size, "sources": sorted(body["sources"])})
    index = {"format": 1, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "links": "links.json", "periods": PERIODS, "files": listing}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    start = time.time(); main(); print(f"{time.time() - start:.0f} s")
