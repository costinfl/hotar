"""Point in polygon, and borders as shared lines, for sources that give areas in WGS84 rings of (lat, lon)."""
from collections import defaultdict


def inside_of(rings):
    """A test for points: even-odd rule, with the lines looked up by latitude band; and the box around the rings."""
    bands, lats, lons = defaultdict(list), [], []
    for ring in rings:
        for (y1, x1), (y2, x2) in zip(ring, ring[1:]):
            lats.append(y1); lons.append(x1)
            for band in range(int(min(y1, y2) * 50), int(max(y1, y2) * 50) + 1): bands[band].append((y1, x1, y2, x2))
    box = min(lats), max(lats), min(lons), max(lons)
    def inside(point):
        y, x = point
        if not (box[0] <= y <= box[1] and box[2] <= x <= box[3]): return False
        return sum((y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1 for y1, x1, y2, x2 in bands[int(y * 50)]) % 2 == 1
    return inside


def chain(lines):
    """Lines {number: points} → rings of numbers (~n backwards). A line that is left over means that the border is not closed."""
    ends = defaultdict(list)
    for n, p in lines.items(): ends[p[0]].append(n); ends[p[-1]].append(~n)
    left, rings = set(lines), []
    while left:
        first = min(left); left.discard(first)
        ring, start, at = [first], lines[first][0], lines[first][-1]
        while at != start:
            step = next((n for n in ends[at] if (n if n >= 0 else ~n) in left), None)
            if step is None: return None
            i = step if step >= 0 else ~step
            left.discard(i); ring.append(step); at = lines[i][-1] if step >= 0 else lines[i][0]
        rings.append(ring)
    return rings
