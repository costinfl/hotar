"""Reads the articles of the *Marele dicționar geografic al Romîniei* (1898-1902) as split by Marius Comper: for each
village, hamlet and commune, its county, plasă and commune as the article states them. The scan has many reading errors:
"pl." is mostly "pi.", "Oltul" can be "01tul", and the index files some articles under the wrong county, so the county is
read from the text first."""
import csv, json, re
from collections import namedtuple
from difflib import SequenceMatcher
from functools import cache
from common import ROOT, cached, plain

BASE = "https://mariuscomper.uk/satul-tau-la-1900/assets/data/"
KINDS = {"sat": "village", "cătun": "village", "com. rur.": "commune", "com. urb.": "commune", "oraş": "commune", "tîrg": "village"}
COUNTIES = list(csv.DictReader(open(ROOT / "builders/tables/counties_1904.csv", encoding="utf-8")))
Article = namedtuple("Article", "n names kind level county index_county volume page plasa commune text")

UPPER = "A-ZĂÂÎȘȚŞŢ"
LETTERS = "a-zăâîșțşţĭŭíìïîûúüéèáàóôòă"
WORD = rf"[{UPPER}][{UPPER}{LETTERS}']*"
NAME = rf"({WORD}(?:(?:-| )(?:{WORD}|(?:de|din|la|lui|cel|cea|cei|cele|cu|sub|pe|lîngă)(?=-{WORD})))*)"
FILL = r"(?:rur(?:al[ăe])?[., ]*|urb(?:an[ăe])?[., ]*|numit[ăe] |cu numele )?"
PLASA = re.compile(rf"(?:\b[pP][liIL1Jj!íï][.,]?|\bplas[aăe]|\bpl[aă][sş][eiî]\w*|\bplaiul\w*|\bplaiŭ|\bplaiu|\bpla[iĭ])[., ]*(?:(?:şi|si) (?:com|jud)\w*[., ]*)?{NAME}")
COMMUNE = re.compile(rf"(?:\b[cC]om[.,]|\bcomun[aăe]\w*|\bc[.](?= ?[A-Z]))[., ]*{FILL}(?:(?:şi|si) (?:p[liIL1]|jud)\w*[., ]*)?{NAME}")
COUNTY = re.compile(rf"[\]jJ][uai]d(?:eţ\w*|et\w*)?[.,*:; ]*(?:(?:şi|si) (?:p[liIL1]|com)\w*[., ]*)?([{UPPER}][{UPPER}{LETTERS}.\- ]{{2,14}})")


def tidy(text):
    """Undo what the scan does to names: broken hyphens, 01tul for Oltul, d.-j. for de-Jos."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\b[cC]or[nu](?=[.,])|\bcotn(?=[.,])", "com", text)
    text = re.sub(r"\b[0O]\s?[1lI]\s?-?\s?(?=t[eu])", "Ol", text)
    text = re.sub(r"\b[lI]a[lI]omi", "Ialomi", text)
    text = re.sub(r"\s*[-—–]\s*", "-", text)
    for short, long in (("[jJ]", "Jos"), ("s", "Sus"), ("m", "Mijloc")):
        text = re.sub(rf"(?<=[{LETTERS}])[- ]?\s?d[.,]?-?\s?{short}\b[.,„]?(?![{LETTERS}])", f"-de-{long}", text)
        text = re.sub(rf"-de-{long.lower()}\b", f"-de-{long}", text)
    return text


SAME = re.compile(r"\bcom\w*[., ]*(?:rur\w*[., ]*)?(?:tot )?cu ace[l1i]a\S*\s?\S{0,3} nume")


def titles(name):
    """The index writes "Cătiașului (Gura-)" for Gura-Cătiașului and "Dolna (Mahalaua)" for a second name."""
    name = re.split(r"[.,;:] ?(?:V|\(V)", name)[0].strip(" .,")
    for old, new in (("ş", "ș"), ("ţ", "ț"), ("Ş", "Ș"), ("Ţ", "Ț"), ("ĭ", "i"), ("ŭ", "u")): name = name.replace(old, new)
    name = name.replace("Băleni-Mo-trogani", "Băleni-Motrogani")      # broken at the end of a line; vol. 1, p. 295 has it whole
    name = re.sub(r"î(?=$|[- )])", "i", name)                # the old short ĭ, as the scan reads it
    m = re.fullmatch(r"(.+?) ?\((.+?)(-?)\)", name)
    if not m: return [name]
    return [f"{m[2]}-{m[1]}"] if m[3] else [m[1].strip(), m[2].strip()]


@cache
def key(name):
    """One key for the spellings of a name: no diacritics, no hyphens, no article or case ending."""
    words = [re.sub(r"[^a-z]", "", w) for w in re.split(r"[-\s]+", plain(name))]
    word = "".join(re.sub(r"(?<=[a-z]{3})(ului|ul|u)$", "", re.sub(r"(?<=[a-z]{3})ii$", "i", w)) for w in words)
    for a, b in (("oe", "oie"), ("aeni$", "aieni"), ("ae", "aie"), ("^isv", "izv"), ("sb", "zb")): word = re.sub(a, b, word)
    return re.sub(r"(ului|ilor|elor|ul|ei|ii|u|a|e|i|l)$", "", word) if len(word) > 4 else word


def renamed(name, label):
    """Another name, not a spelling or an ending: also when only the number differs (30 Decembrie, 1 Decembrie)."""
    return key(name) != key(label) or re.findall(r"\d+", name) != re.findall(r"\d+", label)


@cache
def close(a, b):
    """The same word but for one or two misread letters."""
    if a == b: return True
    if min(len(a), len(b)) < 5 or abs(len(a) - len(b)) > 2: return False
    return SequenceMatcher(None, a, b, autojunk=False).ratio() >= (0.84 if min(len(a), len(b)) < 9 else 0.87)


def cut(name):
    """Drop a following sentence taken for part of the name, and a word broken by the scan's page headings."""
    return re.split(r"[ -](?:Are|Este|E|Vez\w*|Ve[zd]i|Și|Şi|La|Se|Sat\w*|In|Din|Pe|Com|Cu|Aci|Aici|Lîngă|Numele|Teritoriul|Locuitorii|Situat\w*)(?= |-|$)", name)[0]


@cache
def county_of(text):
    word = re.sub(r"[^a-z]", "", plain(text))
    if re.match(r"r(im\w*)?s[ăa]?r", word): return "01"
    best = max(COUNTIES[1:], key=lambda c: SequenceMatcher(None, plain(c["dictionary"]), word[:len(plain(c["dictionary"]))]).ratio())
    target = plain(best["dictionary"])
    return best["code"] if SequenceMatcher(None, target, word[:len(target)]).ratio() >= 0.8 else None


def files():
    """store/dictionary: index.json and t000.json to t099.json, fetched once, three seconds apart."""
    index = json.loads(cached("dictionary/index.json", BASE + "index.json"))
    texts = {}
    for shard in range(1 + max(e[3] for e in index["e"])):
        texts.update({int(k): v for k, v in json.loads(cached(f"dictionary/t{shard:03d}.json", f"{BASE}t/{shard:03d}.json")).items()})
    return index, texts


def load():
    index, texts = files()
    code = {c["dictionary"]: c["code"] for c in COUNTIES}
    out = []
    for n, (name, kind, county, *_ ) in enumerate(index["e"]):
        kind = index["kinds"][kind]
        if kind not in KINDS or n not in texts: continue
        body = tidy(" ".join(texts[n]["t"]))
        head = body[len(name):420]
        stated = next((c for m in COUNTY.finditer(head) if (c := county_of(m[1]))), None)
        filed = code[index["counties"][county]] if county >= 0 else None
        plasa = (m := PLASA.search(head)) and cut(m[1])
        commune = None
        if KINDS[kind] == "village":
            m, same = COMMUNE.search(head), SAME.search(head)
            commune = titles(name)[0] if same and (not m or same.start() <= m.start()) else m and cut(m[1])
        out.append(Article(n, titles(name), kind, KINDS[kind], stated or filed, filed, texts[n]["v"], texts[n]["p"], plasa, commune, head))
    return out


if __name__ == "__main__":
    from collections import Counter
    A = load()
    print(len(A), Counter(a.level for a in A), "plasă", sum(bool(a.plasa) for a in A), "commune named", sum(bool(a.commune) for a in A), "other county than the index", sum(a.county != a.index_county for a in A), "no county", sum(not a.county for a in A))
