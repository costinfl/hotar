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
    """Turn the page so that its rules are level."""
    ink = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY_INV)[1]
    best = max(np.arange(-0.8, 0.81, 0.1), key=lambda d: float((np.diff((turn(ink[::3, ::3], d, 0) > 0).sum(1).astype(float)) ** 2).sum()))
    return turn(img, best, 255)


def turn(img, d, fill):
    h, w = img.shape
    return cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), d, 1), (w, h), flags=cv2.INTER_LINEAR, borderValue=fill)


WIDTHS = np.cumsum([0, 63, 210, 265, 231, 178, 525, 105, 158])


def nine(ups):
    """The nine rules of the table among the upright marks of a row (the scan's edges leave others)."""
    for x in ups:
        near = [min(ups, key=lambda u: abs(u - x - w)) for w in WIDTHS]
        if all(abs(u - x - w) < 22 for u, w in zip(near, WIDTHS)): return near
    return None


def tables(img):
    """Every ruled table with eight columns: (y, x lines, y lines). Level rules that meet seven upright ones."""
    ink = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 51, 15)
    h = cv2.morphologyEx(cv2.dilate(ink, np.ones((3, 1), np.uint8)), cv2.MORPH_OPEN, np.ones((1, 90), np.uint8))
    v = cv2.morphologyEx(cv2.dilate(ink, np.ones((1, 3), np.uint8)), cv2.MORPH_OPEN, np.ones((36, 1), np.uint8))
    level = groups(np.where((h > 0).sum(1) > 900)[0])
    runs = []
    for a, b in zip(level, level[1:]):
        ups = groups(np.where((v[a + 4:b - 3] > 0).sum(0) > (b - a) * 0.6)[0], 25) if b - a > 24 else []
        ups = nine(ups)
        if ups:
            if runs and runs[-1][-1][1] >= a - 12: runs[-1].append((a, b, ups))
            else: runs.append([(a, b, ups)])
    for run in runs:
        yield run[0][0], [int(np.median([u[i] for _, _, u in run])) for i in range(9)], [(a, b) for a, b, _ in run]


def read(cell, digits):
    if digits: cell = cv2.resize(cell, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
    cell = cv2.copyMakeBorder(cell, 14, 14, 14, 14, cv2.BORDER_CONSTANT, value=255)
    if (cell < 140).sum() < 40: return ""
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        cv2.imwrite(f.name, cell)
        args = ["-l", "eng" if digits else "ron", "--psm", "7" if digits else "6"] + (["-c", "tessedit_char_whitelist=0123456789-"] if digits else [])
        t = subprocess.run(["tesseract", f.name, "-", *([] if digits else ["--tessdata-dir", DATA]), *args], capture_output=True, text=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
    return re.sub(r"\s+", " ", re.sub(r"-\n", "", t)).strip()


def main():
    jobs, out = [], []
    for arg in sys.argv[2:]:
        path, sides = arg.split(":")
        page = cv2.imread(path, 0); mid = page.shape[1] // 2
        for side in sides:
            img = straight(page[:, :mid] if side == "L" else page[:, mid:])
            for y, xs, ys in tables(img):
                print(path, side, "rows", len(ys))
                for a, b in ys:
                    row = {"page": path + side, "y": a}; out.append(row)
                    for c, x0, x1 in zip(COLS, xs, xs[1:]): jobs.append((row, c, img[a + 5:b - 4, x0 + 7:x1 - 6]))
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        for (row, c, _), t in zip(jobs, ex.map(lambda j: read(j[2], j[1] in ("nr", "families", "labourers")), jobs)): row[c] = t
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__": main()
