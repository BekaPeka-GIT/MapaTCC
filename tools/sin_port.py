"""Port the Quake 2 Grudziadz map to SiN (SiN Gold).
usage: python sin_port.py <q2 textures/miasto dir> <q2 .map> <out dir>
- every .wal -> .swl (same indices, the Quake 2 palette stored as the SiN per-texture RGBA palette)
- Quake 2 face flags -> SiN keywords (+light lightvalue N, +sky, +window, +translucent translucence f)
- CONTENTS_DETAIL brushes -> one SiN "detail" entity
- Quake 2 items/weapons -> SiN equivalents"""
import os, re, struct, sys, glob, binascii
from PIL import Image

PAL = bytes.fromhex(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")).read().strip())
SRC_TEX, SRC_MAP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DETAIL, WINDOW = 134217728, 2
SURF_LIGHT, SURF_SKY, SURF_TRANS33, SURF_TRANS66 = 1, 4, 16, 32
PALCRC = 0x5132
K = float(os.environ.get("SIN_SCALE", 1.3))   # SiN player is 80 units tall (origin at the feet) vs 56 in Quake 2
Q2_FEET = 24                                   # Quake 2 player origin sits 24 units above its feet

def swl(name, w, h, mips, color, flags=0, contents=0, value=0, pal3=None):
    pal3 = pal3 or PAL
    pal = b"".join(bytes((pal3[3 * i], pal3[3 * i + 1], pal3[3 * i + 2], 0)) for i in range(256))
    crc = PALCRC if pal3 is PAL else (binascii.crc_hqx(pal, 0) & 0x7fff)
    offs, o = [], 1236
    for k in range(4):
        offs.append(o); o += (w >> k) * (h >> k)
    hdr = struct.pack("<64sII", name.encode(), w, h) + pal + struct.pack("<hh4I", crc, 0, *offs)
    hdr += struct.pack("<64s", b"") + struct.pack("<ii", flags, contents) + struct.pack("<hh", value, 0)
    # animtime, nonlit, directangle, trans_angle, directstyle, translucence, friction, restitution, trans_mag, color
    hdr += struct.pack("<ffhhfffff3f", 0.0, 0.5, 0, 0, 0.0, 0.0, 1.0, 0.0, 0.0, *color)
    assert len(hdr) == 1236, len(hdr)
    return hdr + b"".join(mips)

RESIZED = {}
def pow2(n):
    k = 1
    while k < n: k *= 2
    return k

MAX_PIX = 512 * 256             # the GL renderer drops bigger textures (GL_Upload8 buffer)
def fit(w, h):
    cands = []
    for W in {pow2(w), max(8, pow2(w) // 2)}:
        for H in {pow2(h), max(8, pow2(h) // 2)}:
            if W * H <= MAX_PIX: cands.append((-(min(W / w, 1) * min(H / h, 1)), abs(W / w - H / h), W * H, W, H))
    _, _, _, W, H = min(cands)
    return W, H

def convert_textures():
    os.makedirs(os.path.join(OUT, "textures", "miasto"), exist_ok=True)
    n = 0
    for p in sorted(glob.glob(os.path.join(SRC_TEX, "*.wal"))):
        b = open(p, "rb").read()
        name = b[:32].split(b"\0")[0].decode() or "miasto/" + os.path.basename(p)[:-4]
        w, h = struct.unpack("<II", b[32:40]); offs = struct.unpack("<4I", b[40:56])
        mips = [b[offs[k]:offs[k] + (w >> k) * (h >> k)] for k in range(4)]
        m0 = mips[0]; cnt = len(m0)
        r = sum(PAL[3 * c] for c in m0) / cnt / 255; g = sum(PAL[3 * c + 1] for c in m0) / cnt / 255; bl = sum(PAL[3 * c + 2] for c in m0) / cnt / 255
        out = os.path.join(OUT, "textures", "miasto", os.path.basename(p)[:-4] + ".swl")
        W2, H2 = fit(w, h)
        if (W2, H2) == (w, h):
            open(out, "wb").write(swl(name, w, h, mips, (r, g, bl)))
        else:                      # SiN renders only power-of-two textures: resample, own 256-colour palette
            src = Image.frombytes("P", (w, h), m0); src.putpalette(PAL); rgb = src.convert("RGB")
            big = rgb.resize((W2, H2), Image.LANCZOS)
            q = big.quantize(256, method=Image.MEDIANCUT)
            pal3 = bytes(q.getpalette()[:768]).ljust(768, b"\0")
            mips2 = [q.tobytes()] + [big.resize((W2 >> k, H2 >> k), Image.LANCZOS).quantize(palette=q, dither=Image.NONE).tobytes() for k in (1, 2, 3)]
            open(out, "wb").write(swl(name, W2, H2, mips2, (r, g, bl), pal3=pal3))
            RESIZED[name] = (W2 / w, H2 / h)
        n += 1
    # sky face texture (the sky itself is the SiN skybox drawn on +sky faces)
    idx = min(range(256), key=lambda i: (PAL[3*i]-110)**2 + (PAL[3*i+1]-150)**2 + (PAL[3*i+2]-200)**2)
    mips = [bytes([idx]) * ((64 >> k) * (64 >> k)) for k in range(4)]
    open(os.path.join(OUT, "textures", "miasto", "niebo.swl"), "wb").write(swl("miasto/niebo", 64, 64, mips, (0.45, 0.6, 0.8), flags=SURF_SKY))
    return n + 1

ENT = {"weapon_machinegun": "weapon_assaultrifle", "weapon_supershotgun": "weapon_shotgun", "weapon_chaingun": "weapon_pulserifle",
       "weapon_grenadelauncher": "weapon_magnum", "weapon_hyperblaster": "weapon_pulserifle", "weapon_railgun": "weapon_sniperrifle",
       "weapon_rocketlauncher": "weapon_rocketlauncher", "item_quad": "Health_100", "weapon_bfg": "weapon_quantumd",
       "weapon_shotgun": "weapon_magnum", "item_armor_body": "Armor_FlakPants", "item_health_mega": "Health_100",
       "ammo_bullets": "Ammo_Magnum", "ammo_shells": "Ammo_Shotgun", "ammo_cells": "Ammo_Pulse", "ammo_slugs": "Ammo_SniperRifle",
       "ammo_grenades": "Ammo_Plasma", "ammo_rockets": "Ammo_Rockets",
       "item_health": "Health_020", "item_health_large": "Health_050", "item_armor_jacket": "Armor_FlakJacket", "item_armor_shard": "Armor_RiotHelmet"}
# Quake 2 soldiers -> SiN thugs (the .def sets the actor class, weapon and health); "Lulek" enemies
MONSTERS = {"monster_soldier": ("monster_thug_shotgun", "thug_shtg.def"), "monster_soldier_light": ("monster_thug_magnum", "thug_mag.def"),
            "monster_soldier_ss": ("monster_thug_assaultrifle", "thug_ass.def")}
SOUNDTRACK = "chemmix"
TEXMAP = {"e1u1/metal2_1": "miasto/beton", "e1u1/sky1": "miasto/niebo"}
FACE = re.compile(r"^(\s*\(.*?\)\s*\(.*?\)\s*\(.*?\))\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)(?:\s+(-?\d+)\s+(-?\d+)\s+(-?\d+))?\s*$")

def face(line):
    m = FACE.match(line)
    if not m: raise ValueError(line)
    pts, tex, xo, yo, rot, xs, ys, co, fl, va = m.groups()
    if K != 1:
        pts = re.sub(r"-?\d+(?:\.\d+)?", lambda q: "%g" % round(float(q.group()) * K, 2), pts)
        xs, ys = "%g" % (float(xs) * K), "%g" % (float(ys) * K)
    co, fl, va = int(co or 0), int(fl or 0), int(va or 0)
    tex = TEXMAP.get(tex, tex)
    if tex in RESIZED:                 # keep the same placement on the wall after the resample
        kx, ky = RESIZED[tex]
        xo, yo = "%d" % round(float(xo) * kx), "%d" % round(float(yo) * ky)
        xs, ys = "%g" % (float(xs) / kx), "%g" % (float(ys) / ky)
    kw = []
    if fl & SURF_SKY or tex == "miasto/niebo": kw.append("+sky")
    if fl & SURF_LIGHT: kw.append("+light lightvalue %d" % max(1, va))
    if co & WINDOW: kw.append("+window")
    if fl & (SURF_TRANS33 | SURF_TRANS66): kw.append("+translucent translucence %.2f" % (0.67 if fl & SURF_TRANS33 else 0.33))
    return "%s %s %s %s %s %s %s%s" % (pts, tex, xo, yo, rot, xs, ys, (" " + " ".join(kw)) if kw else ""), co

def convert_map():
    lines = open(SRC_MAP, encoding="utf-8").read().splitlines()
    ents, cur, br, depth = [], None, None, 0
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("//"): continue
        if s == "{":
            depth += 1
            if depth == 1: cur = {"kv": [], "brushes": []}
            else: br = []
        elif s == "}":
            if depth == 2: cur["brushes"].append(br); br = None
            else: ents.append(cur); cur = None
            depth -= 1
        elif depth == 1:
            k, v = re.match(r'"([^"]*)"\s+"([^"]*)"', s).groups(); cur["kv"].append([k, v])
        else:
            br.append(face(s))
    out, detail, stats = [], [], {"brush": 0, "detail": 0, "ents": {}}
    for e in ents:
        kv = dict(e["kv"])
        cn = kv.get("classname")
        if cn in ENT:
            e["kv"] = [[k, ENT[cn] if k == "classname" else v] for k, v in e["kv"]]
            stats["ents"][ENT[cn]] = stats["ents"].get(ENT[cn], 0) + 1
        if cn == "worldspawn" and "soundtrack" not in kv:
            e["kv"].append(["soundtrack", SOUNDTRACK])               # background music from SinCity / biodm
        if cn in MONSTERS:
            scn, mdl = MONSTERS[cn]
            e["kv"] = [[k, scn if k == "classname" else v] for k, v in e["kv"] if k != "spawnflags"] + [["model", mdl], ["anim", "idle1"]]
            stats["ents"][scn] = stats["ents"].get(scn, 0) + 1
        if K != 1:
            nkv = []
            for k, v in e["kv"]:
                if k == "origin":
                    o = [float(t) for t in v.split()]
                    if cn.startswith("info_player") or cn in MONSTERS: o[2] = (o[2] - Q2_FEET - 4) * K + 1   # 1 above the floor like Ritual's maps (the game lifts the player 17 more)
                    else: o[2] *= K
                    v = "%g %g %g" % (o[0] * K, o[1] * K, o[2])
                elif k == "light" and cn == "light":
                    v = "%d" % round(float(v) * K)
                nkv.append([k, v])
            e["kv"] = nkv
        keep = []
        for b in e["brushes"]:
            stats["brush"] += 1
            if cn == "worldspawn" and any(co & DETAIL for _, co in b): detail.append(b); stats["detail"] += 1
            else: keep.append(b)
        e["brushes"] = keep
    if detail: ents.append({"kv": [["classname", "detail"]], "brushes": detail})
    with open(os.path.join(OUT, "maps", "grudziadz.map"), "w", newline="\r\n") as f:
        for e in ents:
            f.write("{\n")
            for k, v in e["kv"]: f.write('"%s" "%s"\n' % (k, v))
            for b in e["brushes"]:
                f.write("{\n" + "".join(t + "\n" for t, _ in b) + "}\n")
            f.write("}\n")
    return stats

os.makedirs(os.path.join(OUT, "maps"), exist_ok=True)
print("textures:", convert_textures())
print(convert_map())
