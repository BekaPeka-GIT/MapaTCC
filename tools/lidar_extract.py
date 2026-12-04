"""Cut the map area out of a Geoportal LiDAR point cloud (Potree 2.0: metadata.json + octree.bin, DEFAULT encoding).
Sheet used for Grudziadz, ul. Narutowicza 29: N-34-86-D-a-1-1-3-3 (2026), from the Geoportal LAS viewer:
  https://mapy.geoportal.gov.pl/LasViewer/84552/84552_1860118_N-34-86-D-a-1-1-3-3.las/{metadata.json,octree.bin}
usage: python lidar_extract.py <folder with metadata.json and octree.bin> [out.npz]"""
import json, os, sys
import numpy as np
d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "obszar.npz"
m = json.load(open(os.path.join(d, "metadata.json")))
dt = np.dtype([('x', '<i4'), ('y', '<i4'), ('z', '<i4'), ('i', '<u2'), ('rn', 'u1'), ('nr', 'u1'), ('c', 'u1'), ('sa', 'u1'), ('ud', 'u1'),
               ('ps', '<u2'), ('t', '<f8'), ('r', '<u2'), ('g', '<u2'), ('b', '<u2')])
a = np.fromfile(os.path.join(d, "octree.bin"), dtype=dt)
o, s = m['offset'], m['scale']
x = a['x'] * s[0] + o[0]; y = a['y'] * s[1] + o[1]; z = a['z'] * s[2] + o[2]
E0, N0, M = 483635.558, 623953.065, 130          # map centre (Narutowicza 29) in PL-1992 (EPSG:2180), half size in m
k = (abs(x - E0) < M) & (abs(y - N0) < M)
np.savez_compressed(out, x=(x[k] - E0).astype('f4'), y=(y[k] - N0).astype('f4'), z=z[k].astype('f4'), c=a['c'][k])
print(len(a), "points,", int(k.sum()), "in the map area ->", out)
