"""Builds site/data/ from the sources. Downloads are kept in store/, so a second run needs no network.

    python builders/build.py            # everything that may be published
    python builders/build.py --local    # also sources without a confirmed licence; writes to store/site-data, never to site/

Each source has its own folder and licence. To drop one, delete its line below and its folder, and build again."""
import json, shutil, sys, time
from datetime import datetime, timezone
import base_map, dictionary, link, ohm_states, rohgis_1904, wikidata
from common import ROOT, STORE

FILES = [  # path, what it holds
    ("rohgis/1904.json", "units"), ("dictionary/c1900.json", "units"), ("wikidata/today.json", "units"), ("curated/salciile.json", "units"),
    ("ohm/states.json", "units"), ("ohm/borders.json", "borders"), ("base/water.json", "base"),
]
LOCAL = []  # sources whose licence is not confirmed: (path, what, builder). See NOTICE.md; none is needed for the site.


def main():
    local = "--local" in sys.argv
    out = STORE / "site-data" if local else ROOT / "site/data"
    if not local and LOCAL: print(f"not built, licence not confirmed: {[l[0] for l in LOCAL]}")
    settlements = rohgis_1904.build(out)
    ohm_states.build(out, settlements)
    base_map.build(out)
    from_dictionary, _ = dictionary.build(out, settlements)
    items = wikidata.load(quiet=True)
    wanted, _, _ = link.build(out, settlements, items, from_dictionary)
    wikidata.build(out, items, wanted)
    (out / "curated").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "tests/fixtures/salciile.json", out / "curated/salciile.json")
    files = list(FILES)
    if local:
        for path, what, builder in LOCAL: builder(out, settlements); files.append((path, what))
    listing = []
    for path, what in files:
        body = json.loads((out / path).read_text(encoding="utf-8"))
        listing.append({"path": path, "what": what, "bytes": (out / path).stat().st_size, "sources": sorted(body["sources"])})
    index = {"format": 1, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "links": "links.json", "files": listing}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    start = time.time(); main(); print(f"{time.time() - start:.0f} s")
