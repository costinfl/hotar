"""Reads what the articles of ro.wikipedia say about raions and regions, 1950-1968 → builders/tables/rowiki_1950.csv.

    python tools/rowiki_1950.py ARTICLES.json      # {Wikidata id: {title, rev, text}}

The articles use a few fixed phrases ("În 1950, comuna a fost arondată raionului X din regiunea Y și apoi (după 1952) din regiunea Z").
Only a sentence of which every word is understood is read; the others are listed with -v and left out."""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "builders"))
from common import ROOT
import wikidata

NAME = r"(?:[A-ZȘȚÎÂ0-9][\w.ăâîșț]*(?:[ -](?:(?:de|din|cel|la|lui|pe)[ -])?[A-ZȘȚÎÂ0-9][\wăâîșț.]*)*)"
# the regions, and the years in which each existed: 1950 (Law 5), 1952 (Decree 331), 1956 (Decree 12), 1960 (Law 3)
REGIONS = {
    (1950, 1952): "Arad Argeș Bârlad Bihor Botoșani Buzău Dolj Gorj Ialomița Mureș Prahova Putna Rodna Severin Sibiu Teleorman Vâlcea",
    (1950, 1956): "Arad Bârlad", (1950, 1968): "Bacău București Cluj Galați Hunedoara Iași Suceava", (1950, 1960): "Constanța Timișoara Baia_Mare Stalin", (1952, 1960): "Craiova Oradea Pitești", (1952, 1968): "Ploiești",
    (1960, 1968): "Argeș Banat Brașov Crișana Dobrogea Maramureș Oltenia"}
SAME = {"Roșiorii de Vede": "Roșiori de Vede", "Turnul Măgurele": "Turnu Măgurele", "Tg. Jiu": "Târgu Jiu", "Tg. Neamț": "Târgu Neamț", "Curtea de Arges": "Curtea de Argeș", "Drăgănești Olt": "Drăgănești-Olt", "Drăgănești Vlașca": "Drăgănești-Vlașca",
        "Iasi": "Iași", "Galati": "Galați", "Focsani": "Focșani", "Târgu Bujor": "Bujor", "N. Bălcescu": "Nicolae Bălcescu", "V.I. Lenin": "V. I. Lenin", "Bechet": "Gura Jiului"}              # several articles give both names: "raionului Bechet (Gura Jiului)"
UNCLEAR = {"Drăgănești", "Vida"}                                      # there were two: -Olt and -Vlașca


def clean(x):
    x = re.sub(r"<!--.*?-->", "", x, flags=re.S)
    x = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", x, flags=re.S)
    x = re.sub(r"\{\{s?ndash?\}\}|&nbsp;|\u00a0", " ", x)
    for _ in range(4): x = re.sub(r"\{\{[^{}]*\}\}", "", x)
    x = re.sub(r"\[\[(?:Fișier|File|Imagine|Image):[^\]]*\]\]", "", x)
    x = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", x)
    return re.sub(r"'{2,}|<[^>]*>", "", x).translate(str.maketrans("şţŞŢ", "șțȘȚ"))


# what follows one of these is another fact (a village moved, a name changed), if it names no raion or region
ASIDE = re.compile(r"[,;:]? (?:satul|satele|în timp\b|între timp|iar satul|iar satele|când (?:a|au|s-a)|timp în care|dar satul|dar în timp|perioadă în care|tot atunci)|[,;] (?:comuna|comunele|tot atunci|ea a|în \d{4}, când)|, (?:fiind|având|până la)\b|(?<=[a-zăâîșț)])\. |,? iar [iî]n (?:anul )?1968|,? iar [iî]n (?:anul )?\d{4},? (?:satul|satele|comuna|comunele)|,? iar în (?:acest |același )?timp|,? recăpătând")
WORDS = r"""a au fost arondat\w* transferat\w* inclus\w* trecut\w* intrat încadrat\w* integrat\w* alocat\w* rearondat\w* atașat\w* repartizat\w* trecând fiind s-a s-au aflat regăsit la în din al a ai ale și iar apoi cadrul
componența administrarea administrația administrare subordinea structura urma cea cel care raion raionul raionului comuna comunele comune localitatea satul așezarea orașul ea ele el cele două trei patru cinci ambele fostele
făcut parte până de după căruia care, atunci mai târziu ulterior reorganizarea reorganizării administrativ administrative administrativ-teritoriale reforma teritoriale noul nou formatul aceeași regiune aceleiași regiuni regiunii același această aceasta
odată cu tot anul septembrie an fi dependentă devenit reședința reședință înființat nou-înființat nou-înființatului nouînființatul acesta""".split()
WORD = re.compile("|".join(sorted(WORDS, key=len, reverse=True)))
TOKENS = re.compile(rf"""(?P<between>între\ (?P<b1>19[56]\d)\ și\ (?P<b2>19[56]\d))
 |(?P<two>doi\ ani\ mai\ târziu|peste\ doi\ ani|după\ doi\ ani|doi\ ani\ după)
 |(?P<until>până\ în\ (?:anul\ )?1968)
 |(?P<year>19[56]\d)
 |(?P<raion>[Rr]aion(?:ul|ului)?\ (?P<r>{NAME}))
 |(?P<region>[Rr]egiun(?:ea|ii|e)\ (?P<g>(?:Autonom[ăe]\ Maghiar[ăe]|Mureș[ -]Autonomă\ Maghiară|{NAME})))
 |(?P<capital>orașul(?:ui)?\ (?:republican|regional)\ București)
 |(?P<subject>\b(?:comun(?:a|ele|ei)|localitatea|satul|orașul|orașului)\ {NAME}(?:(?:,\ |\ și\ (?:comuna\ )?){NAME})*)
 |(?P<word>[^\s,()]+)|(?P<space>[\s,()]+)""", re.X)


def chain(sentence):
    """[(year, "raion"|"region", name)], the last year if "until 1968" is said, and whether several communes are meant; or a reason why not."""
    s = re.sub(r"\(Gura Jiului\)", "", sentence.strip(" ."))
    s = re.sub(r",? ?iar (?=(?:(?:din|după|în|de la) )?(?:anul )?(?:195[1-9]|196[0-7]|doi ani(?: mai târziu)?),? (?:la |în |din |al |a |raion|regiun))", " și ", s)
    s = re.sub(r"^(În (?:anul )?1950),? jude\w+(?: [A-ZȘȚÎÂ]\w+)*(?: și \w+)? (?:a fost desființat|au fost desființate|s-au? desființat|au dispărut),? (?:iar )?", r"\1, ", s)
    s = re.sub(r",? cu reședința la [A-ZȘȚÎÂ]\w+,?", "", s)
    if (m := re.search(r"\bîn (?:anul )?1950\b", s)) and not re.search(r"[Rr]aion|[Rr]egiun|19\d\d", s[:m.start()]): s = "Î" + s[m.start() + 1:]
    if re.match(r"(?:Î|î)n (?:anul |septembrie )?1950", s) is None: return "does not begin with 1950"
    out, year, back, many, until = [], 1950, None, False, False
    cut = next((m for m in ASIDE.finditer(s, 8) if re.search(r"[Rr]aion|[Rr]egiun", s[:m.start()])), None)
    if cut:
        rest = s[cut.start():]
        if re.search(r"[Rr]aion|[Rr]egiun", rest): return "more than one statement"
        s = s[:cut.start()]
    s = s.strip(" ,;:")
    for m in TOKENS.finditer(s):
        k = m.lastgroup if m.lastgroup not in ("b1", "b2", "r", "g") else None
        k = next(n for n in ("between", "two", "until", "year", "raion", "region", "capital", "subject", "word", "space") if m[n])
        if k == "year":
            y = int(m[k])
            if y < year: return "years out of order"
            year = y
        elif k == "between":
            back = (int(m["b1"]), int(m["b2"])); year = back[0]
        elif k == "two": year += 2
        elif k == "until": until = True
        elif k in ("raion", "region"):
            name = (m["r"] or m["g"]).strip(" .")
            kind = "raion" if k == "raion" else "region"
            if [x for x in out if x[0] == year and x[1] == kind]: return "two units at one time"
            before = [x for x in out if x[1] == kind]
            out.append((year, kind, name))
            if back:
                if not before: return "between, but nothing before"
                out.append((back[1], kind, before[-1][2])); year, back = back[1], None
        elif k == "capital": out.append((year, "region", "București (oraș)"))
        elif k == "subject": many |= m[k].startswith("comunele") or " și " in m[k] or ", " in m[k]
        elif k == "word":
            w = m[k].strip(".;:").lower()
            if w in ("comunele", "două", "trei", "patru", "ele", "ambele") and "ani" not in w: many = True
            if w == "iar": return "more than one statement"
            if w and w not in ("în", "–", "-") and not WORD.fullmatch(w): return f"word: {w}"
    if not out: return "no unit"
    return sorted(out, key=lambda x: x[0]), until, many


WRONG_REGION = []


def region_end(name, year):
    """The year in which the region that existed in `year` was abolished; None: there was no such region then."""
    if name == "București (oraș)" or "Autonom" in name: return 1968
    return max((b for (a, b), names in REGIONS.items() if a <= year < b and name in [n.replace("_", " ") for n in names.split()]), default=None)


def read(text):
    """The chain of one article, or a reason."""
    best = "nothing about 1950"
    for para in clean(text).split("\n"):
        if "1950" not in para or not re.search("[Rr]aion|[Rr]egiun", para): continue
        parts = [p.strip() for p in re.split(r"(?<=[a-zăâîșț)0-9\"”])\. +(?=[A-ZÎȘȚÂ])", para)]
        for i, s in enumerate(parts):
            if not re.search("1950", s) or not re.search("[Rr]aion|[Rr]egiun", s): continue
            if (m := re.search(r"(?:, (?:după care|iar|pentru ca)|; ?| și) (în (?:anul )?1950.*)", s)) and not re.match("[ÎI]n (?:anul |septembrie )?1950", s): s = "Î" + m[1][1:]
            got = chain(s)
            if isinstance(got, str): best = f"{got} | {s[:400]}"; continue
            later = [x for x in parts[i + 1:] if re.search(r"19(?:5\d|6[0-7])", x) and re.search("[Rr]aion|[Rr]egiun", x)]
            for x in later:                      # "În 1960, comuna a trecut la raionul X"
                m = re.fullmatch(rf"În (?:anul )?(19(?:5\d|6[0-7])), (?:comuna|ea|comunele)(?: {NAME})? (?:a|au) (?:fost )?(?:trecut\w*|transferat\w*|arondat\w*|inclus\w*) (?:la |în )?raion(?:ul|ului) ({NAME})(?: (?:din|al) (?:regiunea|regiunii) ({NAME}))?", x.strip(" ."))
                if not m and int(re.search(r"19(?:5\d|6[0-7])", x)[0]) <= got[0][-1][0]: continue                 # about another place, or told already
                if not m: got = (got[0], int(re.search(r"19(?:5\d|6[0-7])", x)[0]), got[2]); break       # something changed then, but it is not clear what
                got[0].append((int(m[1]), "raion", m[2]))
                if m[3]: got[0].append((int(m[1]), "region", m[3]))
            for y, kind, n in got[0]:
                if kind == "raion" and n in UNCLEAR: return f"raion {n} | {s[:300]}"
            return got
    return best


def main():
    articles, items = json.load(open(sys.argv[1], encoding="utf-8")), wikidata.load(quiet=True)
    rows, why, raions, examples = [], Counter(), Counter(), []
    for q, a in articles.items():
        if q not in items: continue
        got = read(a["text"])
        if isinstance(got, str): why[got.split(" | ")[0]] += 1; examples.append((a["title"], got)); continue
        steps, until, many = got
        for kind in ("raion", "region"):
            mine = [x for x in steps if x[1] == kind]
            mine = [x for i, x in enumerate(mine) if not i or x[2] != mine[i - 1][2]]
            for i, (y, _, n) in enumerate(mine):
                n = SAME.get(n, n)
                if kind == "raion": raions[n] += 1
                end = str(mine[i + 1][0]) if i + 1 < len(mine) else f"{min(steps[-1][0], until)}..{until}" if type(until) is int else "1968" if until else f"{steps[-1][0]}..1968"
                if kind == "region":             # an article may name a region in a year in which it did not exist, or miss the reform that ended it
                    last = region_end(n, y)
                    if not last: WRONG_REGION.append((a["title"], n, y)); continue
                    end = "..".join(dict.fromkeys(str(min(int(x), last)) for x in end.split("..")))
                rows.append([wikidata.id_of(q, items[q]), a["title"], a["rev"], "several" if many else "one", kind, n, y, end])
    rows.sort(key=lambda r: (int(r[0].split(":")[1]), r[4], r[6]))
    with open(ROOT / "builders/tables/rowiki_1950.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("commune article revision communes kind unit from to".split()); w.writerows(rows)
    print(len(articles), "articles,", len({r[0] for r in rows}), "read;", dict(why.most_common(40)), "; region left out:", len(WRONG_REGION))
    print("raions", len(raions), sorted(raions.items(), key=lambda x: (x[1], x[0])))
    if "-v" in sys.argv:
        for x in WRONG_REGION: print("- region left out |", *x)
        for t, e in examples:
            if not e.startswith("nothing"): print("-", t, "|", e)


if __name__ == "__main__": main()
