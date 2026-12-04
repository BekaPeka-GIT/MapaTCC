import os, struct, subprocess, sys
from collections import defaultdict
out, inn, lamp, z = sys.argv[1:5]
env = dict(os.environ, GL_OUT=out, GL_IN=inn, GL_LAMP=lamp, GL_Z=z)
os.makedirs(r"C:\Games\Quake2\tools\kal\maps", exist_ok=True)
subprocess.run(["python", r"C:\Games\Quake2\tools\gen\gen_grudziadz.py", r"C:\Games\Quake2\tools\osm\grudziadz_osm.b64", r"C:\Games\Quake2\tools\kal\maps\t.map"], env=env, stdout=subprocess.DEVNULL)
subprocess.run([r"C:\Games\Quake2\tools\q2tool.exe", "-bsp", "-vis", "-rad", "-threads", "12", "-ambient", "6", "-subdiv", "256", "-bounce", "2",
                "-basedir", r"C:\Games\Quake2\baseq2", "-gamedir", r"C:\Games\Quake2", r"C:\Games\Quake2\tools\kal\maps\t.map"],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
d = open(r"C:\Games\Quake2\tools\kal\maps\t.bsp", "rb").read(); L = [struct.unpack("<ii", d[8 + i * 8:16 + i * 8]) for i in range(19)]
lo, ln = L[7]; to, tn = L[5]; fo, fn = L[6]; po, pn = L[1]
tex = [d[to + i * 76 + 40:to + i * 76 + 72].split(b"\0")[0].decode() for i in range(tn // 76)]
flags = [struct.unpack("<i", d[to + i * 76 + 32:to + i * 76 + 36])[0] for i in range(tn // 76)]
g = defaultdict(lambda: [0, 0, 0])
for i in range(fn // 20):
    pl, side, fe, ne, ti = struct.unpack("<HhiHh", d[fo + i * 20:fo + i * 20 + 12]); ofs = struct.unpack("<i", d[fo + i * 20 + 16:fo + i * 20 + 20])[0]
    nz = struct.unpack("<fff", d[po + pl * 20:po + pl * 20 + 12])[2] * (-1 if side else 1)
    if ofs < 0 or flags[ti] & 4: continue
    t = tex[ti].split("/")[-1]
    k = "ziemia" if (t in ("chodnik", "asfalt", "bruk", "trawa") and nz > 0.9) else "fasady" if (abs(nz) < 0.1 and ("tynk" in t or "cegla" in t or t.startswith("n"))) else "wnetrza" if t in ("deski", "sufit") else "oslony" if t in ("wrak", "beton") or t.startswith("kontener") else None
    if not k: continue
    b = d[lo + ofs:lo + ofs + 300]; g[k][0] += sum(b); g[k][1] += len(b); g[k][2] += sum(1 for x in b if x >= 250)
print(out, inn, lamp, z, "light", ln, " | ".join("%s %.0f (%.1f%%)" % (k, v[0] / v[1], 100 * v[2] / v[1]) for k, v in sorted(g.items())))
