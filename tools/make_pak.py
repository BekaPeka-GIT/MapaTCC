"""Pack textures/miasto/*.wal into a Quake 2 pak (put it in baseq2 as pak1.pak or pak2.pak).
usage: python make_pak.py ../textures/miasto pak1.pak"""
import glob, os, struct, sys
fs = sorted(glob.glob(os.path.join(sys.argv[1], "*.wal"))); data = b""; ents = []; off = 12
for p in fs:
    b = open(p, "rb").read(); ents.append(("textures/miasto/" + os.path.basename(p), off, len(b))); data += b; off += len(b)
d = b"".join(struct.pack("<56sII", n.encode(), o, l) for n, o, l in ents)
open(sys.argv[2], "wb").write(struct.pack("<4sII", b"PACK", off, len(d)) + data + d)
print(len(fs), "textures ->", sys.argv[2])
