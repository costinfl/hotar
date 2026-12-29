"""Changes of communes, towns and counties after 27 July 1981 → site/data/law/since-1981.json.

builders/tables/laws.csv has one row for each change, in the order of the days: `date` (the day it came into force), `act` (its title and address
are in laws_acts.csv), the unit before (`county`, `commune`), the unit after (`new_county`, `new_commune`, `kind`) and `villages`:
"*" when the whole unit became the new one, names when only these went, empty when it is the villages that are in the new unit today.
Without `commune`, all units of the county went to the new county.

The rows are applied to the list of 1981 one after the other. The result must be today's register, unit by unit, or the build stops. Until 25 April 1989
a unit is certain from the day of its act to the next one, because the consolidated text of law 2/1968 names every act that changed it. Later it is certain
on the day of its act and "possible" until the next one, or until today's register: law 2/1989 merged communes that decree-law 38/1990 restored."""
import csv, re
from collections import defaultdict
from datetime import date, timedelta
from articles import key
from common import ROOT, slug, write
from wikidata import counties, id_of

KIND = {"commune": "comună", "town": "oraș", "municipality": "municipiu"}
FILE = "law/since-1981.json"
STATE_END = "1989-12-28"
MERGED = "1989-04-25"                                     # law 2/1989; until this day every change is known


def ending(day):
    """The end of a claim that an act ended: its day, or an unknown day between MERGED and the act."""
    return day if day <= MERGED else f"{MERGED}..{date.fromisoformat(day) - timedelta(1)}"


def changed(act):
    return f"Changed by {act[1]}" + ("." if act[0] <= MERGED else f"; changes between {date.fromisoformat(MERGED):%-d %B %Y} and that day are not known.")


def plain_name(label):
    """Comuna Alexandru cel Bun, Neamț → Alexandru cel Bun"""
    return re.sub(r"^Comuna |, .*", "", label)


def rank(it):
    return "commune" if "Q659103" in it["classes"] else "municipality" if "Q640364" in it["classes"] else "town"


def alike(items, entities, up, inside):
    """Communes of 1981 that are the same today though no village has their name: same name, county and kind, and a village in common."""
    county, today = counties(), {}
    for q, it in items.items():
        if it["level"] == "commune" and it["county"] in county: today[f"h:judet-{slug(county[it['county']])}", key(it["label"]), KIND[rank(it)]] = id_of(q, it)
    above, kids, now = {k: p for k, p in up if entities.get(k, {}).get("level") == "commune"}, defaultdict(set), defaultdict(set)
    for k, p in up: kids[p].add(k)
    for k, p in inside: now[p].add(k)
    found = {u: today.get((c, key(entities[u]["names"][0]["name"]), entities[u]["type"])) for u, c in above.items()}
    return {u: t for u, t in found.items() if t and kids[u] & now[t]}


def build(out, items, entities, up, units, same, inside, county_ids, state, until, licence):
    """Returns {(child, parent): (day, act)} for the claims of the list of 1981 that an act ended."""
    rows = [r for r in csv.DictReader(open(ROOT / "builders/tables/laws.csv", encoding="utf-8"))]
    acts = {r["act"]: r for r in csv.DictReader(open(ROOT / "builders/tables/laws_acts.csv", encoding="utf-8"))}
    if rows != sorted(rows, key=lambda r: r["date"]): raise SystemExit("laws.csv is not in the order of the days")
    as_now = lambda i: same.get(i, i)
    where = lambda county: county_ids.get(county, ("h:judet-" + slug(county), "județ", county))
    name_of = {id_of(q, it): it["label"] for q, it in items.items()}
    county, final = counties(), {}
    for q, it in items.items():
        if it["level"] == "commune" and it["county"] in county: final["h:judet-" + slug(county[it["county"]]), plain_name(it["label"]), rank(it)] = id_of(q, it)
    listed = {(as_now(k), as_now(p)): (k, p) for k, p in up if p != state}
    since, units, claims, new, ended = dict.fromkeys(listed), {k: as_now(v) for k, v in units.items()}, [], {}, {}
    spelled = {i: e["names"][0]["name"] for i, e in entities.items() if e["level"] == "village"} | name_of
    kids = lambda pairs, unit: {k for k, p in pairs if p == unit}

    def end(pair, day, act):
        claim = since.pop(pair)
        if claim is None: ended[listed[pair]] = (day, act)
        else: claim["until"] = (day, act)

    def say(child, parent, r):
        claims.append({"child": child, "parent": parent, "from": r["date"], "act": r["act"], "until": None}); since[child, parent] = claims[-1]

    def declare(id_, level, kind, name, act, **more):
        e = new.setdefault(id_, {"id": id_, "level": level, "type": kind, "names": [{"name": name, "lang": "ro", "src": []}], **more})
        if e["names"][0]["name"] != name: raise SystemExit(f"laws.csv: {id_} is {e['names'][0]['name']} and {name}")
        if act not in e["names"][0]["src"]: e["names"][0]["src"].append(act)

    source = lambda act: "act" + act.replace("/", "_")
    for r in rows:
        day, act, src = r["date"], r["act"], source(r["act"])
        above, (new_above, type_, label) = where(r["county"])[0], where(r["new_county"])
        declare(new_above, "county", type_, label, src)
        if not r["commune"]:
            for unit in sorted(kids(since, above)): end((unit, above), day, act); say(unit, new_above, r)
            units |= {(r["new_county"], n): u for (c, n), u in units.items() if c == r["county"]}
            end((above, state), day, act) if (above, state) in since else ended.setdefault((above, state), (day, act))
            if day < STATE_END: say(new_above, state, r)          # later ones are in today's state, which another source gives
            continue
        named = [(c, n) for c, n in units if c == r["county"] and n == r["commune"]] or [(c, n) for c, n in units if c == r["county"] and key(n) == key(r["commune"])]      # the list of 1981 writes î
        if len(named) != 1: raise SystemExit(f"laws.csv, {act}: no {r['commune']} in {r['county']}")
        old, place = units[named[0]], (r["new_county"], r["new_commune"])
        today = final.get(("h:judet-ilfov" if new_above == "h:sectorul-agricol-ilfov" else new_above, r["new_commune"], r["kind"]))
        kind = KIND[r["kind"]]
        unit = today or f"h:{slug(kind)}-{slug(r['new_commune'])}-{new_above[2:]}"
        inhabited = kids(since, old)
        if r["villages"] == "*": villages = inhabited
        elif r["villages"]:
            wanted = {key(v) for v in r["villages"].split(";")}
            villages = {v for v in inhabited if key(spelled[v]) in wanted}
            if len(villages) != len(wanted): raise SystemExit(f"laws.csv, {act}: {r['villages']} are not all in {r['commune']}")
        else: villages = inhabited & kids(inside, unit)
        if not villages: raise SystemExit(f"laws.csv, {act}: no village goes from {r['commune']} to {r['new_commune']}")
        declare(unit, "commune", kind, r["new_commune"], src, skips=["district"])
        if unit != old:
            for v in sorted(villages): end((v, old), day, act); say(v, unit, r)
        if unit == old or villages == inhabited:
            end((old, above), day, act)
            del units[named[0]]
        units[place] = unit
        if (unit, new_above) not in since: say(unit, new_above, r)

    communes, listed_today = {c for _, c in inside}, {k for k, _ in since}
    wrong = {p for p in since if p[0] in name_of and (p[1] in name_of or p[1] in communes)} ^ {p for p in inside if p[0] in listed_today}
    if wrong: raise SystemExit("laws.csv does not lead from the list of 1981 to today: " + "; ".join(sorted(f"{name_of.get(a, a)} in {name_of.get(b, b)} ({'laws' if (a, b) in since else 'today'})" for a, b in wrong)))

    groups = defaultdict(list)
    for c in claims:
        after = max((date.fromisoformat(c["from"]) + timedelta(1)).isoformat(), MERGED)
        stop, text = (c["until"][0], changed((c["until"][0], acts[c["until"][1]]["name"])) if c["from"] < MERGED else f"Changed by {acts[c['until'][1]]['name']}; changes before it are not known.") if c["until"] else (None, "It is the same today; changes in between are not known.")
        last = (date.fromisoformat(stop) - timedelta(1)).isoformat() if stop else until
        text = " ".join(x for x in (acts[c["act"]]["note"], text) if x)
        to = stop if stop and (stop <= MERGED or last <= after) else f"{after}..{last}" if last > after else until
        groups[c["parent"], c["from"], to, source(c["act"]), text].append(c["child"])
    sources = {source(a): {"title": f"{acts[a]['title']}, {acts[a]['published']}", "url": acts[a]["url"], **licence} for a in dict.fromkeys(r["act"] for r in rows)}
    claims = [{"child": sorted(set(kids_)), "parent": p, "from": day, "to": to, "src": [src], "note": text} for (p, day, to, src, text), kids_ in groups.items()]
    size = write(out / FILE, {"format": 1, "sources": sources}, entities=[new[i] for i in sorted(new)], claims=claims)
    print(f"laws since 1981: {len(rows)} changes by {len(sources)} acts, {sum(e['level'] == 'commune' for e in new.values())} communes and towns, {size/1e3:.0f} kB")
    return {pair: (day, acts[act]["name"]) for pair, (day, act) in ended.items()}
