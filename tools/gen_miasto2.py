import re, random, sys
random.seed(7)
SRC = sys.argv[1] if len(sys.argv) > 1 else "komnaty.map"
DST = sys.argv[2] if len(sys.argv) > 2 else "miasto.map"

WORLD = []          # worldspawn brushes
BENTS = []          # brush entities (text)
PENTS = []          # point entities (text)

def face(p0, p1, p2, t, flags=0, value=0):
    return "( %d %d %d ) ( %d %d %d ) ( %d %d %d ) %s 0 0 0 1 1 0 %d %d\n" % (p0 + p1 + p2 + (t, flags, value))

def boxs(x1, y1, z1, x2, y2, z2, t, flags=0, value=0):
    assert x1 < x2 and y1 < y2 and z1 < z2, (x1, y1, z1, x2, y2, z2)
    L = [((x1, y1, z1), (x1, y1 + 1, z1), (x1, y1, z1 + 1)),
         ((x1, y1, z1), (x1, y1, z1 + 1), (x1 + 1, y1, z1)),
         ((x1, y1, z1), (x1 + 1, y1, z1), (x1, y1 + 1, z1)),
         ((x2, y2, z2), (x2, y2 + 1, z2), (x2 + 1, y2, z2)),
         ((x2, y2, z2), (x2 + 1, y2, z2), (x2, y2, z2 + 1)),
         ((x2, y2, z2), (x2, y2, z2 + 1), (x2, y2 + 1, z2))]
    return "{\n" + "".join(face(a, b, c, t, flags, value) for a, b, c in L) + "}\n"

def box(*a, **k):
    WORLD.append(boxs(*a, **k))

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def poly_brush(faces, verts, t):
    c = tuple(sum(v[i] for v in verts) / len(verts) for i in range(3))
    out = []
    for p0, p1, p2 in faces:
        n = cross(sub(p2, p0), sub(p1, p0))
        if dot(n, sub(c, p0)) > 0:
            p1, p2 = p2, p1
        out.append(face(p0, p1, p2, t))
    WORLD.append("{\n" + "".join(out) + "}\n")

def gable_roof(x1, y1, x2, y2, zb, rh, t, ridge_x=True):
    A, B, C, D = (x1, y1, zb), (x2, y1, zb), (x2, y2, zb), (x1, y2, zb)
    if ridge_x:
        ym = (y1 + y2) // 2
        E, F = (x1, ym, zb + rh), (x2, ym, zb + rh)
        faces = [(A, B, C), (A, B, F), (D, C, F), (A, D, E), (B, C, F)]
    else:
        xm = (x1 + x2) // 2
        E, F = (xm, y1, zb + rh), (xm, y2, zb + rh)
        faces = [(A, B, C), (A, D, F), (B, C, F), (A, B, E), (D, C, F)]
    poly_brush(faces, [A, B, C, D, E, F], t)

def bent(cls, brushes, **kv):
    BENTS.append('{\n"classname" "%s"\n' % cls + "".join('"%s" "%s"\n' % i for i in kv.items()) + "".join(brushes) + "}\n")

def e(cls, x, y, z, **kv):
    PENTS.append('{\n"classname" "%s"\n"origin" "%d %d %d"\n' % (cls, x, y, z) + "".join('"%s" "%s"\n' % i for i in kv.items()) + "}\n")

def light(x, y, z, v, color=None):
    kv = {"light": str(v)}
    if color: kv["_color"] = color
    e("light", x, y, z, **kv)

# ---------- textures ----------
M = "miasto/"
BRUK = M + "bruk"; CHODNIK = M + "chodnik"; TRAWA = M + "trawa"; KAMIEN = M + "kamien"
SKY = "e1u1/sky1"; TRIGGER = "e1u1/trigger"
LAMPA = M + "lampa"; SKOCZNIA = M + "skocznia"; WINDA = M + "winda"; SUFIT = M + "sufit"; DESKI = M + "deski"
HOUSE_WALLS = [M + "cegla", M + "cegla_ciemna", M + "tynk_bez", M + "tynk_zolty", M + "tynk_bialy", M + "tynk_rozowy", M + "drewno"]
ROOFS = [M + "dachowka", M + "dachowka_br", M + "lupek"]
POST = "e1u1/metal2_1"

# ---------- city shell ----------
CX1, CY1, CX2, CY2, CZ = -1600, -1600, 2400, 1600, 896
T = 16; E = 96
box(CX1 - E, CY1 - E, -32, CX2 + E, CY2 + E, 0, BRUK)
box(CX1 - E, CY1 - E, CZ, CX2 + E, CY2 + E, CZ + T, SKY, flags=4)
box(CX1 - E, CY1 - E, 0, CX1 - 80, CY2 + E, CZ, SKY, flags=4)
box(CX2 + 80, CY1 - E, 0, CX2 + E, CY2 + E, CZ, SKY, flags=4)
box(CX1 - 80, CY1 - E, 0, CX2 + 80, CY1 - 80, CZ, SKY, flags=4)
box(CX1 - 80, CY2 + 80, 0, CX2 + 80, CY2 + E, CZ, SKY, flags=4)
# city walls: 128 thick (64 outside the old line, 64 inside), walkway on top at WH
WH = 256; WI = 64
box(CX1 - 64, CY1 - 64, 0, CX1 + WI, CY2 + 64, WH, KAMIEN)
box(CX2 - WI, CY1 - 64, 0, CX2 + 64, CY2 + 64, WH, KAMIEN)
box(CX1 + WI, CY1 - 64, 0, CX2 - WI, CY1 + WI, WH, KAMIEN)
box(CX1 + WI, CY2 - WI, 0, CX2 - WI, CY2 + 64, WH, KAMIEN)
# outer parapet (continuous) + merlons
box(CX1 - 64, CY1 - 64, WH, CX1 - 32, CY2 + 64, WH + 40, KAMIEN)
box(CX2 + 32, CY1 - 64, WH, CX2 + 64, CY2 + 64, WH + 40, KAMIEN)
box(CX1 - 32, CY1 - 64, WH, CX2 + 32, CY1 - 32, WH + 40, KAMIEN)
box(CX1 - 32, CY2 + 32, WH, CX2 + 32, CY2 + 64, WH + 40, KAMIEN)
for x in range(CX1, CX2 - 63, 128):
    box(x, CY1 - 64, WH + 40, x + 64, CY1 - 32, WH + 88, KAMIEN)
    box(x, CY2 + 32, WH + 40, x + 64, CY2 + 64, WH + 88, KAMIEN)
for y in range(CY1, CY2 - 63, 128):
    box(CX1 - 64, y, WH + 40, CX1 - 32, y + 64, WH + 88, KAMIEN)
    box(CX2 + 32, y, WH + 40, CX2 + 64, y + 64, WH + 88, KAMIEN)
# corner towers (solid, with platform on top reached by jump pads from the walls)
TW = 192
for (tx, ty) in [(CX1 - 64, CY1 - 64), (CX2 + 64 - TW, CY1 - 64), (CX1 - 64, CY2 + 64 - TW), (CX2 + 64 - TW, CY2 + 64 - TW)]:
    box(tx, ty, 0, tx + TW, ty + TW, 384, KAMIEN)
    for (mx, my) in [(tx, ty), (tx + TW - 48, ty), (tx, ty + TW - 48), (tx + TW - 48, ty + TW - 48)]:
        box(mx, my, 384, mx + 48, my + 48, 432, KAMIEN)
    light(tx + TW // 2, ty + TW // 2, 520, 500)

# ---------- old building (komnaty) with west door, stone walls ----------
X, Y, Z = 1792, 768, 400
W = KAMIEN; FL = DESKI; CE = SUFIT; ST = KAMIEN; RL = POST
box(-T, -T, Z, X + T, Y + T, Z + T, KAMIEN)                                # roof (walkable)
box(-T, -T, 0, 0, 320, Z, W); box(-T, 448, 0, 0, Y, Z, W); box(-T, 320, 128, 0, 448, Z, W)
box(X, -T, 0, X + T, Y, Z, W); box(0, -T, 0, X, 0, Z, W); box(-T, Y, 0, X + T, Y + T, Z, W)
box(0, 0, 192, 576, Y, Z, CE)
box(592, 0, 192, 1168, Y, 224, FL)
box(576, 0, 0, 592, 320, Z, W); box(576, 448, 0, 592, Y, Z, W); box(576, 320, 128, 592, 448, Z, W)
box(1168, 0, 0, 1184, 128, Z, W); box(1168, 256, 0, 1184, 576, Z, W); box(1168, 704, 0, 1184, Y, Z, W)
box(1168, 128, 128, 1184, 256, Z, W); box(1168, 576, 0, 1184, 704, 224, W); box(1168, 576, 352, 1184, 704, Z, W)
for i in range(1, 15):
    box(1664, 64 + 32 * (i - 1), 0, 1792, 512, 16 * i, ST)
box(1184, 512, 208, 1792, Y, 224, FL)
box(1184, 512, 224, 1664, 520, 256, RL)
# roof parapet (low, leaves gaps for jumping down)
for (a, b, c, d) in [(-16, -16, 600, 0), (900, -16, 1808, 0), (-16, 768, 600, 784), (900, 768, 1808, 784)]:
    box(a, b, Z + T, c, d, Z + T + 24, KAMIEN)
# entities from komnaty.map (lights, items, monsters) without player start
src = open(SRC, encoding="ascii", errors="ignore").read()
for m in re.finditer(r'\{\s*"classname" "([^"]+)"(.*?)\}', src, re.S):
    cls, body = m.group(1), m.group(2)
    if cls in ("worldspawn", "info_player_start") or "(" in body:
        continue
    PENTS.append('{\n"classname" "%s"%s}\n' % (cls, body.rstrip() + "\n"))

# ---------- houses ----------
house_spots = []
def house(x1, y1, w, d, h, front, wall_t, roof_t):
    x2, y2, z0 = x1 + w, y1 + d, 8
    t = 16
    box(x1, y1, z0, x2, y2, z0 + 8, DESKI)
    box(x1, y1, z0 + h, x2, y2, z0 + h + 16, SUFIT)
    zt = z0 + h
    fz = z0 + 8
    def wall_x(yA, yB, xa, xb, door, window):
        a, b = (xa + xb) // 2 - 32, (xa + xb) // 2 + 32
        if door:
            box(xa, yA, z0, a, yB, zt, wall_t); box(b, yA, z0, xb, yB, zt, wall_t)
            box(a, yA, fz + 104, b, yB, zt, wall_t)
        elif window:
            box(xa, yA, z0, a, yB, zt, wall_t); box(b, yA, z0, xb, yB, zt, wall_t)
            box(a, yA, z0, b, yB, fz + 48, wall_t); box(a, yA, fz + 104, b, yB, zt, wall_t)
        else:
            box(xa, yA, z0, xb, yB, zt, wall_t)
    def wall_y(xA, xB, ya, yb, door, window):
        a, b = (ya + yb) // 2 - 32, (ya + yb) // 2 + 32
        if door:
            box(xA, ya, z0, xB, a, zt, wall_t); box(xA, b, z0, xB, yb, zt, wall_t)
            box(xA, a, fz + 104, xB, b, zt, wall_t)
        elif window:
            box(xA, ya, z0, xB, a, zt, wall_t); box(xA, b, z0, xB, yb, zt, wall_t)
            box(xA, a, z0, xB, b, fz + 48, wall_t); box(xA, a, fz + 104, xB, b, zt, wall_t)
        else:
            box(xA, ya, z0, xB, yb, zt, wall_t)
    wall_x(y1, y1 + t, x1, x2, front == 'S', front != 'S')
    wall_x(y2 - t, y2, x1, x2, front == 'N', front != 'N')
    wall_y(x1, x1 + t, y1 + t, y2 - t, front == 'W', True)
    wall_y(x2 - t, x2, y1 + t, y2 - t, front == 'E', True)
    o = 24
    gable_roof(x1 - o, y1 - o, x2 + o, y2 + o, zt + 16, max(64, min(w, d) // 3), roof_t, w >= d)
    # ceiling lamp (light-emitting surface) + point light
    cx, cy = x1 + w // 2, y1 + d // 2
    box(cx - 16, cy - 16, zt - 4, cx + 16, cy + 16, zt, LAMPA, flags=1, value=400)
    light(cx, cy, zt - 28, 300, "1 0.9 0.7")
    # simple furniture: table
    box(cx - 24, cy + 40, fz, cx + 24, cy + 72, fz + 32, DESKI) if d >= 256 else None
    house_spots.append((cx, cy - 40 if d >= 256 else cy, fz + 24))

def plot(x1, y1, x2, y2):
    box(x1, y1, 0, x2, y2, 8, TRAWA)
    sw = 48
    box(x1 - sw, y1 - sw, 0, x2 + sw, y1, 8, CHODNIK)
    box(x1 - sw, y2, 0, x2 + sw, y2 + sw, 8, CHODNIK)
    box(x1 - sw, y1, 0, x1, y2, 8, CHODNIK)
    box(x2, y1, 0, x2 + sw, y2, 8, CHODNIK)

plots = [
    (-1472, -1472, -704, -512, 'N'), (-448, -1472, 320, -512, 'N'),
    (576, -1472, 1344, -512, 'N'), (1600, -1472, 2272, -512, 'N'),
    (-1472, 1024, -704, 1472, 'S'), (-448, 1024, 320, 1472, 'S'),
    (576, 1024, 1344, 1472, 'S'), (1600, 1024, 2272, 1472, 'S'),
    (-1472, -256, -272, 768, 'E'),
]
for (x1, y1, x2, y2, front) in plots:
    plot(x1, y1, x2, y2)
    bw, bd = x2 - x1, y2 - y1
    if front in 'NS':
        slot = bw // 2
        for i in range(2):
            w = slot - 96
            d = min(bd - 96, random.choice([320, 352, 384]))
            hx = x1 + i * slot + 48
            hy = (y2 - 48 - d) if front == 'N' else (y1 + 48)
            if front == 'N' and bd > 700:
                d2 = min(320, bd - d - 192)
                if d2 >= 192:
                    house(hx, y1 + 48, w, d2, random.choice([160, 192]), 'N', random.choice(HOUSE_WALLS), random.choice(ROOFS))
            house(hx, hy, w, d, random.choice([176, 208, 240]), front, random.choice(HOUSE_WALLS), random.choice(ROOFS))
    else:
        slot = bd // 2
        for i in range(2):
            d = slot - 96
            w = min(bw - 96, 384)
            house(x2 - 48 - w, y1 + i * slot + 48, w, d, random.choice([192, 224]), front, random.choice(HOUSE_WALLS), random.choice(ROOFS))
        house(x1 + 64, y1 + 64, 256, 256, 160, 'E', random.choice(HOUSE_WALLS), random.choice(ROOFS))

# ---------- plaza with fountain ----------
fx, fy = 2096, 384
box(fx - 128, fy - 128, 0, fx + 128, fy + 128, 24, KAMIEN)
box(fx - 32, fy - 32, 24, fx + 32, fy + 32, 160, KAMIEN)
box(fx - 64, fy - 64, 160, fx + 64, fy + 64, 176, KAMIEN)
light(fx, fy, 240, 500)

# ---------- street lamps (posts with glowing heads) ----------
def lamp_post(x, y):
    box(x - 4, y - 4, 8, x + 4, y + 4, 160, POST)
    box(x - 12, y - 12, 160, x + 12, y + 12, 172, LAMPA, flags=1, value=300)
    light(x + 24, y, 150, 350, "1 0.85 0.6")
for x in range(-1344, 2300, 384):
    lamp_post(x, -488)          # south sidewalk of main south street
    lamp_post(x, 1000)          # north street sidewalk
lamp_post(-248, 100); lamp_post(-248, 650)

# general outdoor fill light
for x in range(CX1 + 256, CX2, 512):
    for y in range(CY1 + 256, CY2, 512):
        if -16 <= x <= 1808 and -16 <= y <= 784:
            light(x, y, 560, 500)          # above the building roof
        else:
            light(x, y, 700, 750)

# ---------- lifts (func_plat): start drawn at TOP position ----------
def lift(x1, y1, x2, y2, top, travel):
    bent("func_plat", [boxs(x1, y1, top - 16, x2, y2, top, WINDA)], height=str(travel), speed="200", lip="0")
    light((x1 + x2) // 2, (y1 + y2) // 2, top + 96, 400, "0.7 0.85 1")
lift(CX1 + WI, -448, CX1 + WI + 128, -320, WH, WH - 16)            # west wall
lift(CX2 - WI - 128, 840, CX2 - WI, 968, WH, WH - 16)              # east wall
lift(-640, CY1 + WI, -512, CY1 + WI + 128, WH, WH - 16)            # south wall
lift(1408, CY2 - WI - 128, 1536, CY2 - WI, WH, WH - 16)            # north wall
lift(1808, 64, 1936, 192, Z + T, Z + T - 16)                        # building roof

# ---------- jump pads (trigger_push) ----------
def jump_pad(cx, cy, cz, yaw, pitch, speed, size=96):
    h = size // 2
    box(cx - h, cy - h, cz, cx + h, cy + h, cz + 8, SKOCZNIA, flags=1, value=150)
    bent("trigger_push", [boxs(cx - h + 8, cy - h + 8, cz + 8, cx + h - 8, cy + h - 8, cz + 48, TRIGGER)],
         angles="%d %d 0" % (pitch, yaw), speed=str(speed))
    light(cx, cy, cz + 64, 300, "1 0.9 0.3")
# plaza -> building roof
jump_pad(2110, 640, 0, 180, -70, 90)
# streets -> top of the city walls
jump_pad(-576, CY2 - WI - 230, 0, 90, -75, 80)
jump_pad(448, CY1 + WI + 230, 0, 270, -75, 80)
# west back yard -> west city wall walkway
jump_pad(-1300, 300, 8, 180, -75, 80)
# wall walkways -> corner tower tops (from the walkway next to each tower)
jump_pad(CX1 + 0, CY1 + 300, WH, 270, -76, 72, 64)
jump_pad(CX2 - 0, CY2 - 300, WH, 90, -76, 72, 64)

# ---------- teleporters ----------
e("misc_teleporter", -1300, 640, 32, target="tp_roof")
e("misc_teleporter_dest", 300, 600, Z + T + 16, targetname="tp_roof", angle="0")
e("misc_teleporter", 1600, 300, Z + T + 24, target="tp_west")         # roof -> back alley
e("misc_teleporter_dest", -1300, -240, 40, targetname="tp_west", angle="270")
light(-1300, 640, 120, 300, "0.6 0.7 1"); light(1600, 300, Z + T + 100, 300, "0.6 0.7 1")

# ---------- deathmatch spawns ----------
spawns = [(-144, 384, 24, 0), (-900, -384, 24, 0), (800, -384, 24, 180), (1700, -384, 24, 90),
          (-1000, 900, 24, 0), (400, 900, 24, 180), (1600, 900, 24, 270), (2200, 0, 24, 90),
          (600, 384, Z + T + 24, 0), (288, 384, 24, 0), (880, 384, 248, 180), (1440, 384, 24, 90),
          (CX1 + 16, 0, WH + 24, 0), (CX2 - 16, 0, WH + 24, 180), (0, CY2 - 16, WH + 24, 270), (900, CY1 + 16, WH + 24, 90)]
for (x, y, z, a) in spawns:
    e("info_player_deathmatch", x, y, z, angle=str(a))
for hs in house_spots[::4]:
    e("info_player_deathmatch", hs[0], hs[1], hs[2], angle="90")
e("info_player_start", -144, 384, 24, angle="0")

# ---------- weapons, ammo, items ----------
items = [
    ("weapon_supershotgun", -500, -384, 24), ("ammo_shells", -420, -384, 24),
    ("weapon_machinegun", 1000, 900, 24), ("ammo_bullets", 1080, 900, 24),
    ("weapon_chaingun", 2200, 0, 24), ("ammo_bullets", 2200, -80, 24),
    ("weapon_grenadelauncher", -1300, -100, 24), ("ammo_grenades", -1220, -100, 24),
    ("weapon_rocketlauncher", 1200, 600, Z + T + 24), ("ammo_rockets", 1280, 600, Z + T + 24),
    ("weapon_hyperblaster", 1000, 600, 248), ("ammo_cells", 1000, 680, 248),
    ("weapon_railgun", 0, CY2 - 16, WH + 24), ("ammo_slugs", 80, CY2 - 16, WH + 24),
    ("weapon_bfg", 1500, CY1 + 16, WH + 24), ("ammo_cells", 1580, CY1 + 16, WH + 24),
    ("item_quad", 300, 384, Z + T + 24),
    ("item_health_mega", 1400, 650, 248),
    ("item_armor_body", CX1 + 16, 1000, WH + 24),
    ("item_armor_combat", CX2 - 16, -800, WH + 24),
    ("item_armor_jacket", 1950, 800, 24),
    ("item_health_large", -144, 560, 24), ("item_health_large", 2300, 600, 24),
    ("item_health", 700, -384, 24), ("item_health", -800, 900, 24), ("item_health", 1700, 900, 24),
]
for (c, x, y, z) in items:
    e(c, x, y, z)
for hs in house_spots[1::3]:
    e(random.choice(["item_armor_shard", "item_health", "ammo_shells", "ammo_bullets"]), hs[0], hs[1] + 32, hs[2])
# tower top rewards (armor shards) and a few monsters for single player
for (tx, ty) in [(CX1 + 32, CY1 + 32), (CX2 - 32, CY2 - 32)]:
    e("item_armor_shard", tx, ty, 408)
e("monster_soldier_light", 400, -384, 24, angle="90")
e("monster_soldier", -1000, 900, 24, angle="0")

world = '{\n"classname" "worldspawn"\n"message" "Miasto (DM)"\n"sky" "unit1_"\n' + "".join(WORLD) + "}\n"
with open(DST, "w", newline="\r\n") as f:
    f.write("// Miasto v2 - Quake 2 (generated)\n" + world + "".join(BENTS) + "".join(PENTS))
print(len(WORLD), "world brushes,", len(BENTS), "brush entities,", len(PENTS), "point entities,", len(house_spots), "houses")
