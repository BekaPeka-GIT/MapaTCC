import re, random, sys
random.seed(7)
SRC = sys.argv[1] if len(sys.argv) > 1 else "komnaty.map"
DST = sys.argv[2] if len(sys.argv) > 2 else "miasto.map"

brushes = []

def face(p0, p1, p2, t, flags=0, value=0):
    return "( %d %d %d ) ( %d %d %d ) ( %d %d %d ) %s 0 0 0 1 1 0 %d %d\n" % (p0 + p1 + p2 + (t, flags, value))

def box(x1, y1, z1, x2, y2, z2, t, flags=0, value=0):
    assert x1 < x2 and y1 < y2 and z1 < z2, (x1, y1, z1, x2, y2, z2)
    L = [((x1, y1, z1), (x1, y1 + 1, z1), (x1, y1, z1 + 1)),
         ((x1, y1, z1), (x1, y1, z1 + 1), (x1 + 1, y1, z1)),
         ((x1, y1, z1), (x1 + 1, y1, z1), (x1, y1 + 1, z1)),
         ((x2, y2, z2), (x2, y2 + 1, z2), (x2 + 1, y2, z2)),
         ((x2, y2, z2), (x2 + 1, y2, z2), (x2, y2, z2 + 1)),
         ((x2, y2, z2), (x2, y2, z2 + 1), (x2, y2 + 1, z2))]
    brushes.append("{\n" + "".join(face(a, b, c, t, flags, value) for a, b, c in L) + "}\n")

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def poly_brush(faces, verts, t):
    cx = sum(v[0] for v in verts) / len(verts); cy = sum(v[1] for v in verts) / len(verts); cz = sum(v[2] for v in verts) / len(verts)
    out = []
    for p0, p1, p2 in faces:
        n = cross(sub(p2, p0), sub(p1, p0))  # outward normal for Quake winding
        if dot(n, sub((cx, cy, cz), p0)) > 0:
            p1, p2 = p2, p1
        out.append(face(p0, p1, p2, t))
    brushes.append("{\n" + "".join(out) + "}\n")

def gable_roof(x1, y1, x2, y2, zb, rh, t, ridge_x=True):
    if ridge_x:
        ym = (y1 + y2) // 2
        A, B, C, D = (x1, y1, zb), (x2, y1, zb), (x2, y2, zb), (x1, y2, zb)
        E, F = (x1, ym, zb + rh), (x2, ym, zb + rh)
        faces = [(A, B, C), (A, B, F), (D, C, F), (A, D, E), (B, C, F)]
    else:
        xm = (x1 + x2) // 2
        A, B, C, D = (x1, y1, zb), (x2, y1, zb), (x2, y2, zb), (x1, y2, zb)
        E, F = (xm, y1, zb + rh), (xm, y2, zb + rh)
        faces = [(A, B, C), (A, D, F), (B, C, F), (A, B, E), (D, C, F)]
    poly_brush(faces, [A, B, C, D, E, F], t)

# ---------- textures ----------
STREET = "e1u1/floor3_3"; WALKWAY = "e1u1/floor3_1"; GRASS = "e1u1/grass1_7"
CITYWALL = "e1u1/rocks19_1"; SKY = "e1u1/sky1"
HOUSE_WALLS = ["e1u1/wbasic1_1", "e1u1/wswall1_1", "e1u1/metal6_1", "e1u1/grey1_3", "e1u1/c_met5_1", "e1u1/wbasic1_4"]
ROOFS = ["e1u1/wtroof4_5", "e1u1/wtroof1_5", "e1u1/wtroof4_2", "e1u1/red1_1"]
FLOOR_IN = "e1u1/florr1_2"; CEIL_IN = "e1u1/ceil1_1"; DOORFRAME = "e1u1/support1_1"

# ---------- city shell ----------
CX1, CY1, CX2, CY2, CZ = -1600, -1600, 2400, 1600, 768
T = 16
E = 96
box(CX1 - E, CY1 - E, -32, CX2 + E, CY2 + E, 0, STREET)                    # ground / street
box(CX1 - E, CY1 - E, CZ, CX2 + E, CY2 + E, CZ + T, SKY, flags=4)          # sky ceiling
box(CX1 - E, CY1 - E, 0, CX1 - 80, CY2 + E, CZ, SKY, flags=4)              # sky sides (seal)
box(CX2 + 80, CY1 - E, 0, CX2 + E, CY2 + E, CZ, SKY, flags=4)
box(CX1 - 80, CY1 - E, 0, CX2 + 80, CY1 - 80, CZ, SKY, flags=4)
box(CX1 - 80, CY2 + 80, 0, CX2 + 80, CY2 + E, CZ, SKY, flags=4)
WH = 256
box(CX1 - 64, CY1 - 64, 0, CX1, CY2 + 64, WH, CITYWALL)                     # city walls
box(CX2, CY1 - 64, 0, CX2 + 64, CY2 + 64, WH, CITYWALL)
box(CX1, CY1 - 64, 0, CX2, CY1, WH, CITYWALL)
box(CX1, CY2, 0, CX2, CY2 + 64, WH, CITYWALL)
for x in range(CX1, CX2 - 63, 128):                                         # battlements
    box(x, CY1 - 64, WH, x + 64, CY1, WH + 48, CITYWALL)
    box(x, CY2, WH, x + 64, CY2 + 64, WH + 48, CITYWALL)
for y in range(CY1, CY2 - 63, 128):
    box(CX1 - 64, y, WH, CX1, y + 64, WH + 48, CITYWALL)
    box(CX2, y, WH, CX2 + 64, y + 64, WH + 48, CITYWALL)

lights = []
ents = []

# ---------- old building (komnaty) with west door ----------
X, Y, Z = 1792, 768, 400
W = "e1u1/metal6_1"; FL = "e1u1/floor3_1"; CE = "e1u1/ceil1_1"; ST = "e1u1/metal3_5"; RL = "e1u1/metal2_1"
box(-T, -T, Z, X + T, Y + T, Z + T, CE)                                   # roof slab
box(-T, -T, 0, 0, 320, Z, W); box(-T, 448, 0, 0, Y, Z, W); box(-T, 320, 128, 0, 448, Z, W)  # west wall + door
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
# entities from komnaty.map (lights, items, monsters), without player start
src = open(SRC, encoding="ascii", errors="ignore").read()
for m in re.finditer(r'\{\s*"classname" "([^"]+)"(.*?)\}', src, re.S):
    cls, body = m.group(1), m.group(2)
    if cls in ("worldspawn", "info_player_start") or "(" in body:
        continue
    ents.append('{\n"classname" "%s"%s}\n' % (cls, body.rstrip() + "\n"))

# ---------- blocks & houses ----------
def house(x1, y1, w, d, h, front, wall_t, roof_t):
    """Hollow house on plot level z=8. front: 'S','N','E','W' = side with the door."""
    x2, y2, z0 = x1 + w, y1 + d, 8
    t = 16
    box(x1, y1, z0, x2, y2, z0 + 8, FLOOR_IN)                              # floor
    box(x1, y1, z0 + h, x2, y2, z0 + h + 16, CEIL_IN)                      # ceiling
    zt = z0 + h
    def wall_x(yA, yB, xa, xb, door, window):
        # wall running along x between xa..xb at yA..yB
        dx1, dx2 = (xa + xb) // 2 - 32, (xa + xb) // 2 + 32
        if door:
            box(xa, yA, z0, dx1, yB, zt, wall_t); box(dx2, yA, z0, xb, yB, zt, wall_t)
            box(dx1, yA, z0 + 112, dx2, yB, zt, wall_t)
        elif window:
            wx1, wx2 = (xa + xb) // 2 - 32, (xa + xb) // 2 + 32
            box(xa, yA, z0, wx1, yB, zt, wall_t); box(wx2, yA, z0, xb, yB, zt, wall_t)
            box(wx1, yA, z0, wx2, yB, z0 + 56, wall_t); box(wx1, yA, z0 + 112, wx2, yB, zt, wall_t)
        else:
            box(xa, yA, z0, xb, yB, zt, wall_t)
    def wall_y(xA, xB, ya, yb, door, window):
        dy1, dy2 = (ya + yb) // 2 - 32, (ya + yb) // 2 + 32
        if door:
            box(xA, ya, z0, xB, dy1, zt, wall_t); box(xA, dy2, z0, xB, yb, zt, wall_t)
            box(xA, dy1, z0 + 112, xB, dy2, zt, wall_t)
        elif window:
            box(xA, ya, z0, xB, dy1, zt, wall_t); box(xA, dy2, z0, xB, yb, zt, wall_t)
            box(xA, dy1, z0, xB, dy2, z0 + 56, wall_t); box(xA, dy1, z0 + 112, xB, dy2, zt, wall_t)
        else:
            box(xA, ya, z0, xB, yb, zt, wall_t)
    wall_x(y1, y1 + t, x1, x2, front == 'S', front != 'S')
    wall_x(y2 - t, y2, x1, x2, front == 'N', front != 'N')
    wall_y(x1, x1 + t, y1 + t, y2 - t, front == 'W', True)
    wall_y(x2 - t, x2, y1 + t, y2 - t, front == 'E', True)
    # gable roof with overhang
    o = 24
    ridge_x = w >= d
    gable_roof(x1 - o, y1 - o, x2 + o, y2 + o, zt + 16, max(64, min(w, d) // 3), roof_t, ridge_x)
    # interior light
    lights.append((x1 + w // 2, y1 + d // 2, zt - 24, 350))
    return (x1, y1, x2, y2)

def plot(x1, y1, x2, y2):
    box(x1, y1, 0, x2, y2, 8, GRASS)

plots = [
    # south row (doors face north toward main street)
    (-1472, -1472, -704, -512, 'N'), (-448, -1472, 320, -512, 'N'),
    (576, -1472, 1344, -512, 'N'), (1600, -1472, 2272, -512, 'N'),
    # north row (doors face south)
    (-1472, 1024, -704, 1472, 'S'), (-448, 1024, 320, 1472, 'S'),
    (576, 1024, 1344, 1472, 'S'), (1600, 1024, 2272, 1472, 'S'),
    # middle west block (doors face east toward the big building)
    (-1472, -256, -272, 768, 'E'),
]
for (x1, y1, x2, y2, front) in plots:
    plot(x1, y1, x2, y2)
    bw, bd = x2 - x1, y2 - y1
    if front in 'NS':
        n = 2
        slot = bw // n
        for i in range(n):
            w = slot - 96
            d = min(bd - 96, random.choice([320, 352, 384]))
            hx = x1 + i * slot + 48
            hy = (y2 - 48 - d) if front == 'N' else (y1 + 48)
            if front == 'N' and bd > 700:     # deep south plots: second row of houses behind
                d2 = min(320, bd - d - 192)
                if d2 >= 192:
                    house(hx, y1 + 48, w, d2, random.choice([160, 192]), 'N',
                          random.choice(HOUSE_WALLS), random.choice(ROOFS))
            house(hx, hy, w, d, random.choice([176, 208, 240]), front,
                  random.choice(HOUSE_WALLS), random.choice(ROOFS))
    else:
        n = 2
        slot = bd // n
        for i in range(n):
            d = slot - 96
            w = min(bw - 96, 384)
            hx = x2 - 48 - w
            hy = y1 + i * slot + 48
            house(hx, hy, w, d, random.choice([192, 224]), front,
                  random.choice(HOUSE_WALLS), random.choice(ROOFS))
        # small shed in the back yard
        house(x1 + 64, y1 + 64, 256, 256, 160, 'E', random.choice(HOUSE_WALLS), random.choice(ROOFS))

# fountain / monument on the east plaza
fx, fy = 2096, 384
box(fx - 128, fy - 128, 0, fx + 128, fy + 128, 24, "e1u1/grey1_3")
box(fx - 32, fy - 32, 24, fx + 32, fy + 32, 160, "e1u1/support1_1")
box(fx - 64, fy - 64, 160, fx + 64, fy + 64, 176, "e1u1/grey1_3")

# ---------- outdoor lights (street lamps) ----------
for x in range(CX1 + 256, CX2, 512):
    for y in range(CY1 + 256, CY2, 512):
        lights.append((x, y, 600, 900))
for x in range(-1344, 2400, 384):                 # main street lamps
    lights.append((x, -384, 200, 500))
    lights.append((x, 900, 200, 500))
lights.append((-144, 384, 200, 500)); lights.append((2096, 384, 260, 600))

def inside_solid(p):
    # skip lights that land inside the old building's solid ceiling block
    x, y, z = p
    return 0 <= x <= 576 and 0 <= y <= 768 and 192 <= z <= 400 or (-16 <= x <= 1808 and -16 <= y <= 784 and z >= 400)

ent_txt = []
for (x, y, z, v) in lights:
    if (-16 <= x <= 1808 and -16 <= y <= 784):  # don't put street lights into the old building
        continue
    ent_txt.append('{\n"classname" "light"\n"origin" "%d %d %d"\n"light" "%d"\n}\n' % (x, y, z, v))

def e(cls, x, y, z, **kv):
    ent_txt.append('{\n"classname" "%s"\n"origin" "%d %d %d"\n' % (cls, x, y, z) + "".join('"%s" "%s"\n' % i for i in kv.items()) + "}\n")

e("info_player_start", -144, 384, 24, angle="0")
e("weapon_shotgun", -144, 200, 24)
e("item_health", -144, 560, 24)
e("ammo_shells", 2096, 150, 24)
e("item_armor_jacket", 2096, 620, 24)
e("monster_soldier_light", 400, -384, 24, angle="90")
e("monster_soldier_light", 1500, 900, 24, angle="270")
e("monster_soldier", 2200, -384, 24, angle="180")
e("monster_soldier", -1000, 900, 24, angle="0")

world = '{\n"classname" "worldspawn"\n"message" "Miasto"\n"sky" "unit1_"\n' + "".join(brushes) + "}\n"
with open(DST, "w", newline="\r\n") as f:
    f.write("// Miasto - Quake 2 (generated)\n" + world + "".join(ents) + "".join(ent_txt))
print(len(brushes), "brushes,", len(ents) + len(ent_txt), "entities")
