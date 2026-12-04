"""Pobiera wysokosci terenu (NMT) z uslugi GUGiK dla siatki punktow wokol srodka mapy."""
import math, json, sys, urllib.request, urllib.parse, time
LAT0, LON0 = 53.4803096, 18.7533368          # Narutowicza 29 (Nominatim)
def pl1992(lat, lon):
    a = 6378137.0; f = 1 / 298.257222101; e2 = f * (2 - f); ep2 = e2 / (1 - e2)
    k0, l0 = 0.9993, math.radians(19.0)
    p, l = math.radians(lat), math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(p) ** 2); T = math.tan(p) ** 2; C = ep2 * math.cos(p) ** 2
    A = (l - l0) * math.cos(p)
    e4, e6 = e2 * e2, e2 ** 3
    M = a * ((1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * p - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * p)
             + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * p) - (35 * e6 / 3072) * math.sin(6 * p))
    E = k0 * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep2) * A ** 5 / 120)
    Nn = k0 * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24
                                   + (61 - 58 * T + T * T + 600 * C - 330 * ep2) * A ** 6 / 720))
    return Nn - 5300000.0, E + 500000.0      # (x = northing, y = easting) as GUGiK expects
def get(points):
    lst = ",".join("%.2f %.2f" % (x, y) for x, y in points)
    url = "https://services.gugik.gov.pl/nmt/?request=GetHByPointList&list=" + urllib.parse.quote(lst)
    r = urllib.request.Request(url, headers={"User-Agent": "quake2-map-hobby/1.0"})
    return urllib.request.urlopen(r, timeout=60).read().decode()
if __name__ == "__main__":
    x0, y0 = pl1992(LAT0, LON0)
    if sys.argv[1:] == ["test"]:
        print("PL-1992:", round(x0, 2), round(y0, 2)); print(get([(x0, y0)])); sys.exit()
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
    half = 100.0
    n = int(round(2 * half / step)) + 1
    grid = []
    for j in range(n):                       # j: north (y in map) ; i: east (x in map)
        for i in range(n):
            grid.append((x0 + (-half + j * step), y0 + (-half + i * step)))
    out = []
    for k in range(0, len(grid), 100):
        txt = get(grid[k:k + 100])
        for tok in txt.replace(";", ",").split(","):
            tok = tok.strip()
            if tok: out.append(float(tok.split()[-1]))
        time.sleep(0.3)
    json.dump({"step": step, "n": n, "half": half, "h": out, "x0": x0, "y0": y0}, open(sys.argv[2] if len(sys.argv) > 2 else "nmt.json", "w"))
    print("punkty", len(out), "z", len(grid), "min %.2f max %.2f" % (min(out), max(out)))
