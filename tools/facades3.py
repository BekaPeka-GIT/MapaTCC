"""Tileable facade modules (2 window axes, 6.4 m) for every building style on the Grudziadz map.
Drawn from scratch after the user's reference photos (no photo pixels).
usage: python facades3.py styles_needed.json [palette.hex] [out_dir] [preview_dir]"""
import json, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv[:]; sys.argv = [_argv[0], _argv[2] if len(_argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")]
import facades2 as fz
sys.argv = _argv
from facades2 import F, sh

NEED = json.load(open(sys.argv[1]))
if len(sys.argv) > 3: fz.OUT = sys.argv[3]
if len(sys.argv) > 4: fz.PREV = sys.argv[4]
LV = 80

def cornice_top(f, top, col):
    f.band(top - 10, 10, sh(col, 1.12))
    for k in range(0, f.W, 6): f.d.rectangle((k, f.Y(top - 10) + 1, k + 3, f.Y(top - 10) + 4), fill=sh(col, 0.75))

def rustication(f, z0, z1, col, block=24):
    f.rect(0, 1, z0, z1, col)
    y0, y1 = int(f.Y(z1)), int(f.Y(z0))
    for i, yy in enumerate(range(y0 + 9, y1, 10)):
        f.d.line((0, yy, f.W, yy), fill=sh(col, 0.7), width=2)
        off = (i % 2) * block // 2
        for xx in range(off, f.W, block): f.d.line((xx, yy - 9, xx, yy), fill=sh(col, 0.8))

def roof_band(f, z0, top, col, dormer_wall, pointed=False):
    f.tiles(0, 1, z0, top, col, int(top))
    f.dormer(0.5, 30, z0 + 8, min(top - 4, z0 + 70), sh(col, 0.8), dormer_wall, pointed=pointed)

def floors(top, lv, attic):
    n = lv - (1 if attic else 0)          # full storeys below the attic
    return n, (lv - 1) * LV if attic else None

def paint(style, top, attic, lv):
    th = max(64, int(round(top * 0.8 / 16.0)) * 16)
    n, attic_z = floors(top, lv, attic)
    rnd = random.Random(hash((style, top)) & 0xffff)
    if style == "A":       # cream tenement: rusticated ground floor, pediments, ornamental panels
        wall = (214, 200, 176); f = F(128, th, top, wall)
        rustication(f, 0, LV, (198, 186, 162))
        for fc in (0.25, 0.75): f.window(fc, 22, 20, 66, surround=(225, 216, 196))
        f.band(LV - 4, 6, sh(wall, 1.1))
        for k in range(1, n):
            z = k * LV
            for fc in (0.25, 0.75):
                f.window(fc, 22, z + 16, z + 64, surround=(226, 216, 196))
                f.rect(fc - 0.12, fc + 0.12, z + 4, z + 12, sh(wall, 0.9))
                x0, x1, yy = f.X(fc) - 16, f.X(fc) + 16, f.Y(z + 66)
                if k % 3 == 1: f.d.polygon([(x0, yy), (x1, yy), ((x0 + x1) / 2, yy - 9)], fill=sh(wall, 1.08), outline=sh(wall, 0.6))
                elif k % 3 == 2: f.d.chord((x0, yy - 10, x1, yy + 8), 180, 360, fill=sh(wall, 1.08), outline=sh(wall, 0.6))
                else: f.d.rectangle((x0, yy - 4, x1, yy), fill=sh(wall, 1.1))
        if attic_z: roof_band(f, attic_z, top, (82, 84, 92), (220, 214, 200))
        else: cornice_top(f, top, wall)
    elif style == "C":     # pink tenement with balconies and bay windows
        wall = (224, 194, 192); f = F(128, th, top, wall)
        f.rect(0, 1, 0, LV, (232, 218, 210)); f.band(LV - 4, 6, (240, 235, 230))
        f.window(0.25, 24, 18, 64, arch=True); f.shop(0.58, 0.92, 10, 64, glass=(70, 80, 95))
        for k in range(1, n):
            z = k * LV
            for fc in (0.25, 0.75): f.window(fc, 22, z + 16, z + 64, surround=(240, 236, 232))
            f.d.ellipse((f.X(0.5) - 4, f.Y(z + 44), f.X(0.5) + 4, f.Y(z + 36)), outline=sh(wall, 0.75))
            if k % 2 == 1:
                fc = 0.75; f.rect(fc - 0.2, fc + 0.2, z + 2, z + 16, (238, 232, 226))
                for q in range(8): f.rect(fc - 0.18 + q * 0.05, fc - 0.16 + q * 0.05, z + 4, z + 14, sh(wall, 0.85))
        if attic_z: roof_band(f, attic_z, top, (150, 80, 60), (235, 230, 225))
        else: cornice_top(f, top, (236, 228, 222))
    elif style == "D":     # yellow tenement, iron balconies with flowers, arched gate
        wall = (226, 200, 120); f = F(128, th, top, wall)
        f.rect(0, 1, 0, LV, (214, 182, 104)); f.band(LV - 4, 6, sh(wall, 1.1))
        f.door(0.25, 34, 62, col=(150, 110, 70), arch=True, frame=(200, 170, 100)); f.window(0.75, 20, 18, 62, arch=True)
        for k in range(1, n):
            z = k * LV
            for fc in (0.25, 0.75): f.window(fc, 22, z + 16, z + 64, surround=(232, 210, 140))
            if k in (1, 2):
                x0, x1, yy = f.X(0.08), f.X(0.42), f.Y(z + 14)
                f.d.rectangle((x0, yy, x1, yy + 3), fill=(90, 90, 90))
                for q in range(int(x0), int(x1), 3): f.d.line((q, yy - 12, q, yy), fill=(40, 40, 40))
                f.d.line((x0, yy - 12, x1, yy - 12), fill=(30, 30, 30), width=2)
                for q in range(int(x0), int(x1), 3):
                    f.d.ellipse((q, yy - 18 + rnd.randint(0, 3), q + 4, yy - 12), fill=rnd.choice([(205, 40, 50), (230, 60, 80), (60, 140, 50)]))
        if attic_z: roof_band(f, attic_z, top, (150, 80, 60), (235, 215, 150))
        else: cornice_top(f, top, (205, 175, 110))
    elif style == "E":     # post-war block of flats
        wall = (170, 156, 138); f = F(128, th, top, wall)
        f.rect(0, 1, 0, 26, (205, 186, 118))
        for q in range(6):          # graffiti scribbles on the ground floor band
            x = rnd.randint(0, 110); y = f.Y(rnd.randint(6, 20))
            f.d.line((x, y, x + rnd.randint(8, 18), y - rnd.randint(-5, 5)), fill=rnd.choice([(40, 40, 40), (60, 60, 140), (150, 40, 40)]), width=2)
        f.window(0.25, 22, 24, 62, curtain=True); f.window(0.75, 22, 24, 62)
        for k in range(1, n):
            z = k * LV
            for fc in (0.25, 0.75): f.window(fc + rnd.uniform(-0.03, 0.03), 24, z + 20, z + 62, curtain=rnd.random() < 0.6)
        cornice_top(f, top, (150, 140, 125))
    elif style == "F":     # monumental school: pilasters, tall multi-pane windows, grooved ground floor
        wall = (122, 116, 106); f = F(128, th, top, wall)
        rustication(f, 0, min(LV, top), (110, 104, 95), block=64)
        for fc in (0.0, 0.5, 1.0): f.rect(fc - 0.05, fc + 0.05, LV, top, (134, 128, 118))
        for k in range(0, n):
            z = k * LV
            for fc in (0.25, 0.75):
                f.window(fc, 30, z + 14, z + 66, glass=(70, 80, 90))
                x0, x1 = f.X(fc) - 15, f.X(fc) + 15
                for q in (1, 2): f.d.line((x0 + q * 10, f.Y(z + 66), x0 + q * 10, f.Y(z + 14)), fill=(225, 225, 220))
                for q in (1, 2, 3): f.d.line((x0, f.Y(z + 14 + q * 13), x1, f.Y(z + 14 + q * 13)), fill=(225, 225, 220))
        cornice_top(f, top, (140, 134, 124))
    elif style == "G":     # red brick, segmental arched windows, slate roof with gable
        f = F(128, th, top, (150, 64, 46))
        f.brick(0, 1, 0, attic_z or top, (156, 66, 48), 3)
        for k in range(0, n):
            z = k * LV
            f.band(z, 3, (215, 205, 190), False)
            for fc in (0.25, 0.75):
                f.window(fc, 26, z + 14, z + 58, frame=(235, 232, 225))
                x0, x1 = f.X(fc) - 17, f.X(fc) + 17
                f.d.chord((x0, f.Y(z + 66), x1, f.Y(z + 52)), 180, 360, fill=(120, 48, 34))
        if attic_z:
            f.tiles(0, 1, attic_z, top, (95, 98, 104), 4)
            f.d.polygon([(f.X(0.2), f.Y(attic_z)), (f.X(0.8), f.Y(attic_z)), (f.X(0.5), f.Y(top) + 2)], fill=(150, 64, 46))
            f.brick(0.3, 0.7, attic_z, attic_z + 40, (156, 66, 48), 5)
            f.window(0.5, 20, attic_z + 8, attic_z + 44, frame=(235, 232, 225))
    elif style == "H":     # villa: white plaster, brick arched window surrounds, half-timbered gable, red roof
        wall = (228, 222, 208); f = F(128, th, top, wall)
        f.rect(0, 1, 0, 12, (170, 160, 145))
        for k in range(0, n):
            z = k * LV
            for fc in (0.25, 0.75):
                x0, x1 = f.X(fc) - 16, f.X(fc) + 16
                f.d.pieslice((x0 - 4, f.Y(z + 70) - 6, x1 + 4, f.Y(z + 56) + 6), 180, 360, fill=(170, 80, 50))
                f.rect(fc - 0.16, fc + 0.16, z + 14, z + 64, (170, 80, 50))
                f.window(fc, 26, z + 16, z + 62, arch=True)
        if attic_z:
            f.tiles(0, 1, attic_z, top, (175, 88, 60), 6)
            f.d.polygon([(f.X(0.12), f.Y(attic_z)), (f.X(0.88), f.Y(attic_z)), (f.X(0.5), f.Y(top) + 2)], fill=wall)
            for q in (0.3, 0.5, 0.7): f.d.line((f.X(q), f.Y(attic_z), f.X(0.5 + (q - 0.5) * 0.3), f.Y(top - 20)), fill=(110, 70, 45), width=3)
            f.d.line((f.X(0.2), f.Y(attic_z + 30), f.X(0.8), f.Y(attic_z + 30)), fill=(110, 70, 45), width=3)
            f.window(0.5, 16, attic_z + 6, attic_z + 28)
    elif style == "Gar":   # row of garages
        f = F(128, th, top, (172, 166, 156))
        for (a, b) in ((0.05, 0.47), (0.53, 0.95)):
            f.rect(a, b, 0, 64, (120, 105, 90))
            for q in range(8): f.rect(a, b, q * 8, q * 8 + 2, (95, 82, 70))
        cornice_top(f, top, (160, 155, 145))
    else:                  # "O": plain outbuilding / rear wing
        wall = (180, 170, 154); f = F(128, th, top, wall)
        f.rect(0, 1, 0, 10, sh(wall, 0.8))
        f.door(0.25, 26, 62, col=(105, 75, 55)); f.window(0.75, 20, 24, 62)
        for k in range(1, n):
            z = k * LV
            for fc in (0.25, 0.75): f.window(fc, 18, z + 22, z + 60, curtain=rnd.random() < 0.5)
        if attic_z: roof_band(f, attic_z, top, (90, 92, 98), (200, 195, 185))
        else: cornice_top(f, top, sh(wall, 0.9))
    return f

if __name__ == "__main__":
    for name, (style, top, attic, lv) in sorted(NEED.items()):
        f = paint(style, top, attic, lv)
        f.save(name.split("/")[-1])
    print("ok", len(NEED))
