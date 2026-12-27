"""Trial: join the two readings of the Prahova pages.   python merge.py rows.json cells.json out.json"""
import json, re, sys
text = json.load(open(sys.argv[1])); cells = json.load(open(sys.argv[2]))
num = lambda t: int(t) if re.fullmatch(r"\d+", t or "") else None
UNITS = [(t[0], t[1:]) for t in text["totals"]["Prahova"] if not t[0].startswith("Tot")]
out, source = [], {"both agree": 0, "only one": 0, "differ": 0}
for c in cells:
    if c["village"].startswith("Satul"): continue
    page = int(re.search(r"n(\d+)", c["page"])[1]) * 2 + c["page"].endswith("R")
    old = min((r for r in text["rows"] if r["page"] == page), key=lambda r: abs(r["y"] - c["y"] - 20), default=None)
    old = old if old and abs(old["y"] - c["y"] - 20) < 24 else {}
    row = {"county": "Prahova", "page": page, "y": c["y"], "nr": num(c["nr"]), "village": re.sub(r"[\"'”“’*!]+\d*\s*\.?$", "", c["village"]).strip(), "village2": old.get("village", ""),
           "estate": c["estate"], "estate2": old.get("estate", ""), "owner": c["owner"], "owner2": old.get("owner", "")}
    for k in ("families", "labourers"):
        a, b = old.get(k), num(c[k]); row[k] = a if a is not None else b
        if k == "families": source["both agree" if a == b and a is not None else "only one" if a is None or b is None else "differ"] += 1; row["families_cells"] = b
    out.append(row)
# the plasă: by the number of rows read in each (Prahova only)
bounds = [0, 20, 55, 81, 104, 124, 144]
for i, r in enumerate(out): r["unit"] = "Plasa " + UNITS[next(j for j in range(6) if i < bounds[j + 1])][0]
json.dump({"rows": out}, open(sys.argv[3], "w"), ensure_ascii=False, indent=0)
print("families:", source)
for name, (n, f, l) in UNITS:
    R = [r for r in out if r["unit"] == "Plasa " + name]
    print(f"{name:12} villages {len(R)}/{n}  families {sum(r['families'] or 0 for r in R)}/{f}  labourers {sum(r['labourers'] or 0 for r in R)}/{l}")
