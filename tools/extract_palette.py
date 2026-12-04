"""Write tools/pal.hex (the Quake 2 palette) from YOUR copy of Quake 2: baseq2/pak0.pak -> pics/colormap.pcx.
The palette belongs to id Software and is not included in this repository.
usage: python extract_palette.py C:\\Games\\Quake2\\baseq2\\pak0.pak"""
import os, struct, sys
pak = open(sys.argv[1], "rb").read()
_, ofs, ln = struct.unpack("<4sII", pak[:12])
for i in range(ln // 64):
    name, pos, size = struct.unpack("<56sII", pak[ofs + i * 64:ofs + i * 64 + 64])
    if name.split(b"\0")[0] == b"pics/colormap.pcx":
        pcx = pak[pos:pos + size]
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex"), "w").write(pcx[-768:].hex())
        print("pal.hex written"); break
else:
    sys.exit("pics/colormap.pcx not found")
