"""Eave / ridge height of every OSM building from the LiDAR cut (lidar_extract.py) -> data/lidar_h.json.
usage: python lidar_heights.py obszar.npz ../data/data.json ../data/lidar_h.json"""
import json, sys
import numpy as np
from matplotlib.path import Path
L = np.load(sys.argv[1]); x, y, z, c = L['x'], L['y'], L['z'], L['c']
gm = c == 2; G = np.c_[x[gm], y[gm]]; Gz = z[gm]                       # class 2 = ground
keep = ~np.isin(c, [2, 3, 4, 5, 7]); P = np.c_[x[keep], y[keep]]; Pz = z[keep]   # no ground / vegetation / noise
def segd(px, py, poly):
    d = np.full(px.shape, 1e9)
    for i in range(len(poly)):
        ax, ay = poly[i - 1]; bx, by = poly[i]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0, 1); d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
    return d
out = {}
for e in json.load(open(sys.argv[2])):
    t = e['t']
    if 'building' not in t or 'g' not in e: continue
    g = e['g']; key = "%.1f,%.1f" % tuple(g[0]); xs = [q[0] for q in g]; ys = [q[1] for q in g]
    bb = (P[:, 0] > min(xs) - 1) & (P[:, 0] < max(xs) + 1) & (P[:, 1] > min(ys) - 1) & (P[:, 1] < max(ys) + 1)
    q = P[bb]; qz = Pz[bb]; ins = Path(g).contains_points(q); q = q[ins]; qz = qz[ins]
    gb = (abs(G[:, 0] - np.mean(xs)) < max(xs) - min(xs) + 15) & (abs(G[:, 1] - np.mean(ys)) < max(ys) - min(ys) + 15)
    gz = float(np.median(Gz[gb])) if gb.sum() > 20 else float(np.median(Gz))
    if len(q) < 15: out[key] = None; continue
    h = qz - gz; d = segd(q[:, 0], q[:, 1], g); edge = h[d < 1.2]
    out[key] = dict(ground=round(gz, 2), eave=round(float(np.median(edge)) if len(edge) > 5 else float(np.percentile(h, 20)), 2),
                    ridge=round(float(np.percentile(h, 97)), 2), median=round(float(np.median(h)), 2), n=int(len(q)),
                    addr=(t.get('addr:street', '') + ' ' + t.get('addr:housenumber', '')).strip(), levels=t.get('building:levels'), b=t['building'])
json.dump(out, open(sys.argv[3], 'w'), indent=0, ensure_ascii=False)
print(len(out), "buildings")
