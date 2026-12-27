"""Trial: the village tables of the 1831 census of Wallachia, from the word positions of the scan's text layer.

    python extract.py <..._djvu.xml> rows.json

Each scan is two book pages. A table row starts at its number of families; what lies between it and the next one,
column by column, is the row. The tables at the end of each county give the check: villages, families, labourers.
"""
import difflib, json, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET

COUNTIES = ["Mehedinți", "Gorj", "Vâlcea", "Dolj", "Romanați", "Olt", "Argeș", "Muscel", "Dâmbovița", "Prahova", "Saac",
            "Buzău", "Slam Râmnic", "Teleorman", "Vlașca", "Ilfov", "Ialomița", "Brăila"]
HEADING = re.compile(r"^JUDE[TŢȚ]UL")
UNIT = re.compile(r"^(Plasa|Plaiul)\s+(?!,)")
FOOT = re.compile(r"Arhivele\s+Na")
COLS = ["village", "estate", "kind", "tenure", "owner", "families", "labourers"]


def plain(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if c.isalpha() and c < "\u0250")


def county_of(line):
    names = {plain(c): i for i, c in enumerate(COUNTIES)}
    hit = difflib.get_close_matches(plain(line.split(None, 1)[1]) if " " in line else "", names, 1, 0.6)
    return names[hit[0]] if hit else None


def halves(path):
    """Every book page: [(y centre, x, text, x2)], left page before right."""
    for _, o in ET.iterparse(path):
        if o.tag != "OBJECT": continue
        width = int(o.get("width"))
        left, right = [], []
        for w in o.iter("WORD"):
            c = [int(v) for v in w.get("coords").split(",")[:4]]
            if (w.text or "").strip():
                (left if c[0] < width / 2 else right).append(((c[1] + c[3]) / 2, c[0], w.text.strip(), c[2]))
        yield sorted(left); yield sorted(right)
        o.clear()


def lines(words, gap=20):
    out = []
    for w in words:
        if out and w[0] - out[-1][0] < gap: out[-1][1].append(w)
        else: out.append([w[0], [w]])
    return [(y, sorted(ws, key=lambda w: w[1])) for y, ws in out]


def number(text):
    t = text.translate(str.maketrans("IlOoS", "11005")).strip(".,;:'`’*•■ ")
    return int(t) if re.fullmatch(r"\d{1,4}", t) else None


def text(words):
    out = ""
    for _, ws in lines(sorted(words)):
        for w in ws: out = out[:-1] + w[2] if out.endswith(("¬", "-")) and len(out) > 2 and out[-2] != " " else f"{out} {w[2]}"
    return re.sub(r"\s+", " ", out).strip(" .;'`’|_")


def main(path):
    county, unit, mode, rows, totals, cols, closed = 0, "?", "table", [], {}, None, 0
    for page, words in enumerate(halves(path)):
        if not words or page < 66: continue   # the introduction
        ls = lines(words)
        foot = next((y for y, ws in ls if FOOT.search(" ".join(w[2] for w in ws))), None)
        marks, now = [], mode   # (y, what, value); the mode as the page goes on
        if mode == "totals" and page > closed:   # the next county, its heading unread
            marks.append((-20, "county", county + 1)); now = "table"
        for y, ws in ls:
            s = " ".join(w[2] for w in ws)
            if foot and y > foot - 15: break
            if HEADING.match(s): marks = [m for m in marks if m[1] != "county"] + [(y, "county", county_of(s))]; now = "table"
            elif re.match(r"^Jude[tţț]ul\s", s) and len(ws) < 5 and ws[0][1] % 2208 > 0: marks.append((y, "totals", None)); now = "totals"
            elif UNIT.match(s) and len(ws) < 8 and now != "totals" and not number(ws[-1][2]): marks.append((y, "unit", s.strip(" *'‘’\"")))
        end = foot - 15 if foot else 1e9
        marks.append((end, "end", None))
        prev = 0
        for y, what, value in marks:
            band = [w for w in words if prev < w[0] < y - 12]
            if mode == "totals":
                for _, ws in lines(band):
                    nums = [number(w[2]) for w in ws]
                    ok = [n for n in nums if n is not None]
                    label = " ".join(w[2] for w, n in zip(ws, nums) if n is None and len(w[2]) > 1 and not re.match(r"^\d", w[2]))
                    if len(ok) >= 3 and label: totals.setdefault(COUNTIES[county], []).append([label, *ok[-3:]])
            elif mode == "table" and unit:
                cols = table(band, cols, rows, county, unit, page)
            if what == "county": county, mode, unit = value, "table", "?"
            elif what == "unit" and mode == "table": unit = value
            elif what == "totals" and mode == "table": mode, closed = "totals", page
            prev = y + 12 if what != "end" else y
    for r in rows:   # a county's first heading, unread: the first line of its totals
        if r["unit"] == "?" and totals.get(r["county"]): r["unit"] = "Plasa " + totals[r["county"]][0][0]
    json.dump({"rows": rows, "totals": totals}, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
    return rows, totals


def table(band, cols, rows, county, unit, page):
    ls = lines(band)
    # the header gives where the columns are: "Nr. Satul Numele moşiei Felul moşiei Felul Cine stăpânea moşia fami- feciorilor"
    head = None
    for k, (y, ws) in enumerate(ls):
        x = {}
        for w in ws:
            t = w[2]
            if t.startswith("Satul"): x["village"] = w[1]
            elif t.startswith("Numele"): x["estate"] = w[1]
            elif t.startswith("Felul"): x["tenure" if "kind" in x else "kind"] = w[1]
            elif t.startswith("Cine"): x["owner"] = w[1]
            elif t.startswith("fami"): x["families"] = w[1]
            elif t.startswith("fecior"): x["labourers"] = w[1]
        if len(x) >= 5 and "families" in x: head, top = x, y; break
    if head:
        cols = {**{c: v for c, v in head.items()}}
        body = [w for w in band if w[0] > top + 62]
    else: body = band
    if not cols or not body: return cols
    if not head:   # a continued page: the same columns, moved with the page's families column
        nums = [w[1] for w in body if number(w[2]) is not None and w[1] > min(v[1] for v in body) + 1200]
        if not nums: return cols
    left = min(w[1] for w in body)
    fam, lab = cols["families"], cols.get("labourers", cols["families"] + 105)
    shift = 0 if head else round(statistics.median(w[1] for w in body if number(w[2]) is not None and w[1] > left + 1430 and w[1] < left + 1590) - fam) if any(number(w[2]) is not None and left + 1430 < w[1] < left + 1590 for w in body) else 0
    split = (fam + lab + 90) / 2 + shift
    is_fam = lambda w: fam - 45 + shift <= w[1] and (w[1] + w[3]) / 2 < split and (number(w[2]) is not None)
    is_lab = lambda w: w[1] > split - 20 and (w[1] + w[3]) / 2 >= split and number(w[2]) is not None
    is_nr = lambda w: w[1] < left + 60 and re.fullmatch(r"\d{1,3}[.,;:]", w[2])
    starts = []   # a row starts at its families, or, when the scan lost them, at its labourers or its number
    for y in sorted(w[0] for w in body if is_fam(w)):
        if not starts or y - starts[-1] > 26: starts.append(y)
    for found in (is_lab, is_nr):
        for y in sorted(w[0] for w in body if found(w)):
            if all(abs(y - o) > 30 for o in starts): starts.append(y)
    starts.sort()
    # the village column starts where most names start
    names = [w[1] for w in body if left + 25 < w[1] < left + 140 and len(w[2]) > 2]
    v = statistics.mode([round(n / 4) * 4 for n in names]) if names else left + 65
    est = v + 210
    for a, y in enumerate(starts):
        nxt = starts[a + 1] if a + 1 < len(starts) else y + 135
        ws = [w for w in body if y - 21 <= w[0] < nxt - 21]
        pick = lambda lo, hi: [w for w in ws if lo <= w[1] < hi]
        row = {"county": COUNTIES[county], "unit": unit, "page": page, "y": round(y),
               "village": text([w for w in pick(v - 14, est - 12)]), "estate": text(pick(est - 12, v + 480)),
               "kind": text(pick(v + 480, v + 690)), "tenure": text(pick(v + 690, v + 868)), "owner": text(pick(v + 868, fam - 48 + shift)),
               "families": next((number(w[2]) for w in ws if is_fam(w)), None),
               "labourers": next((number(w[2]) for w in sorted(ws) if is_lab(w)), None)}
        if not row["village"] and not row["estate"] and not row["owner"]: continue
        rows.append(row)
    return cols


if __name__ == "__main__":
    rows, totals = main(sys.argv[1])
    for c in COUNTIES:
        got = [r for r in rows if r["county"] == c]
        want = next((t for t in totals.get(c, []) if t[0].startswith("Tot")), None)
        print(f"{c:12} rows {len(got):4} families {sum(r['families'] or 0 for r in got):6} labourers {sum(r['labourers'] or 0 for r in got):5} | book {want}")
