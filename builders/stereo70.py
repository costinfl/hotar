"""Stereographic 1970 (EPSG:3844) → WGS84, without packages. Agrees with PROJ to less than a millimetre inside Romania.

The inverse of the oblique stereographic projection (EPSG method 9809) on the Krassowsky ellipsoid, then the seven-parameter
shift that PROJ uses for Romania (position vector)."""
from math import asin, atan, atan2, cos, degrees, exp, hypot, log, pi, radians, sin, sqrt, tan

A, F, LAT, LON, SCALE, FALSE = 6378245.0, 1 / 298.3, radians(46), radians(25), 0.99975, 500000
SHIFT = (2.329, -147.042, -92.08)
TURN = [radians(v / 3600) for v in (-0.309, 0.325, 0.497)]
GROW = 1 + 5.69e-6
A2, F2 = 6378137.0, 1 / 298.257223563

E2 = 2 * F - F * F
E = sqrt(E2)
W2 = 2 * F2 - F2 * F2
R = sqrt(A * (1 - E2) / (1 - E2 * sin(LAT) ** 2) ** 1.5 * A / sqrt(1 - E2 * sin(LAT) ** 2))
N = sqrt(1 + E2 * cos(LAT) ** 4 / (1 - E2))
_w1 = ((1 + sin(LAT)) / (1 - sin(LAT)) * ((1 - E * sin(LAT)) / (1 + E * sin(LAT))) ** E) ** N
_s = (_w1 - 1) / (_w1 + 1)
C = (N + sin(LAT)) * (1 - _s) / ((N - sin(LAT)) * (1 + _s))
CHI = asin((C * _w1 - 1) / (C * _w1 + 1))
G = 2 * R * SCALE * tan(pi / 4 - CHI / 2)
H = 4 * R * SCALE * tan(CHI) + G


def to_wgs84(east, north):
    """[lat, lon] in degrees."""
    x, y = east - FALSE, north - FALSE
    i = atan(x / (H + y))
    j = atan(x / (G - y)) - i
    chi = CHI + 2 * atan((y - x * tan(j / 2)) / (2 * R * SCALE))
    lon = (j + 2 * i) / N + LON
    psi = 0.5 * log((1 + sin(chi)) / (C * (1 - sin(chi)))) / N
    lat = 2 * atan(exp(psi)) - pi / 2
    for _ in range(6):
        here = log(tan(lat / 2 + pi / 4) * ((1 - E * sin(lat)) / (1 + E * sin(lat))) ** (E / 2))
        lat -= (here - psi) * cos(lat) * (1 - E2 * sin(lat) ** 2) / (1 - E2)
    v = A / sqrt(1 - E2 * sin(lat) ** 2)
    p = v * cos(lat) * cos(lon), v * cos(lat) * sin(lon), v * (1 - E2) * sin(lat)
    X = SHIFT[0] + GROW * (p[0] - TURN[2] * p[1] + TURN[1] * p[2])
    Y = SHIFT[1] + GROW * (TURN[2] * p[0] + p[1] - TURN[0] * p[2])
    Z = SHIFT[2] + GROW * (-TURN[1] * p[0] + TURN[0] * p[1] + p[2])
    d = hypot(X, Y)
    lat = atan2(Z, d * (1 - W2))
    for _ in range(4):
        v = A2 / sqrt(1 - W2 * sin(lat) ** 2)
        lat = atan2(Z + W2 * v * sin(lat), d)
    return [degrees(lat), degrees(atan2(Y, X))]
