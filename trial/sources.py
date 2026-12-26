"""Second look (2026-12-26): RoHGIS settlements 1904-1913, the 1898-1902 dictionary on mariuscomper.uk, his datasets.
Writes trial/sources.txt; the findings are in trial/REPORT.md. Run by hand, not in the workflow."""
import collections, csv, io, json, random, re, traceback, unicodedata, urllib.parse
from common import fetch, sparql
out = open("trial/sources.txt", "w")
def say(*a): print(*a); print(*a, file=out)
def step(name):
    def run(f):
        say(f"\n===== {name}")
        try: f()
        except Exception: say(traceback.format_exc()[-900:])
    return run
get = lambda u, **k: fetch(u, tries=2, timeout=120, **k).decode("utf-8-sig", "replace")
fold = lambda t: re.sub(r"[^a-z ]", "", "".join(c for c in unicodedata.normalize("NFD", t.lower().replace("î", "i").replace("â", "i")) if unicodedata.category(c) != "Mn")).strip()

@step("rohgis 0413")
def _():
    t = get("https://gitlab.com/m8ro/rohgis/-/raw/master/date_geografice/rohgis_setro_0413.csv")
    say(t[:300]); rows = list(csv.DictReader(io.StringIO(t), delimiter="\t" if "\t" in t[:200] else ","))
    say(len(rows), rows[0].keys())
    say("placed", sum(bool(r["lat"]) for r in rows), "alt", sum(bool(r["nume_alt"]) for r in rows), "commune 1904", sum(r["rd_c"].strip().lstrip("0") != "" and not r["rd_c"].startswith("00") for r in rows), collections.Counter(r["tip"] for r in rows))
    say("communes", len({r["rd_c"] for r in rows}), "per county", sorted(collections.Counter(r["rd_c"][:2] for r in rows).items()))
    say("placed with commune", sum(bool(r["lat"]) and not r["rd_c"].startswith("00") for r in rows), "villages per commune", len(rows) / len({r["rd_c"] for r in rows}))
    by = collections.defaultdict(list)
    for r in rows: by[r["rd_c"]].append(r)
    say("first of each commune", [(c, [x["nume"] for x in by[c]][:4]) for c in list(by)[100:108]])
    global RD; RD = rows
    s = [r for r in rows if fold(r["nume"]).startswith("salcii") or "salcii" in fold(r["nume_alt"])]; say(s)
    for x in s[:4]: say(x["nume"], x["rd_c"], [(r["nume"], r["rd_a"]) for r in rows if r["rd_c"] == x["rd_c"]])
    say("sample", rows[1000:1006])
    say("rd_a that equal a commune code", sum(r["rd_a"][:5] == r["rd_c"] for r in rows), [ (r["nume"],r["rd_a"],r["rd_c"]) for r in rows[2000:2012]])
@step("dictionary plasa")
def _():
    base = "https://mariuscomper.uk/satul-tau-la-1900/assets/data/"
    ix = json.loads(get(base + "index.json")); e = ix["e"]; K = ix["kinds"]; C = ix["counties"]
    say("shards", max(x[3] for x in e))
    by = collections.defaultdict(list)
    for n, x in enumerate(e): by[x[3]].append(n)
    codes = dict(zip("rimnicu sarat|braila|buzau|prahova|ialomita|ilfov|dimbovita|vlasca|teleorman|muscel|arges|olt|romanati|vilcea|dolj|gorj|mehedinti|dorohoi|botosani|suceava|iasi|neamt|roman|vaslui|bacau|tutova|falciu|putna|tecuci|covurlui|constanta|tulcea".split("|"), range(1, 33)))
    def code(c):
        c = fold(c)
        if c.startswith("r"): c = c if c.startswith("ro") else "rimnicu sarat"
        return codes.get(c) or next((v for k, v in codes.items() if c.startswith(k) or k.startswith(c)), None)
    say("counties", {c: code(c) for c in C})
    norm = lambda t: re.sub(r"(ul|u|a|le|l|i)$", "", fold(t).replace(" ", ""))
    rd = collections.defaultdict(list)
    for r in RD: rd[(r["rd_c"][:2], norm(r["nume"]))].append(r)
    random.seed(1); picks = sorted(set(random.sample(sorted(by), 15)) | {87})
    PL = re.compile(r"\b(?:p[liI1Jj!][.,]|plas[aă]|pla[iĭ]ul|plaiŭ|plaiu)\s*([A-ZĂÂÎȘȚŞŢ][\wăâîșțşţ.'-]+)")
    tot, has, com, joined, multi = [collections.Counter() for _ in range(5)]; names = collections.Counter()
    for sh in picks:
        t = json.loads(get(f"{base}t/{sh:03d}.json")); 
        if sh == picks[0]: say("shard type", type(t).__name__, len(t), str(t)[:300])
        arts = list(t.values()) if isinstance(t, dict) else t
        if arts and isinstance(arts[0], list) and len(arts) == 1: arts = arts[0]
        for n, a in zip(by[sh], arts):
            a = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)
            k = K[e[n][1]]
            if k not in ("sat", "com. rur.", "cătun"): 
                continue
            tot[k] += 1; m = PL.search(a[:700])
            if m: has[k] += 1; names[(C[e[n][2]] if e[n][2] >= 0 else "?", m[1])] += 1
            if re.search(r"\bcom", a[:400]): com[k] += 1
            hit = rd.get((f"{code(C[e[n][2]]) if e[n][2] >= 0 else 0:02d}", norm(e[n][0])), [])
            joined[k] += len(hit) == 1; multi[k] += len(hit) > 1
            if m and len(hit) == 1: both = tot["both"] = tot["both"] + 1
            if e[n][0] == "Sălciile": say("SĂLCIILE", k, C[e[n][2]], a[:450])
    say("sampled", dict(tot)); say("states a plasa", dict(has)); say("mentions a commune", dict(com)); say("one RoHGIS match", dict(joined)); say("several", dict(multi)); say(names.most_common(25))
