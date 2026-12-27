"""Today's settlements, communes and counties, with their names in every language (Wikidata, CC0). One county at a time.

A commune and its village are separate items: Sălciile is Q2605315 (commune) and Q14242323 (village)."""
import re
from collections import defaultdict
from datetime import date
from common import STORE, plain, slug, sparql, write

COMMUNE = {"Q659103", "Q16858213", "Q640364"}          # commune, town, municipality of Romania
VILLAGE = {"Q532", "Q15921247", "Q34841063", "Q486972", "Q5084"}
# Villages that the query or the filter below loses: Wikidata gives them another class, no Romanian name or no SIRUTA code.
LOST = {"Q838463": "Sătmărel", "Q728846": "Valea Morii", "Q842962": "Cerbia", "Q747504": "Ictar-Budinți", "Q936124": "Ciugud", "Q137431016": "Venus", "Q669941": "Calea Mare"}
NO_CODE = {"Q669941": "Q179588"}          # and its county
TOWNS = {"Suceava", "Ocnele Mari", "Băile Govora", "Băile Olănești"}
ROMANIA = {"ro": "România", "hu": "Románia", "de": "Rumänien", "en": "Romania", "tr": "Romanya", "crh": "Romaniya", "rmy": "Rumuniya", "he": "רומניה"}
CAPITAL = "h:municipiul-bucuresti"
SOURCE = {"title": "Wikidata", "url": "https://www.wikidata.org", "licence": "CC0 1.0", "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/", "changes": "Names that only repeat the Romanian one are left out."}
LANGUAGES = ["ro", "hu", "de", "tr", "crh", "rmy", "he", "yi", "uk", "ru", "bg", "sr", "pl", "el", "hy", "gag", "tt", "la", "en", "fr"]


def counties():
    rows = sparql("wikidata/counties.json", """SELECT ?c ?s ?l WHERE { ?c wdt:P31 wd:Q1776764 ; wdt:P843 ?s ; rdfs:label ?l . FILTER(lang(?l)="ro") }""")
    out = {r["c"].rsplit("/", 1)[-1]: re.sub(r"^Jude[țţ]ul ", "", r["l"]) for r in rows}
    out["Q19660"] = "București"
    return out


def load(quiet=False):
    """{qid: {level, name, siruta, coord, parents, county, names: {lang: [names]}}}"""
    items = {}
    scopes = [(c, t, c, f"?v wdt:P131+ wd:{c} ; wdt:P843 ?s .") for c, t in sorted(counties().items())]
    scopes += [(c, q, q, f"VALUES ?v {{ wd:{q} }} OPTIONAL {{ ?v wdt:P843 ?s }}") for q, c in NO_CODE.items()]
    for county, title, file, scope in scopes:
        facts = sparql(f"wikidata/{file}-items.json", f"""SELECT ?v ?s ?c ?p ?k WHERE {{ {scope}
          OPTIONAL {{ ?v wdt:P625 ?c }} OPTIONAL {{ ?v wdt:P131 ?p }} ?v wdt:P31 ?k . }}""")
        langs = ",".join(f'"{l}"' for l in LANGUAGES)
        names = sparql(f"wikidata/{file}-names.json", f"""SELECT ?v ?n ?t WHERE {{ {scope}
          {{ ?v rdfs:label ?n BIND("label" AS ?t) }} UNION {{ ?v skos:altLabel ?n BIND("alias" AS ?t) }} FILTER(lang(?n) IN ({langs})) }}""")
        for r in facts:
            q = r["v"].rsplit("/", 1)[-1]
            it = items.setdefault(q, {"classes": set(), "parents": set(), "coords": set(), "siruta": set(), "county": county, "label": None, "names": defaultdict(list)})
            it["classes"].add(r["k"].rsplit("/", 1)[-1])
            if "s" in r: it["siruta"].add(r["s"])
            if "p" in r: it["parents"].add(r["p"].rsplit("/", 1)[-1])
            if m := re.fullmatch(r"Point\(([-\d.]+) ([-\d.]+)\)", r.get("c", "")): it["coords"].add((round(float(m[2]), 5), round(float(m[1]), 5)))
        for r in sorted(names, key=lambda r: (r["t"] != "label", r["n"])):
            it = items.get(r["v"].rsplit("/", 1)[-1])
            if it is None: continue
            name = r["n"].strip()
            if r["n@"] == "ro" and r["t"] == "label": it["label"] = name
            if name not in it["names"][r["n@"]]: it["names"][r["n@"]].append(name)
        if not quiet: print(f"wikidata {title}: {len(facts)} rows, {len(names)} names", flush=True)
    for q, name in LOST.items():
        if q not in items: raise SystemExit(f"wikidata: {name} ({q}) is gone")
        items[q]["classes"].add("Q532"); items[q]["label"] = name
        if name not in items[q]["names"]["ro"]: items[q]["names"]["ro"].insert(0, name)
    for it in items.values(): it["level"] = "commune" if it["classes"] & COMMUNE else "village"
    items = {q: it for q, it in items.items() if it["label"] and it["classes"] & (COMMUNE | VILLAGE)}
    items["Q19660"] = capital()
    # a town's own settlement without a link to the town (Suceava), or no settlement at all (Băile Govora)
    seats = {(p, plain(it["label"]).replace("-", " ")) for it in items.values() if it["level"] == "village" for p in it["parents"]}
    for q, it in list(items.items()):
        if it["level"] == "commune" and it["label"] in TOWNS and (q, plain(it["label"]).replace("-", " ")) not in seats:
            alone = [v for v in items.values() if v["level"] == "village" and v["label"] == it["label"] and v["county"] == it["county"] and not any(p in items and items[p]["level"] == "commune" for p in v["parents"])]
            if alone: alone[0]["parents"].add(q)
            else: items[q + "-town"] = {**it, "level": "village", "siruta": set(), "id": f"wikidata:{q}", "parents": {q}}
    return items


def capital():
    """Bucharest is both a municipality and a county-level unit: here it is a place."""
    names = defaultdict(list)
    for r in sparql("wikidata/bucharest.json", """SELECT ?n WHERE { { wd:Q19660 rdfs:label ?n } UNION { wd:Q19660 skos:altLabel ?n } FILTER(lang(?n) IN (%s)) }""" % ",".join(f'"{l}"' for l in LANGUAGES)):
        if r["n"] not in names[r["n@"]]: names[r["n@"]].append(r["n"])
    return {"level": "village", "classes": set(), "parents": set(), "coords": {(44.4325, 26.1039)}, "siruta": {"179132"}, "county": "Q19660", "label": "București", "names": names}


def id_of(q, it):
    if it.get("id"): return it["id"]
    return f"siruta:{min(it['siruta'], key=int)}" if it["siruta"] else f"wikidata:{q}"


def other_names(it, seat_of=()):
    """Names that say something the Romanian label does not: a transliteration into Latin letters is left out.
    Wikidata often has the other names of a town or village (Mecidiye) only on the commune that is called after it."""
    out, seen = [{"name": it["label"], "lang": it.get("label_lang", "ro")}], {re.sub(r"[\W\d_]", "", plain(it["label"]))}
    for lang in LANGUAGES:
        for name in [n for one in (it, *seat_of) for n in one["names"].get(lang, [])]:
            name = re.split(r",| \(", name)[0].strip()
            k = re.sub(r"[\W\d_]", "", plain(name))
            if not k or k in seen or re.match(r"[a-z]", name) or lang in ("en", "fr") or re.search(r"^(comuna|municipiul|orasul|jude|gmina|obec)\b|kozseg|општина|комуна|громада|община", plain(name)): continue
            seen.add(k); out.append({"name": name, "lang": lang})
    return out


def build_abroad(out, items, units, above):
    """The same for the villages in Moldova, Ukraine and Bulgaria: see abroad.py."""
    up, used = defaultdict(set), {}
    for it in items.values():
        up[it["up"]].add(it["id"]); unit = it["up"]
        while unit: used[unit] = units[unit]; over = above.get(unit); over and up[over].add(unit); unit = over
    entities = [{"id": it["id"], "level": "village", "type": "sat", "names": other_names(it), "xref": {"wikidata": q}, "coord": list(sorted(it["coords"])[0])} for q, it in sorted(items.items(), key=lambda x: x[1]["id"])]
    claims = [{"child": sorted(kids), "parent": p, **today()} for p, kids in sorted(up.items())]
    size = write(out / "wikidata/abroad.json", {"format": 1, "sources": {"wikidata": SOURCE}}, entities=entities + [used[u] for u in sorted(used)], claims=claims)
    print(f"wikidata, abroad: {len(items)} settlements, {len(used)} units, {size/1e6:.1f} MB")


def today():
    day = date.fromtimestamp((STORE / "wikidata/counties.json").stat().st_mtime).isoformat()
    return {"from": day, "fromAttested": True, "src": ["wikidata"]}


def build(out, items, wanted):
    """The settlements in `wanted` (Wikidata ids), the units above them, and today's claims."""
    when = today()
    county, up = counties(), defaultdict(set)
    entities, used = {}, set()
    for q in sorted(wanted):
        it = items[q]; me = id_of(q, it)
        seat_of = [items[p] for p in it["parents"] if p in items and items[p]["level"] == "commune" and items[p]["label"] == it["label"]]
        entities[me] = {"id": me, "level": "village", "type": "municipiu" if q == "Q19660" else "sat", "names": other_names(it, seat_of), "xref": {"wikidata": q.split("-")[0]}}
        if it["coords"]: entities[me]["coord"] = list(sorted(it["coords"])[0])
        communes = [p for p in it["parents"] if p in items and items[p]["level"] == "commune"]
        if q == "Q19660":        # its municipality is outside the counties; the code 179132 is the place's
            up[CAPITAL].add(me); up["h:romania"].add(CAPITAL)
            entities[CAPITAL] = {"id": CAPITAL, "level": "commune", "type": "municipiu", "names": [{"name": it["label"], "lang": "ro"}], "skips": ["district", "county"], "xref": {"wikidata": q}}
        elif communes:
            for p in communes:
                c = items[p]; pid = id_of(p, c)
                up[pid].add(me); up[f"h:judet-{slug(county[c['county']])}"].add(pid); used.add(c["county"])
                entities[pid] = {"id": pid, "level": "commune", "type": "comună" if "Q659103" in c["classes"] else "municipiu" if "Q640364" in c["classes"] else "oraș", "names": other_names(c), "xref": {"wikidata": p}}
        else: up[f"h:judet-{slug(county[it['county']])}"].add(me); used.add(it["county"])
    for c in sorted(used):
        cid = f"h:judet-{slug(county[c])}"
        entities[cid] = {"id": cid, "level": "county", "type": "județ", "names": [{"name": county[c], "lang": "ro"}], "xref": {"wikidata": c}}
        up["h:romania"].add(cid)
    entities["h:romania"] = {"id": "h:romania", "level": "state", "type": "republică", "names": [{"name": n, "lang": l} for l, n in ROMANIA.items()]}
    claims = [{"child": sorted(kids), "parent": p, **when} for p, kids in sorted(up.items())]
    size = write(out / "wikidata/today.json", {"format": 1, "sources": {"wikidata": SOURCE}}, entities=list(entities.values()), claims=claims)
    print(f"wikidata: {len(wanted)} settlements, {len(entities)} entities, {size/1e6:.1f} MB")


if __name__ == "__main__":
    items = load()
    print(len(items), "items", sum(i["level"] == "commune" for i in items.values()), "communes", sum(not i["coords"] for i in items.values()), "without coordinates")
