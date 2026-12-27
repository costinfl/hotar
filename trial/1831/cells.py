"""Trial: read the ruled tables from the page images, cell by cell.   python cells.py out.json n86.jpg:R n87.jpg:LR ..."""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np

DATA = os.environ.get("TESSDATA", "tess")
COLS = ["nr", "village", "estate", "kind", "tenure", "owner", "families", "labourers"]


def groups(v, gap=12):
    out = []
    for i in v:
        if out and i - out[-1][-1] <= gap: out[-1].append(i)
        else: out.append([i])
    return [int(np.mean(g)) for g in out]


def straight(img):
    """The page turned so that its rules are level, and the angle."""
    ink = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY_INV)[1][::3, ::3]
    level = lambda d: float((np.diff((turn(ink, d, 0) > 0).sum(1).astype(float)) ** 2).sum())
    best = max(np.arange(-3, 3.01, 0.2), key=level)
    best = max(np.arange(best - 0.2, best + 0.21, 0.05), key=level)
    return turn(img, best, 255), float(best)


def turn(img, d, fill):
    h, w = img.shape
    return cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), d, 1), (w, h), flags=cv2.INTER_LINEAR, borderValue=fill)


WIDTHS = [np.cumsum(w) for w in ([0, 63, 210, 265, 231, 178, 525, 105, 158], [0, 62, 208, 265, 213, 178, 523, 105, 156])]     # the second in Dolj


def nine(ups):
    """Known widths first; else any nine marks as wide as a table."""
    known = nine_known(ups)
    if known or len(ups) != 9 or not 1600 < ups[-1] - ups[0] < 1850: return known
    return ups


def nine_known(ups):
    """The nine rules of the table among the upright marks of a row (the scan's edges leave others)."""
    for widths in WIDTHS:
        for x in ups:
            near = [min(ups, key=lambda u: abs(u - x - w)) for w in widths]
            if all(abs(u - x - w) < 14 for u, w in zip(near, widths)): return near
    return None


def tables(img):
    """Every ruled table with eight columns: (y, x lines, y lines). Level rules that meet seven upright ones."""
    ink = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 51, 15)
    h = cv2.morphologyEx(cv2.dilate(ink, np.ones((3, 1), np.uint8)), cv2.MORPH_OPEN, np.ones((1, 90), np.uint8))
    v = cv2.morphologyEx(cv2.dilate(ink, np.ones((1, 3), np.uint8)), cv2.MORPH_OPEN, np.ones((36, 1), np.uint8))
    level = groups(np.where((h > 0).sum(1) > 900)[0])
    ups = {}
    for a, b in zip(level, level[1:]):
        if b - a > 24: ups[a, b] = groups(np.where((v[a + 4:b - 3] > 0).sum(0) > (b - a) * 0.6)[0], 25)
    found = {k: n for k, u in ups.items() if (n := nine(u))}
    if not found: return
    # a row whose rules are broken still belongs, when most of its marks are where the page's table has them
    usual = [int(np.median([n[i] for n in found.values()])) for i in range(9)]
    for k, u in ups.items():
        if k not in found and sum(any(abs(x - y) < 16 for x in u) for y in usual) >= 6: found[k] = usual
    runs = []
    for (a, b), n in sorted(found.items()):
        if runs and runs[-1][-1][1] >= a - 12: runs[-1].append((a, b, n))
        else: runs.append([(a, b, n)])
    for run in runs:
        yield run[0][0], [int(np.median([u[i] for _, _, u in run])) for i in range(9)], [(a, b) for a, b, _ in run]


def ocr(cell, *args):
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        cv2.imwrite(f.name, cell)
        t = subprocess.run(["tesseract", f.name, "-", *args], capture_output=True, text=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
    return re.sub(r"\s+", " ", re.sub(r"[-¬]\n", "", t)).strip()


def read(cell, digits):
    if (cell[3:-3, 3:-3] < 140).sum() < 25: return ""
    if not digits: return ocr(cv2.copyMakeBorder(cell, 14, 14, 14, 14, cv2.BORDER_CONSTANT, value=255), "-l", "ron", "--psm", "6", "--tessdata-dir", DATA)
    # numbers: several readings, joined by "/"; the merging step decides
    ys, xs = np.where(cell < 140)
    cell = cell[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    big = cv2.copyMakeBorder(cv2.resize(cell, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC), 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=255)
    pad = cv2.copyMakeBorder(cell, 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=255)
    only = ["-c", "tessedit_char_whitelist=0123456789"]
    got = [ocr(big, "-l", "eng", "--psm", "7", *only), ocr(pad, "-l", "ron", "--psm", "7", "--tessdata-dir", DATA, *only), ocr(big, "-l", "eng", "--psm", "10" if cell.shape[1] < 24 else "8", *only)]
    return "/".join(got)


def main():
    jobs, out = [], []
    for arg in sys.argv[2:]:
        path, sides = arg.split(":")
        page = cv2.imread(path, 0); mid = page.shape[1] // 2
        for side in sides:
            img, angle = straight(page[:, :mid] if side == "L" else page[:, mid:])
            for y, xs, ys in tables(img):
                print(path, side, "rows", len(ys))
                for a, b in ys:
                    row = {"page": os.path.basename(path) + side, "y": a, "y2": b, "angle": round(angle, 2), "xs": xs}; out.append(row)
                    for c, x0, x1 in zip(COLS, xs, xs[1:]): jobs.append((row, c, img[a + 5:b - 4, x0 + 7:x1 - 6]))
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        for (row, c, _), t in zip(jobs, ex.map(lambda j: read(j[2], j[1] in ("nr", "families", "labourers")), jobs)): row[c] = t
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__": main()
