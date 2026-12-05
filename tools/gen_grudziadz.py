"""OpenStreetMap -> Quake 2 .map converter (Grudziadz, Narutowicza 29). Pure Python."""
import json, math, random, sys, base64, zlib, os

SRC = sys.argv[1] if len(sys.argv) > 1 else "data.json"
DST = sys.argv[2] if len(sys.argv) > 2 else "grudziadz.map"
random.seed(29)

if SRC.endswith(".b64"):
    DATA = json.loads(zlib.decompress(base64.b64decode(open(SRC).read().strip())))
else:
    DATA = json.load(open(SRC, encoding="utf-8"))

AERIAL = json.load(open(os.environ.get("GL_AERIAL", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "aerial.json")))) \
    if os.path.exists(os.environ.get("GL_AERIAL", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "aerial.json"))) else {"roofs": {}, "trees": []}
_LP = os.environ.get("GL_LIDAR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "lidar_h.json"))
LIDAR = json.load(open(_LP, encoding="utf-8")) if os.path.exists(_LP) else {}
# the gateway building south of ul. Narutowicza: raise it to its eastern neighbour (16 m, flat roof) so the neighbour's
# thin north-west corner does not stick out above it as a "fin"
if "-13.1,-35.1" in LIDAR: LIDAR["-13.1,-35.1"].update(eave=16.0, ridge=16.0)
U = 25.0                 # units per metre (real 32 -> streets ~22% tighter for gameplay)
HALF = 100.0             # map half size in metres (200 x 200 m)
LIM = HALF * U           # 3840 units
LEVEL = 80               # one storey (scaled with the map)
WALL = 10                # wall thickness
DOOR_W, DOOR_H = 52, 72
DETAIL = 134217728
# light calibration (can be overridden for test compiles: GL_OUT, GL_IN, GL_LAMP, GL_Z)
LOUT = int(os.environ.get("GL_OUT", 920)); LIN = int(os.environ.get("GL_IN", 520))
LLAMP = int(os.environ.get("GL_LAMP", 700)); LZ = int(os.environ.get("GL_Z", 480))

M = "miasto/"
T = dict(bruk=M + "bruk", chodnik=M + "chodnik", trawa=M + "trawa", kamien=M + "kamien", sufit=M + "sufit",
         deski=M + "deski", lampa=M + "lampa", asfalt=M + "asfalt", liscie=M + "liscie", kora=M + "kora",
         lupek=M + "lupek", dach=M + "dachowka", szyba=M + "szyba", papa=M + "papa", papa_jasna=M + "papa_jasna",
         dachowka=M + "dachowka", dachowka_br=M + "dachowka_br", sky="e1u1/sky1")
PASSAGES = {"29": (0.519, 49, 77), "27": (0.531, 49, 77)}   # gate passages through the building to the courtyard: (fraction, width, height)
EXTRA_DOORS = {}   # extra entrances on the street facade (fraction of facade width from the left)
# ground-floor layout taken from the ~1910 photo of nr 29 (bakery): (fraction from left, width, bottom z, top z, kind)
OPENINGS = {"31": [(0.14, 75, 12, 70, "glass"), (0.37, 40, 0, 70, "plain"), (0.53, 48, 0, 74, "gate"),
                   (0.685, 21, 22, 66, "glass"), (0.83, 25, 22, 66, "glass"), (0.92, 25, 22, 66, "glass")],
            "33": [(0.13, 92, 8, 62, "glass"), (0.40, 21, 22, 64, "glass"), (0.575, 48, 0, 72, "gate"),
                   (0.685, 20, 22, 62, "glass"), (0.76, 20, 22, 62, "glass"), (0.84, 20, 22, 62, "glass"), (0.92, 20, 22, 62, "glass")],
            "35": [(0.15, 24, 22, 66, "glass"), (0.29, 24, 22, 66, "glass"), (0.50, 49, 8, 70, "glass"),
                   (0.72, 24, 22, 66, "glass"), (0.91, 44, 0, 70, "plain")],
            "27": [(0.531, 49, 0, 77, "gate")],                                  # gate in the middle (n27 texture)
            "29": [(0.113, 39, 22, 73, "glass"), (0.227, 40, 0, 70, "door"), (0.372, 37, 22, 73, "glass"),
                   (0.519, 49, 0, 77, "gate"), (0.660, 40, 0, 70, "door"), (0.856, 69, 20, 73, "glass")]}   # today's ground floor of nr 29
PHOTOS = {"29": ("miasto/n29", 512, 368), "27": ("miasto/n27", 512, 368), "31": ("miasto/n31", 512, 416), "33": ("miasto/n33", 512, 416),
          # several walls per house: extra entries (texture, w, h, outward direction in degrees, wall length in metres)
          "35": [("miasto/n35s", 320, 384, None, None), ("miasto/n35r", 128, 320, -66, 6.8), ("miasto/n35e", 256, 416, 17, 10.1)]}
# ---- facade styles (modules drawn after reference photos; tiled along every wall) ----
N_ = "Gabriela Narutowicza"; H_ = "Generała Józefa Hallera"; C_ = "Stefana Czarnieckiego"; HO_ = "Alfonsa Hoffmanna"
STYLE_BY_ADDR = {
    (N_, "19"): "A", (N_, "21"): "A", (N_, "23"): "A", (N_, "25"): "A", (N_, "27"): "A", (N_, "29"): "A",
    (N_, "31"): "O", (N_, "33"): "O", (N_, "35"): "O",
    (N_, "16"): "C", (N_, "22"): "C", (N_, "18"): "D", (N_, "20"): "D", (N_, "24"): "E",
    (H_, "26"): "G", (H_, "30"): "G", (H_, "27"): "H", (H_, "28"): "O", (H_, "31"): "F", (H_, "32"): "F",
    (C_, "3"): "F", (C_, "2B/2C"): "E", (C_, "4"): "E", (C_, "6"): "E", (C_, "6A"): "E", (HO_, "6B"): "E",
}
DEFAULT_LV = {"A": (4, False), "C": (4, False), "D": (4, False), "E": (4, False), "F": (4, False), "G": (2, True), "H": (2, True)}
MOD_UNITS, MOD_PX = 160.0, 128          # one facade module = 2 window axes = 6.4 m
STYLE_NEEDED = {}                        # texture name -> (style, top, attic)
CUR = {"top": 0, "poly": None, "th": 0}

def style_of(t, area_m2):
    k = (t.get("addr:street"), t.get("addr:housenumber"))
    if k in STYLE_BY_ADDR: return STYLE_BY_ADDR[k]
    b = t.get("building")
    if b in ("garage", "garages"): return "Gar"
    if b == "school": return "F"
    if b in ("outbuilding", "shed") or area_m2 < 60: return "O"
    if area_m2 > 250: return "E"
    return "O"

def tex_h(top):
    return max(64, int(round(top * 0.8 / 16.0)) * 16)

def style_align(a, b, tex):
    """texture alignment for tiled facade modules; inner faces of walls get plain plaster"""
    if not tex.startswith(M + "f_"): return None
    on_outline = False
    for i_ in range(len(CUR["poly"])):
        c0, c1 = CUR["poly"][i_], CUR["poly"][(i_ + 1) % len(CUR["poly"])]
        ex, ey = c1[0] - c0[0], c1[1] - c0[1]; LL = math.hypot(ex, ey)
        if LL < 1: continue
        if all(abs((q[0] - c0[0]) * ey - (q[1] - c0[1]) * ex) / LL < 2.5 for q in (a, b)):
            on_outline = True; break
    if not on_outline:
        return (M + "tynk_bialy", 1, 1, 0, 0)
    xs = MOD_UNITS / MOD_PX; th = CUR["th"]; ys = CUR["top"] / th
    if abs(b[0] - a[0]) >= abs(b[1] - a[1]): xo = int(round(-min(a[0], b[0]) / xs)) % MOD_PX
    else: xo = int(round(-min(a[1], b[1]) / xs)) % MOD_PX
    return (tex, xs, ys, xo, th)

FACADES = [M + "tynk_bez", M + "tynk_zolty", M + "tynk_bialy", M + "tynk_rozowy", M + "cegla", M + "cegla_ciemna"]

WORLD, PENTS = [], []
# texture scale 2 on large flat surfaces -> 4x fewer lightmap samples (Q2 lighting data limit is 2 MB)
SCALE = {"papa": 2, "papa_jasna": 2, "chodnik": 2, "asfalt": 2, "trawa": 2, "bruk": 2, "deski": 2, "kamien": 2, "lupek": 2, "dachowka": 2, "sufit": 2, "liscie": 2}

# ------------------------------------------------------------------ geometry helpers
def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))

def clean(poly, eps=0.5):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    # drop collinear
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cr) < 1e-6 * (1 + abs(b[0]) + abs(b[1])) or abs(cr) < 4.0:
                out.pop(i); changed = True; break
    return out

def ccw(poly):
    return poly if area2(poly) > 0 else poly[::-1]

def clip_square(poly, L):
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            cur, prev = pts[i], pts[i - 1]
            ci, pi = inside(cur), inside(prev)
            if ci:
                if not pi: out.append(inter(prev, cur))
                out.append(cur)
            elif pi:
                out.append(inter(prev, cur))
        return out
    def ix(v):
        return lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]))
    def iy(v):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)
    p = poly
    for inside, inter in [(lambda q: q[0] >= -L, ix(-L)), (lambda q: q[0] <= L, ix(L)),
                          (lambda q: q[1] >= -L, iy(-L)), (lambda q: q[1] <= L, iy(L))]:
        if not p: return []
        p = clip(p, inside, inter)
    return p

def point_in(poly, x, y):
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

def is_convex(poly):
    n = len(poly)
    if n < 3: return False
    s = 0
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if cr < 0: return False
        if cr > 0: s += 1
    return s >= 3

def triangulate(poly):
    """ear clipping, poly CCW"""
    idx = list(range(len(poly))); tris = []
    def inside_tri(p, a, b, c):
        def s(p1, p2, p3): return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
        d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
        return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        found = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if cr <= 0: continue
            if any(inside_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)): continue
            tris.append([i0, i1, i2]); idx.pop(k); found = True; break
        if not found: break
    if len(idx) == 3: tris.append(idx[:])
    return tris

def convex_parts(poly):
    """Hertel-Mehlhorn: merge ear-clipped triangles into convex pieces (index lists)."""
    parts = triangulate(poly)
    merged = True
    while merged:
        merged = False
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                a, b = parts[i], parts[j]
                # shared edge (u,v) in a == (v,u) in b
                for ia in range(len(a)):
                    u, v = a[ia], a[(ia + 1) % len(a)]
                    for ib in range(len(b)):
                        if b[ib] == v and b[(ib + 1) % len(b)] == u:
                            new = a[:ia + 1] + [b[(ib + 2 + k) % len(b)] for k in range(len(b) - 2)] + a[ia + 1:]
                            if is_convex([poly[k] for k in new]):
                                parts[i] = new; parts.pop(j); merged = True
                            break
                    if merged: break
                if merged: break
            if merged: break
    return [[poly[k] for k in p] for p in parts]

# ------------------------------------------------------------------ brush writers
def fmt(p): return "( %d %d %d )" % p

OVERRIDES = []   # photo facades: (ax, ay, bx, by, out_nx, out_ny, tex, xscale, yscale, xoff, yoff)
def prism(poly2d, z1, z2, side_t, top_t=None, bot_t=None, contents=DETAIL, flags=0, value=0, top_flags=None, top_value=None):
    """convex 2D polygon (any orientation) -> brush text. returns None if degenerate"""
    pts = [(int(round(x)), int(round(y))) for x, y in poly2d]
    pts = clean(pts, 0.1)
    if len(pts) < 3: return None
    pts = ccw(pts)
    if not is_convex(pts) or abs(area2(pts)) < 64 or z2 - z1 < 1: return None
    top_t = top_t or side_t; bot_t = bot_t or side_t
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); cz = (z1 + z2) / 2
    faces = []
    def add(p0, p1, p2, t, fl=flags, va=value, align=None):
        n = cross(sub(p2, p0), sub(p1, p0))
        if dot(n, sub((cx, cy, cz), p0)) > 0: p1, p2 = p2, p1
        if align:
            faces.append("%s %s %s %s %d %d 0 %g %g %d %d %d\n" % (fmt(p0), fmt(p1), fmt(p2), align[0], align[3], align[4], align[1], align[2], contents, fl, va))
            return
        sc = SCALE.get(t.split("/")[-1], 1)
        faces.append("%s %s %s %s 0 0 0 %g %g %d %d %d\n" % (fmt(p0), fmt(p1), fmt(p2), t, sc, sc, contents, fl, va))
    def photo(a, b):
        ex, ey = b[0] - a[0], b[1] - a[1]; L = math.hypot(ex, ey)
        if L < 1: return None
        nx, ny = ey / L, -ex / L
        if (cx - a[0]) * nx + (cy - a[1]) * ny > 0: nx, ny = -nx, -ny      # outward
        for (ax, ay, bx, by, ox, oy, tex, xs, ys, xo, yo) in OVERRIDES:
            if nx * ox + ny * oy < 0.97: continue
            dx, dy = bx - ax, by - ay; LL = math.hypot(dx, dy)
            ok = True
            for q in (a, b):
                if abs((q[0] - ax) * dy - (q[1] - ay) * dx) / LL > 3: ok = False
                tt = ((q[0] - ax) * dx + (q[1] - ay) * dy) / (LL * LL)
                if tt < -0.05 or tt > 1.05: ok = False
            if ok: return (tex, xs, ys, xo, yo)
        return None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        add((a[0], a[1], z1), (b[0], b[1], z1), (a[0], a[1], z2), side_t,
            align=(photo(a, b) if OVERRIDES else None) or (style_align(a, b, side_t) if CUR["poly"] else None))
    p0, p1, p2 = pts[0], pts[1], pts[2]
    add((p0[0], p0[1], z2), (p1[0], p1[1], z2), (p2[0], p2[1], z2), top_t,
        flags if top_flags is None else top_flags, value if top_value is None else top_value)
    add((p0[0], p0[1], z1), (p1[0], p1[1], z1), (p2[0], p2[1], z1), bot_t)
    return "{\n" + "".join(faces) + "}\n"

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def W(br):
    if br: WORLD.append(br)
    return br is not None

def boxp(x1, y1, z1, x2, y2, z2, t, **kw):
    return W(prism([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], z1, z2, t, **kw))

def solid_poly(poly, z1, z2, side_t, top_t=None, bot_t=None, **kw):
    n = 0
    for part in convex_parts(poly):
        n += W(prism(part, z1, z2, side_t, top_t, bot_t, **kw))
    return n

def segment(a, b, halfw, z1, z2, t, ext=None, **kw):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 1: return False
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    e = halfw if ext is None else ext
    ax, ay = a[0] - ux * e, a[1] - uy * e; bx, by = b[0] + ux * e, b[1] + uy * e
    return W(prism([(ax + nx * halfw, ay + ny * halfw), (ax - nx * halfw, ay - ny * halfw),
                    (bx - nx * halfw, by - ny * halfw), (bx + nx * halfw, by + ny * halfw)], z1, z2, t, **kw))

def gable(q, z0, tex, rh=None):
    """gable roof over a convex quad (ridge along the longer pair of edges)"""
    A, B, C, D = [(int(round(x)), int(round(y))) for x, y in ccw(q)]
    if math.dist(A, B) + math.dist(C, D) < math.dist(B, C) + math.dist(D, A):
        A, B, C, D = B, C, D, A
    short = min(math.dist(B, C), math.dist(D, A))
    if short < 40: return                          # sliver part of an outline jog: a gable there would stick out like a fin
    rh = int(max(24, min(short * 0.35, 3.0 * U))) if rh is None else int(max(16, min(rh, short * 0.8)))
    E = (int(round((D[0] + A[0]) / 2)), int(round((D[1] + A[1]) / 2)), z0 + rh)
    F = (int(round((B[0] + C[0]) / 2)), int(round((B[1] + C[1]) / 2)), z0 + rh)
    A3, B3, C3, D3 = [(p_[0], p_[1], z0) for p_ in (A, B, C, D)]
    verts = [A3, B3, C3, D3, E, F]
    cx_ = sum(v[0] for v in verts) / 6; cy_ = sum(v[1] for v in verts) / 6; cz_ = sum(v[2] for v in verts) / 6
    out = []
    for (p0, p1, p2) in [(A3, B3, C3), (A3, B3, F), (C3, D3, E), (B3, C3, F), (D3, A3, E)]:
        n = cross(sub(p2, p0), sub(p1, p0))
        if dot(n, sub((cx_, cy_, cz_), p0)) > 0: p1, p2 = p2, p1
        sc = SCALE.get(tex.split("/")[-1], 1)
        out.append("%s %s %s %s 0 0 0 %g %g %d 0 0\n" % (fmt(p0), fmt(p1), fmt(p2), tex, sc, sc, DETAIL))
    WORLD.append("{\n" + "".join(out) + "}\n")

def ent(cls, x, y, z, **kv):
    PENTS.append('{\n"classname" "%s"\n"origin" "%d %d %d"\n' % (cls, x, y, z) + "".join('"%s" "%s"\n' % i for i in kv.items()) + "}\n")

def light(x, y, z, v, color=None):
    kv = {"light": str(v)}
    if color: kv["_color"] = color
    ent("light", x, y, z, **kv)

def clip_line(pts, L):
    """clip polyline to square -> list of polylines"""
    out, cur = [], []
    def inside(p): return -L <= p[0] <= L and -L <= p[1] <= L
    def cut(p, q):
        # Liang-Barsky
        t0, t1 = 0.0, 1.0; dx, dy = q[0] - p[0], q[1] - p[1]
        for pp, qq in ((-dx, p[0] + L), (dx, L - p[0]), (-dy, p[1] + L), (dy, L - p[1])):
            if pp == 0:
                if qq < 0: return None
            else:
                r = qq / pp
                if pp < 0: t0 = max(t0, r)
                else: t1 = min(t1, r)
        if t0 > t1: return None
        return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)
    for i in range(len(pts) - 1):
        c = cut(pts[i], pts[i + 1])
        if not c:
            if cur: out.append(cur); cur = []
            continue
        a, b = c
        if not cur: cur = [a]
        cur.append(b)
        if not inside(pts[i + 1]) or b != pts[i + 1]:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [l for l in out if len(l) >= 2]

# ------------------------------------------------------------------ data in game units
def G(g): return [(x * U, y * U) for x, y in g]

# the computer club was a converted garage: merge three garage boxes behind the rear wings of nr 31/33
CLUB_GARAGES = []   # (the club turned out to be the small building at the end of the nr 29 courtyard; garages stay garages)
def _cen(g): return (sum(q[0] for q in g[:-1]) / (len(g) - 1), sum(q[1] for q in g[:-1]) / (len(g) - 1))
_club = [e for e in DATA if "building" in e["t"] and "g" in e and any(math.dist(_cen(e["g"]), c) < 0.6 for c in CLUB_GARAGES)]
if CLUB_GARAGES and len(_club) == len(CLUB_GARAGES):
    pts_ = sorted(set(tuple(q) for e in _club for q in e["g"]))
    def _cr(o, a_, b_): return (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])
    lo, hi = [], []
    for q in pts_:
        while len(lo) >= 2 and _cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(pts_):
        while len(hi) >= 2 and _cr(hi[-2], hi[-1], q) <= 0: hi.pop()
        hi.append(q)
    hull = lo[:-1] + hi[:-1]
    changed_ = True
    while changed_ and len(hull) > 4:           # drop nearly collinear corners left by the separate boxes
        changed_ = False
        for k_ in range(len(hull)):
            A_, B_, C_ = hull[k_ - 1], hull[k_], hull[(k_ + 1) % len(hull)]
            if abs(_cr(A_, B_, C_)) / (math.dist(A_, B_) * math.dist(B_, C_)) < 0.12:
                hull.pop(k_); changed_ = True; break
    DATA = [e for e in DATA if e not in _club[1:]]
    _club[0]["g"] = [list(q) for q in hull] + [list(hull[0])]
    _club[0]["t"] = {"building": "garage", "name": "Klub Komputerowy TCC"}

CLUB_RECT = ((-7.5, 38.0), (-5.5, 30.9), 5.44)    # entrance wall north end, south end (m), room depth (m)
for e in DATA:
    if "building" in e["t"] and "g" in e and math.dist(_cen(e["g"]), (-3.8, 35.06)) < 1.2:
        (ax_, ay_), (bx_, by_), dep_ = CLUB_RECT
        l_ = math.dist((ax_, ay_), (bx_, by_)); ix_, iy_ = -(by_ - ay_) / l_, (bx_ - ax_) / l_
        e["g"] = [[ax_, ay_], [bx_, by_], [bx_ + ix_ * dep_, by_ + iy_ * dep_], [ax_ + ix_ * dep_, ay_ + iy_ * dep_], [ax_, ay_]]
        e["t"] = dict(e["t"], name="Klub Komputerowy TCC")
        # neighbours north of the club stop at its straightened north wall
        ux_, uy_ = (bx_ - ax_) / l_, (by_ - ay_) / l_
        for e2 in DATA:
            if e2 is e or "building" not in e2["t"] or "g" not in e2: continue
            g2 = e2["g"][:-1]
            us = [(q[0] - ax_) * ux_ + (q[1] - ay_) * uy_ for q in g2]
            vs = [(q[0] - ax_) * ix_ + (q[1] - ay_) * iy_ for q in g2]
            if not (min(us) < 0 < max(us) and min(vs) < dep_ and max(vs) > 0): continue
            if sum(us) / len(us) > 0: continue
            out_ = []
            for k_ in range(len(g2)):
                P_, Q_ = g2[k_ - 1], g2[k_]; fp, fq = us[k_ - 1], us[k_]
                if fq <= 0:
                    if fp > 0: t_ = fp / (fp - fq); out_.append([P_[0] + (Q_[0] - P_[0]) * t_, P_[1] + (Q_[1] - P_[1]) * t_])
                    out_.append(list(Q_))
                elif fp <= 0:
                    t_ = fp / (fp - fq); out_.append([P_[0] + (Q_[0] - P_[0]) * t_, P_[1] + (Q_[1] - P_[1]) * t_])
            if len(out_) >= 3: e2["g"] = out_ + [out_[0]]

buildings, roads, greens, barriers, trees, parkings = [], [], [], [], [], []
for e in DATA:
    t = e["t"]
    if "p" in e:
        if t.get("natural") == "tree":
            x, y = e["p"][0]; trees.append((x * U, y * U))
        continue

    g = e.get("g")
    if not g: continue
    g = G(g)
    if "building" in t:
        t = dict(t); t["_key"] = "%.1f,%.1f" % tuple(e["g"][0])
        buildings.append((t, g))
    elif "highway" in t:
        roads.append((t, g))
    elif t.get("landuse") == "grass" or t.get("leisure") == "park":
        greens.append(g)
    elif t.get("amenity") == "parking":
        parkings.append(g)
    elif "barrier" in t:
        barriers.append((t, g))

# ------------------------------------------------------------------ city shell (structural, seals the map)
SZ = 1088
E = 64
WORLD.append(prism([(-LIM - E, -LIM - E), (LIM + E, -LIM - E), (LIM + E, LIM + E), (-LIM - E, LIM + E)], -32, 0, T["chodnik"], contents=0))
WORLD.append(prism([(-LIM - E, -LIM - E), (LIM + E, -LIM - E), (LIM + E, LIM + E), (-LIM - E, LIM + E)], SZ, SZ + 16, T["sky"], contents=0, flags=4))
for (x1, y1, x2, y2) in [(-LIM - E, -LIM - E, -LIM, LIM + E), (LIM, -LIM - E, LIM + E, LIM + E),
                         (-LIM, -LIM - E, LIM, -LIM), (-LIM, LIM, LIM, LIM + E)]:
    WORLD.append(prism([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], 0, SZ, T["sky"], contents=0, flags=4))
# low boundary wall at the edge of the map (so the city does not just end in the sky)
for (x1, y1, x2, y2) in [(-LIM, -LIM, -LIM + 32, LIM), (LIM - 32, -LIM, LIM, LIM), (-LIM + 32, -LIM, LIM - 32, -LIM + 32), (-LIM + 32, LIM - 32, LIM - 32, LIM)]:
    boxp(x1, y1, 0, x2, y2, 160, T["kamien"])

# ------------------------------------------------------------------ ground: greens, parking, roads
for g in greens:
    p = clip_square(ccw(clean(g)), LIM - 32)
    p = clean(p) if p else p
    if p and len(p) >= 3 and abs(area2(p)) > 2000:
        solid_poly(ccw(p), 0, 2, T["trawa"])
for g in parkings:
    p = clip_square(ccw(clean(g)), LIM - 32)
    p = clean(p) if p else p
    if p and len(p) >= 3:
        solid_poly(ccw(p), 0, 3, T["asfalt"])

RW = {"secondary": 9.0, "secondary_link": 6.0, "tertiary": 8.0, "residential": 6.0, "service": 4.0,
      "footway": 2.2, "path": 1.8, "steps": 2.5, "pedestrian": 4.0, "cycleway": 2.0}
road_lines = []
for t, g in roads:
    hw = t["highway"]
    w = RW.get(hw, 2.0) * U / 2
    if hw in ("footway", "path", "steps", "cycleway", "pedestrian"):
        tex, z2 = T["bruk"], 3
    else:
        tex, z2 = T["asfalt"], 4
        try: w = max(w, float(t.get("width", 0)) * U / 2)
        except ValueError: pass
    for line in clip_line(g, LIM - 40):
        for a, b in zip(line, line[1:]):
            segment(a, b, w, 0, z2, tex)
        if tex == T["asfalt"]:
            road_lines.append((hw, line, w))

# ------------------------------------------------------------------ buildings
def levels_of(t, poly):
    lv = t.get("building:levels")
    try:
        if lv: return max(1, int(float(lv)))
    except ValueError: pass
    a = abs(area2(poly)) / 2 / (U * U)     # m^2
    b = t.get("building")
    if b in ("garage", "garages", "shed", "outbuilding", "roof", "kiosk"): return 1
    if a < 30: return 1
    if a < 90: return 2
    return 3

def dist_seg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / L2))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)

def near_road(px, py):
    best = 1e9
    for hw, line, w in road_lines:
        for a, b in zip(line, line[1:]):
            best = min(best, dist_seg(px, py, a, b) - w)
    return best

polys = []
for t, g in buildings:
    p = clean(G([]) or g)
    if len(p) < 3: continue
    p = ccw(p)
    p = clip_square(p, LIM - 40)
    if not p: continue
    p = clean(p)
    if len(p) < 3 or abs(area2(p)) / 2 < 8 * U * U: continue
    polys.append((t, ccw(p)))

def inside_any(x, y, skip=None):
    for i, (t, p) in enumerate(polys):
        if i != skip and point_in(p, x, y): return True
    return False

def interior_point(p):
    cx = sum(q[0] for q in p) / len(p); cy = sum(q[1] for q in p) / len(p)
    if point_in(p, cx, cy): return cx, cy
    best, bp = -1, None
    for tri in convex_parts(p):
        tx = sum(q[0] for q in tri) / len(tri); ty = sum(q[1] for q in tri) / len(tri)
        a = abs(area2(tri))
        if a > best and point_in(p, tx, ty): best, bp = a, (tx, ty)
    return bp

# ---- spiral staircases up to the flat roofs ----
SHAFT = 64                 # half size of the stair shaft (128 x 128 units)
FLAT_PITCH_M = 2.5         # shallower roofs become walkable flat terraces where a staircase comes out
STAIR_STEPS_REV = 10       # 36 degrees per step
def clip_half(poly, a, b, c):
    """keep the part of a convex polygon with a*x + b*y <= c"""
    out = []
    for i in range(len(poly)):
        P, Q = poly[i - 1], poly[i]
        fp, fq = a * P[0] + b * P[1] - c, a * Q[0] + b * Q[1] - c
        if fq <= 0:
            if fp > 0: t = fp / (fp - fq); out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
            out.append(Q)
        elif fp <= 0:
            t = fp / (fp - fq); out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out

def find_shaft(p, avoid):
    n_ = len(p); xs_ = [q[0] for q in p]; ys_ = [q[1] for q in p]
    best_ = None
    for cx in range(int(min(xs_)) // 16 * 16, int(max(xs_)) + 16, 16):
        for cy in range(int(min(ys_)) // 16 * 16, int(max(ys_)) + 16, 16):
            ring = [(cx + dx, cy + dy) for dx in (-SHAFT - WALL, 0, SHAFT + WALL) for dy in (-SHAFT - WALL, 0, SHAFT + WALL)]
            if not all(point_in(p, x_, y_) for x_, y_ in ring): continue
            if min(dist_seg(x_, y_, p[i_], p[(i_ + 1) % n_]) for x_, y_ in ring for i_ in range(n_)) < WALL + 2: continue
            if any(math.hypot(cx - ax, cy - ay) < SHAFT * 1.42 + ar for ax, ay, ar in avoid): continue
            sc = sum(math.hypot(cx - ax, cy - ay) for ax, ay, ar in avoid[:1])   # near the lamp/centre, clear of door and passage
            if best_ is None or sc < best_[0]: best_ = (sc, cx, cy)
    return best_[1:] if best_ else None

def solid_poly_holed(poly, z1, z2, side_t, top_t, bot_t, hole):
    x0, y0, x1, y1 = hole
    for part in convex_parts(poly):
        mid = clip_half(clip_half(part, -1, 0, -x0), 1, 0, x1)
        for piece in (clip_half(part, 1, 0, x0), clip_half(part, -1, 0, -x1), clip_half(mid, 0, 1, y0), clip_half(mid, 0, -1, -y1)):
            if len(piece) >= 3 and abs(area2(piece)) > 40: W(prism(piece, z1, z2, side_t, top_t, bot_t))

def spiral_stairs(cx, cy, z0, z1):
    boxp(cx - 12, cy - 12, z0, cx + 12, cy + 12, z1 + 8, M + "beton")
    nst = max(1, int(math.ceil((z1 - z0) / 13.0)))      # 13 units: still climbable after the 1.3x SiN scale (step limit 18)
    sq = [(cx - SHAFT, cy - SHAFT), (cx + SHAFT, cy - SHAFT), (cx + SHAFT, cy + SHAFT), (cx - SHAFT, cy + SHAFT)]
    for k in range(1, nst + 1):
        h = z0 + int(round((z1 - z0) * k / nst))
        a0 = math.radians(k * 360.0 / STAIR_STEPS_REV); a1 = math.radians((k + 1) * 360.0 / STAIR_STEPS_REV)
        wedge = sq
        for a_, sgn in ((a0, 1), (a1, -1)):          # between the two rays
            nx_, ny_ = -math.sin(a_) * sgn, math.cos(a_) * sgn
            wedge = clip_half(wedge, -nx_, -ny_, -(nx_ * cx + ny_ * cy))
        am = (a0 + a1) / 2
        wedge = clip_half(wedge, -math.cos(am), -math.sin(am), -(math.cos(am) * cx + math.sin(am) * cy + 12))
        if len(wedge) >= 3: W(prism(wedge, h - 16, h, M + "beton", top_t=M + "deski"))
    for zz in range(z0 + 120, z1, 200):
        light(cx + 50, cy + 50, zz, int(LIN * 0.6), "1 0.9 0.7")

roof_spots = []
# ---- doors and passages placed by hand on the planning drawings (metres). An opening is cut in every building
#      whose wall runs through the point, so a passage through a shared wall opens both walls.
SHOP_SPAWN_AT = ("29", 0.227)   # "Delikatesy u Teresy": the left door of nr 29 seen from the street; every spawn is in front of it
SHOP_DOOR = []
# extra interior walls with a door, across the building through a point (metres); square to the building's long axis
PARTITIONS = [((-11.8, 24.0), "7/8 C-D (nr 29)", "west")]   # door: "middle", "east" or "west" end of the wall

def partition_wall(p, c_m, side="middle"):
    cx, cy = c_m[0] * U, c_m[1] * U
    n = len(p)
    e = max(range(n), key=lambda i: math.dist(p[i], p[(i + 1) % n]))
    L_ = math.dist(p[e], p[(e + 1) % n]); ax = ((p[(e + 1) % n][0] - p[e][0]) / L_, (p[(e + 1) % n][1] - p[e][1]) / L_)
    bx = (-ax[1], ax[0])
    ts = []
    for i in range(n):                                   # where the line c + bx*t crosses the outline
        a, b = p[i], p[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]; den = bx[0] * dy - bx[1] * dx
        if abs(den) < 1e-9: continue
        t = ((a[0] - cx) * dy - (a[1] - cy) * dx) / den
        s_ = ((a[0] - cx) * bx[1] - (a[1] - cy) * bx[0]) / den
        if 0 <= s_ <= 1: ts.append(t)
    t0, t1 = max(t for t in ts if t < 0), min(t for t in ts if t > 0)
    o = (cx, cy)
    tex = M + "tynk_bialy"
    dc = 0
    if side in ("east", "west"):                         # door next to the east / west end, clear of the outer wall
        east_is_t1 = bx[0] > 0
        near_t1 = east_is_t1 == (side == "east")
        dc = t1 - WALL - DOOR_W / 2 - 6 if near_t1 else t0 + WALL + DOOR_W / 2 + 6
    frame_box(o, ax, bx, -4, 4, t0, dc - DOOR_W / 2, 0, LEVEL, tex)
    frame_box(o, ax, bx, -4, 4, dc + DOOR_W / 2, t1, 0, LEVEL, tex)
    frame_box(o, ax, bx, -4, 4, dc - DOOR_W / 2, dc + DOOR_W / 2, DOOR_H, LEVEL, tex)
    for sg in (-1, 1):                                   # a lamp on each side of the new wall
        light(cx + ax[0] * sg * 60, cy + ax[1] * sg * 60, LEVEL - 20, int(LIN * 0.7), "1 0.92 0.75")

# small buildings turned into a walk-through gateway (Bart's edit in QuArK, 2026-12-05): building south of ul. Narutowicza
GATE_BUILDINGS = {"-13.1,-35.1"}
CUSTOM_DOORS = [
    # (x, y, width, height, label)
    (None, None, 52, DOOR_H, "12H"),            # 29A entrance (computed below from the 29A layout)
    (None, None, 46, DOOR_H, "16H"),            # 29A, the boss's office
    (-5.81, 13.0, 52, DOOR_H, "16G"),           # bakery entrance from the courtyard
    (-9.7, 15.15, 52, DOOR_H, "15E"),           # bakery <-> long rear building of nr 29
    (-8.0, 9.38, 52, DOOR_H, "18E/F"),          # bakery <-> back room behind nr 29
    (-7.0, 4.30, 52, DOOR_H, "20/21F"),         # back room <-> shop in nr 29
    (-12.64, 18.0, 52, DOOR_H, "13/14C"),       # nr 29 rear building <-> nr 27
]
# 29A (rear wing): east wall shared with 31A runs A -> B, west wall W0 -> W1; partitions square to the 31A wall
A29, B29, W0_29, W1_29 = (5.3, 12.1), (1.1, 27.5), (0.1, 10.8), (-5.5, 30.9)
OFF29 = dict(boss=5.0, acc=3.4, corr=6.0, acc_door=0.78, boss_door=0.60)   # boss_door: 14/15J
def _29a_frame():
    L_ = math.dist(A29, B29); ux_, uy_ = (B29[0] - A29[0]) / L_, (B29[1] - A29[1]) / L_
    nx_, ny_ = -uy_, ux_
    if nx_ > 0: nx_, ny_ = -nx_, -ny_                   # towards the west wall
    return ux_, uy_, nx_, ny_
def _29a_cut(t_):
    ux_, uy_, nx_, ny_ = _29a_frame()
    p_ = (A29[0] + ux_ * t_, A29[1] + uy_ * t_); dx_, dy_ = W1_29[0] - W0_29[0], W1_29[1] - W0_29[1]
    den = nx_ * dy_ - ny_ * dx_; s_ = ((W0_29[0] - p_[0]) * dy_ - (W0_29[1] - p_[1]) * dx_) / den
    return p_, (p_[0] + nx_ * s_, p_[1] + ny_ * s_)
_c1 = _29a_cut(OFF29["boss"]); _c2 = _29a_cut(OFF29["boss"] + OFF29["acc"]); _c3 = _29a_cut(OFF29["boss"] + OFF29["acc"] + OFF29["corr"])
_lerp = lambda a_, b_, f_: (a_[0] + (b_[0] - a_[0]) * f_, a_[1] + (b_[1] - a_[1]) * f_)
CUSTOM_DOORS[0] = _lerp(_c2[1], _c3[1], 0.25) + (52, DOOR_H, "12H")
CUSTOM_DOORS[1] = _lerp(W0_29, _c1[1], 0.5) + (46, DOOR_H, "16H")
REPLACE_DOORS = [(0.14, 22.72), (-8.78, 12.52)]       # 29A and the bakery: only the doors above (17K goes)
def near_c(p, c_m, r_m=1.6):
    cx_ = sum(q[0] for q in p) / len(p); cy_ = sum(q[1] for q in p) / len(p)
    return math.hypot(cx_ - c_m[0] * U, cy_ - c_m[1] * U) < r_m * U
def custom_ops(a, b, L):
    """openings from CUSTOM_DOORS that lie on the wall a->b (units)"""
    out = []
    for (xm, ym, w_, h_, lab_) in CUSTOM_DOORS:
        px_, py_ = xm * U, ym * U
        ux_, uy_ = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        s_ = (px_ - a[0]) * ux_ + (py_ - a[1]) * uy_
        dperp = abs((px_ - a[0]) * uy_ - (py_ - a[1]) * ux_)
        if dperp < 0.7 * U and -0.5 * U < s_ < L + 0.5 * U:
            s_ = min(max(s_, w_ / 2 + WALL + 2), L - w_ / 2 - WALL - 2)
            out.append((s_, w_, 0, h_, "plain"))
    return out
# the computer club at the end of the courtyard behind nr 29 (small building, centre ~(-3.8, 35.1) m)
# the club: small building at the end of the nr 29 courtyard, just north of the rear wing 29A (user's aerial photo);
# entrance in its west wall from the courtyard, towards the south end of that wall
CLUB_C, CLUB_YARD = (-3.8 * U, 35.1 * U), (-9.5 * U, 31.0 * U)
CLUB_DOOR_F = 0.805         # door position along the entrance wall, from its north end (field A7 of the plan)
CUR_TOP = [0]
def is_club(p):
    cx = sum(q[0] for q in p) / len(p); cy = sum(q[1] for q in p) / len(p)
    return math.hypot(cx - CLUB_C[0], cy - CLUB_C[1]) < 1.5 * U

def club_interior(p, ei):
    a, b = p[ei], p[(ei + 1) % len(p)]
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    ix, iy = -uy, ux                                  # into the room
    depth = max((q[0] - a[0]) * ix + (q[1] - a[1]) * iy for q in p)
    def P(u, v): return (a[0] + ux * u + ix * v, a[1] + uy * u + iy * v)
    def LB(u0, u1, v0, v1, z0, z1, tex, **kw):
        q = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        if all(point_in(p, x_, y_) for x_, y_ in q): return W(prism(q, z0, z1, tex, **kw))
        return False
    wood, dark, scr = M + "drewno", M + "papa", M + "monitor"
    # interior of the (straightened, rectangular) room: u = along the entrance wall north->south, v = into the room
    U0, U1, V0, V1 = WALL, L - WALL, WALL, depth - WALL
    Vf, Ur = depth, L
    # ---- layout from the approved plan v4 (game units, 25 = 1 m) ----
    STATIONS = [((U0, U0 + 24, 11, 41), "N", 0), ((U0, U0 + 24, 63, 93), "N", 0), ((U0, U0 + 24, 96, V1), "N", 0),
                ((56, 86, V1 - 24, V1), "E", 0), ((92, 120, V1 - 24, V1), "E", 0),
                ((66, 84, V0, 31), "S", 1), ((66, 84, 32, 53), "S", 1)]          # the two smaller ones stand at the fence
    FENCE_U, FENCE_V1 = 84, 42
    PILLAR = (77, 91, 42, 54)
    BAR = dict(u0=125, v0=75, depth=12, r=14)
    n_st = 0
    for (du0, du1, dv0, dv1), side, small in STATIONS:
        if not LB(du0, du1, dv0, dv1, 22, 26, wood): continue                      # desk top
        n_st += 1
        c = 5 if small else 6; vc, uc = (dv0 + dv1) / 2, (du0 + du1) / 2
        if side == "N":
            LB(du0, du0 + 2, dv0 + 2, dv1 - 2, 4, 22, wood)                        # panel at the wall
            LB(du0 + 2, du0 + 6, dv0 + 5, dv1 - 5, 26, 42, dark)                  # monitor
            LB(du0 + 6, du0 + 9, dv0 + 6, dv1 - 6, 28, 41, scr, flags=1, value=60)
            LB(du0 + 12, du0 + 18, dv0 + 8, dv1 - 8, 26, 28, dark)                # keyboard
            ch = (du1 + 6, du1 + 6 + 2 * c, vc - c, vc + c); back = (ch[1], ch[1] + 3, ch[2], ch[3])
        elif side == "S":
            LB(du1 - 2, du1, dv0 + 2, dv1 - 2, 4, 22, wood)
            LB(du1 - 6, du1 - 2, dv0 + 4, dv1 - 4, 26, 40, dark)
            LB(du1 - 9, du1 - 6, dv0 + 5, dv1 - 5, 28, 39, scr, flags=1, value=50)
            LB(du1 - 15, du1 - 10, dv0 + 6, dv1 - 6, 26, 28, dark)
            ch = (du0 - 2 - 2 * c, du0 - 2, vc - c, vc + c); back = (ch[0] - 3, ch[0], ch[2], ch[3])
        else:   # east wall
            LB(du0 + 2, du1 - 2, dv1 - 2, dv1, 4, 22, wood)
            LB(du0 + 5, du1 - 5, dv1 - 6, dv1 - 2, 26, 42, dark)
            LB(du0 + 6, du1 - 6, dv1 - 9, dv1 - 6, 28, 41, scr, flags=1, value=60)
            LB(du0 + 8, du1 - 8, dv1 - 18, dv1 - 12, 26, 28, dark)
            ch = (uc - c, uc + c, dv0 - 2 - 2 * c, dv0 - 2); back = (ch[0], ch[1], ch[2] - 3, ch[2])
        cu, cv = (ch[0] + ch[1]) / 2, (ch[2] + ch[3]) / 2
        LB(cu - 1, cu + 1, cv - 1, cv + 1, 4, 14 if not small else 12, dark)                     # chair post
        LB(*ch, 14 if not small else 12, 17 if not small else 15, M + "kontener_n")            # seat
        LB(*back, 17 if not small else 15, 34 if not small else 30, M + "kontener_n")          # backrest
    # fence (railing) from the west wall to the pillar, and the pillar
    for vv in range(int(V0), int(FENCE_V1), 11):
        LB(FENCE_U - 1, FENCE_U + 1, vv, vv + 2, 4, 30, wood)                      # posts
    LB(FENCE_U - 1, FENCE_U + 1, V0, FENCE_V1, 28, 31, wood)                       # top rail
    LB(FENCE_U - 1, FENCE_U + 1, V0, FENCE_V1, 14, 16, wood)                       # middle rail
    LB(PILLAR[0], PILLAR[1], PILLAR[2], PILLAR[3], 4, LEVEL, M + "beton")
    # bar: counter along the top of row 6 to the east wall, quarter-round end in the D6 corner, way in at D7
    bu0, bv0, bdp, br = BAR["u0"], BAR["v0"], BAR["depth"], BAR["r"]
    LB(bu0, bu0 + bdp, bv0 + br, V1, 4, 38, wood)
    LB(bu0 - 2, bu0 + bdp + 1, bv0 + br, V1, 38, 41, M + "deski")
    ac = (bu0 + br, bv0 + br)
    def AP(r_, t_): return P(ac[0] + r_ * math.cos(t_), ac[1] + r_ * math.sin(t_))
    for k in range(4):                                  # quarter ring from the west point to the north point
        t0 = math.pi + (math.pi / 2) * k / 4; t1 = math.pi + (math.pi / 2) * (k + 1) / 4
        seg = [AP(br, t0), AP(br, t1), AP(br - bdp, t1), AP(br - bdp, t0)]
        if all(point_in(p, x_, y_) for x_, y_ in seg):
            W(prism(seg, 4, 38, wood))
            W(prism([AP(br + 2, t0), AP(br + 2, t1), AP(max(1, br - bdp - 1), t1), AP(max(1, br - bdp - 1), t0)], 38, 41, M + "deski"))
    LB(bu0 + 3, bu0 + bdp - 3, V1 - 28, V1 - 16, 41, 47, dark)                    # till
    LB(bu0 + bdp + 4, U1, V1 - 6, V1, 46, 48, wood)                               # shelves: east wall
    LB(U1 - 6, U1, bv0 + bdp + 16, V1 - 6, 46, 48, wood)                          #          south wall
    cols = [M + "kontener_c", M + "kontener_z", M + "szyba", M + "kontener_n"]
    k = 0
    for uu in range(int(bu0 + bdp + 8), int(U1 - 6), 8):
        LB(uu, uu + 3, V1 - 5, V1 - 2, 48, 58 if k % 3 else 54, cols[k % 4]); k += 1
    for vv in range(int(bv0 + bdp + 20), int(V1 - 8), 8):
        LB(U1 - 5, U1 - 2, vv, vv + 3, 48, 58 if k % 3 else 54, cols[k % 4]); k += 1
    # "TCC WINS" painted diagonally on the inside of the east wall (F1-F5), above the monitors
    nu0, nu1, nz0 = U0 + 2, 123, 47
    nz1 = nz0 + (nu1 - nu0) / 4.0                       # texture is 256 x 64 (4:1)
    na, nb = P(nu0, V1 - 2), P(nu1, V1 - 2)
    oxn, oyn = uy, -ux                                    # the painted face looks west, into the room
    if abs(oyn) >= abs(oxn):
        x0, x1 = sorted((na[0], nb[0]))
        if oyn > 0: x0, x1 = x1, x0
        xs = (x1 - x0) / 256.0; xo = int(round(-x0 / xs))
    else:
        y0, y1 = sorted((na[1], nb[1]))
        if oxn < 0: y0, y1 = y1, y0
        xs = (y1 - y0) / 256.0; xo = int(round(-y0 / xs))
    ys = (nz1 - nz0) / 64.0
    OVERRIDES[:] = [(na[0], na[1], nb[0], nb[1], oxn, oyn, M + "napis_tcc", xs, ys, xo, int(round(nz1 / ys)) % 64)]
    LB(nu0, nu1, V1 - 2, V1, nz0, nz1, M + "tynk_bialy")
    OVERRIDES.clear()
    cx_, cy_ = P(55, 70); light(cx_, cy_, 66, int(LIN * 0.8), "0.6 0.8 1")
    bx_, by_ = P(152, 100); light(bx_, by_, 66, int(LIN * 0.7), "1 0.85 0.6")
    # sign above the entrance, outside
    dc = CLUB_DOOR_F * L                                  # sign centred over the door
    sw = min(128, L - 2 * WALL - 8, 4 * (CUR_TOP[0] - 78)); dc = min(max(dc, WALL + 4 + sw / 2), L - WALL - 4 - sw / 2)
    u0 = dc - sw / 2; u1 = dc + sw / 2
    ox, oy = uy, -ux
    sa, sb = P(u0, -3), P(u1, -3)                         # the sign's front face (3 units in front of the wall)
    if abs(oy) >= abs(ox):
        x0, x1 = sorted((sa[0], sb[0]))
        if oy > 0: x0, x1 = x1, x0
        xs = (x1 - x0) / 256.0; xo = int(round(-x0 / xs))
    else:
        y0, y1 = sorted((sa[1], sb[1]))
        if ox < 0: y0, y1 = y1, y0
        xs = (y1 - y0) / 256.0; xo = int(round(-y0 / xs))
    zb, zt = DOOR_H + 2, DOOR_H + 2 + sw / 4
    ys = (zt - zb) / 64.0
    OVERRIDES[:] = [(sa[0], sa[1], sb[0], sb[1], ox, oy, M + "szyld_tcc", xs, ys, xo, int(round(zt / ys)) % 64)]
    W(prism([P(u0, -3), P(u1, -3), P(u1, 0), P(u0, 0)], zb, zt, M + "szyld_tcc"))
    OVERRIDES.clear()
    print("klub komputerowy: %d stanowisk, sala %.0f x %.0f" % (n_st, L, depth))

# ---------- custom interiors: 29A (corridor + stairs + offices) and the bakery ----------
def solid_poly_holed_poly(poly, z1, z2, side_t, top_t, bot_t, hole):
    """mass with a convex hole (any orientation): part minus hole = pieces outside each hole edge"""
    hole = ccw(hole)
    for part in convex_parts(poly):
        rem = part
        for k_ in range(len(hole)):
            a_, b_ = hole[k_], hole[(k_ + 1) % len(hole)]
            ex_, ey_ = b_[0] - a_[0], b_[1] - a_[1]
            # inside of a CCW hole edge: cross(e, q - a) >= 0  <=>  ey*x - ex*y <= ey*ax - ex*ay
            ca, cb, cc = ey_, -ex_, ey_ * a_[0] - ex_ * a_[1]
            outside = clip_half(rem, -ca, -cb, -cc)
            if len(outside) >= 3 and abs(area2(outside)) > 40: W(prism(outside, z1, z2, side_t, top_t, bot_t))
            rem = clip_half(rem, ca, cb, cc)
            if len(rem) < 3: break

def spiral_stairs_rot(c, half, ax, z0, z1):
    """spiral staircase in a square shaft rotated with the building (ax = unit vector along the building)"""
    bx_, by_ = -ax[1], ax[0]
    sq = [(c[0] + ax[0] * su * half + bx_ * sv * half, c[1] + ax[1] * su * half + by_ * sv * half) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    pil = [(c[0] + ax[0] * su * 6 + bx_ * sv * 6, c[1] + ax[1] * su * 6 + by_ * sv * 6) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    W(prism(pil, z0, z1 + 8, M + "beton"))
    nst = max(1, int(math.ceil((z1 - z0) / 13.0)))
    for k in range(1, nst + 1):
        h = z0 + int(round((z1 - z0) * k / nst))
        a0 = math.radians(k * 360.0 / STAIR_STEPS_REV); a1 = math.radians((k + 1) * 360.0 / STAIR_STEPS_REV)
        wedge = sq
        for a_, sgn in ((a0, 1), (a1, -1)):
            nx_, ny_ = -math.sin(a_) * sgn, math.cos(a_) * sgn
            wedge = clip_half(wedge, -nx_, -ny_, -(nx_ * c[0] + ny_ * c[1]))
        am = (a0 + a1) / 2
        wedge = clip_half(wedge, -math.cos(am), -math.sin(am), -(math.cos(am) * c[0] + math.sin(am) * c[1] + 6))
        if len(wedge) >= 3: W(prism(wedge, h - 16, h, M + "beton", top_t=M + "deski"))
    for zz in range(z0 + 110, z1, 180):
        light(c[0] + ax[0] * 30, c[1] + ax[1] * 30, zz, int(LIN * 0.6), "1 0.9 0.7")

def frame_box(origin, ax, bx, u0, u1, v0, v1, z0, z1, tex, **kw):
    q = [(origin[0] + ax[0] * u + bx[0] * v, origin[1] + ax[1] * u + bx[1] * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    return W(prism(q, z0, z1, tex, **kw))

def desk_set(o, ax, bx, u, v, big=False):
    """desk against the wall at v (wall side = smaller v), chair in front, monitor on the desk"""
    dw, dd = (60, 30) if big else (46, 24)
    frame_box(o, ax, bx, u - dw / 2, u + dw / 2, v, v + dd, 22, 26, M + "drewno")
    frame_box(o, ax, bx, u - dw / 2, u + dw / 2, v, v + 3, 4, 22, M + "drewno")
    frame_box(o, ax, bx, u - 10, u + 10, v + 3, v + 7, 26, 42, M + "papa")
    frame_box(o, ax, bx, u - 9, u + 9, v + 7, v + 9, 28, 41, M + "monitor", flags=1, value=60)
    frame_box(o, ax, bx, u - 7, u + 7, v + 12, v + 18, 26, 28, M + "papa")
    frame_box(o, ax, bx, u - 1, u + 1, v + dd + 11, v + dd + 13, 4, 14, M + "papa")
    frame_box(o, ax, bx, u - 6, u + 6, v + dd + 6, v + dd + 18, 14, 17, M + "kontener_n")
    frame_box(o, ax, bx, u - 6, u + 6, v + dd + 18, v + dd + 21, 17, 34, M + "kontener_n")

def armchair(o, ax, bx, u, v, face):
    """armchair 22x22 centred at (u, v); face = +1 back at larger v (faces -v), -1 back at smaller v"""
    t_ = M + "kontener_c"
    frame_box(o, ax, bx, u - 11, u + 11, v - 11, v + 11, 4, 14, t_)                     # seat
    bv = (v + 7, v + 11) if face > 0 else (v - 11, v - 7)
    frame_box(o, ax, bx, u - 11, u + 11, bv[0], bv[1], 14, 32, t_)                       # back rest
    for su in (-1, 1):
        frame_box(o, ax, bx, u + su * 11 - (4 if su > 0 else 0), u + su * 11 + (0 if su > 0 else 4), v - 11, v + 11, 14, 21, t_)   # arms

def boss_office(o, ax, bx):
    """boss's office: no computer; desk facing the room, her chair behind it, two armchairs for visitors"""
    u0, u1, v0, v1 = 22, 82, 38, 62
    frame_box(o, ax, bx, u0, u1, v0, v1, 23, 27, M + "drewno")                            # desk top
    frame_box(o, ax, bx, u0, u1, v1 - 4, v1, 4, 23, M + "drewno")                         # front panel (visitors' side)
    frame_box(o, ax, bx, u0, u0 + 4, v0, v1, 4, 23, M + "drewno")
    frame_box(o, ax, bx, u1 - 4, u1, v0, v1, 4, 23, M + "drewno")
    for k in range(3): frame_box(o, ax, bx, u0 + 10 + k * 3, u0 + 30 + k * 3, v0 + 8, v0 + 22, 27 + k, 28 + k, M + "papa_jasna")   # papers
    armchair(o, ax, bx, 52, WALL + 12, -1)                                                  # her chair, between wall and desk
    armchair(o, ax, bx, 38, v1 + 22, +1); armchair(o, ax, bx, 66, v1 + 22, +1)             # visitors, facing the desk

def interior_29a(p, top):
    ux_, uy_, nx_, ny_ = _29a_frame(); ax = (ux_, uy_); bx = (nx_, ny_)
    A = (A29[0] * U, A29[1] * U)
    width = lambda t_: math.dist(*[(q[0] * U, q[1] * U) for q in _29a_cut(t_)])
    tb, ta, tc = OFF29["boss"] * U, (OFF29["boss"] + OFF29["acc"]) * U, (OFF29["boss"] + OFF29["acc"] + OFF29["corr"]) * U
    # partitions (8 thick, square to the 31A wall); the accountant's door near the entrance
    for t_, door_f in ((tb, OFF29["boss_door"]), (ta, OFF29["acc_door"]), (tc, None)):
        w_ = width(t_ / U)
        if door_f is None:
            frame_box(A, ax, bx, t_ - 4, t_ + 4, 0, w_, 4, LEVEL, M + "tynk_bialy")
        else:
            dc = door_f * w_; dw = 50
            frame_box(A, ax, bx, t_ - 4, t_ + 4, 0, dc - dw / 2, 4, LEVEL, M + "tynk_bialy")
            frame_box(A, ax, bx, t_ - 4, t_ + 4, dc + dw / 2, w_, 4, LEVEL, M + "tynk_bialy")
            frame_box(A, ax, bx, t_ - 4, t_ + 4, dc - dw / 2, dc + dw / 2, DOOR_H, LEVEL, M + "tynk_bialy")
    # boss's office (big desk at the 31A wall, filing cabinet), accountant (smaller desk + cabinet)
    boss_office(A, ax, bx)
    frame_box(A, ax, bx, WALL + 4, WALL + 34, width(1.0) - WALL - 20, width(1.0) - WALL, 4, 64, M + "drewno")
    desk_set(A, ax, bx, (tb + ta) / 2 - 8, WALL)
    frame_box(A, ax, bx, ta - 30, ta - 6, WALL, WALL + 18, 4, 60, M + "drewno")
    for (tm, col) in ((tb * 0.5, "1 0.95 0.85"), ((tb + ta) / 2, "1 0.95 0.85"), ((ta + tc) / 2, "1 0.9 0.7")):
        c_ = (A[0] + ax[0] * tm + bx[0] * width(tm / U) / 2, A[1] + ax[1] * tm + bx[1] * width(tm / U) / 2)
        light(c_[0], c_[1], LEVEL - 16, int(LIN * 0.8), col)
    # spiral stairs in the corridor, against its north wall
    half = min(52, width(tc / U) / 2 - WALL - 2)
    cu = tc - 4 - half - 2; cv = width(cu / U) / 2
    c = (A[0] + ax[0] * cu + bx[0] * cv, A[1] + ax[1] * cu + bx[1] * cv)
    spiral_stairs_rot(c, half, ax, 4, top)
    return c, half, ax

def interior_bakery(p, top):
    # east wall (courtyard) from S=(-5.1,10.1) to N=(-6.5,15.8); v = into the bakery (west)
    S_, N_ = (-5.1 * U, 10.1 * U), (-6.5 * U, 15.8 * U)
    L_ = math.dist(S_, N_); ax = ((N_[0] - S_[0]) / L_, (N_[1] - S_[1]) / L_); bx = (-ax[1], ax[0])
    if bx[0] > 0: bx = (-bx[0], -bx[1])
    o = S_
    def B(u0, u1, v0, v1, z0, z1, tex, **kw):
        q = [(o[0] + ax[0] * u + bx[0] * v, o[1] + ax[1] * u + bx[1] * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        if all(point_in(p, x_, y_) for x_, y_ in q): return W(prism(q, z0, z1, tex, **kw))
        return False
    # counter (lada) facing the entrance, bread on it, shelves with bread at the back wall, oven in the corner
    B(40, 92, 56, 66, 4, 34, M + "drewno"); B(38, 94, 55, 67, 34, 37, M + "deski")        # counter (slim)
    for k in range(4): B(44 + k * 12, 51 + k * 12, 58, 64, 37, 41, M + "kora")          # loaves on the counter
    for z_ in (20, 40, 60):
        B(30, 96, 110, 118, z_, z_ + 2, M + "drewno")                                    # shelves on the back wall
        for k in range(6): B(33 + k * 11, 40 + k * 11, 111, 117, z_ + 2, z_ + 8, M + "kora")
    B(30, 96, 117, 121, 4, 64, M + "drewno")                                               # shelf back
    for (ou, ov) in ((112, 108), (108, 104), (104, 100), (112, 14)):                         # oven: north-west corner behind the shelves
        if B(ou, ou + 22, ov, ov + 28, 4, 46, M + "cegla", top_t=M + "cegla_ciemna"):
            B(ou + 4, ou + 18, ov + 14, ov + 28, 46, 70, M + "cegla_ciemna"); break
    light(o[0] + ax[0] * 70 + bx[0] * 70, o[1] + ax[1] * 70 + bx[1] * 70, LEVEL - 16, int(LIN * 0.8), "1 0.9 0.75")
    # sign above the entrance (outside, on the courtyard wall)
    dc = None
    for (xm, ym, w_, h_, lab_) in CUSTOM_DOORS:
        if lab_ == "16G": dc = (xm * U - o[0]) * ax[0] + (ym * U - o[1]) * ax[1]
    sw = 96; u0, u1 = dc - sw / 2, dc + sw / 2
    ox, oy = -bx[0], -bx[1]                          # facing the courtyard
    sa = (o[0] + ax[0] * u0 - bx[0] * 3, o[1] + ax[1] * u0 - bx[1] * 3); sb = (o[0] + ax[0] * u1 - bx[0] * 3, o[1] + ax[1] * u1 - bx[1] * 3)
    if abs(oy) >= abs(ox):
        x0, x1 = sorted((sa[0], sb[0]))
        if oy > 0: x0, x1 = x1, x0
        xs = (x1 - x0) / 256.0; xo = int(round(-x0 / xs))
    else:
        y0, y1 = sorted((sa[1], sb[1]))
        if ox < 0: y0, y1 = y1, y0
        xs = (y1 - y0) / 256.0; xo = int(round(-y0 / xs))
    zb, zt = DOOR_H + 2, DOOR_H + 2 + sw / 4
    ys = (zt - zb) / 64.0
    OVERRIDES[:] = [(sa[0], sa[1], sb[0], sb[1], ox, oy, M + "szyld_piekarnia", xs, ys, xo, int(round(zt / ys)) % 64)]
    W(prism([sa, sb, (sb[0] + bx[0] * 3, sb[1] + bx[1] * 3), (sa[0] + bx[0] * 3, sa[1] + bx[1] * 3)], zb, zt, M + "szyld_piekarnia"))
    OVERRIDES.clear()

building_spots = []
door_pts = []
home_spot = None
for bi, (t, p) in enumerate(polys):
    lv = levels_of(t, p)
    st0_ = style_of(t, abs(area2(p)) / 2 / (U * U))
    if "building:levels" not in t and st0_ in DEFAULT_LV:      # storeys seen on the reference photos
        lv, extra_roof = DEFAULT_LV[st0_]
        if extra_roof: t = dict(t); t["roof:levels"] = "1"
    try: lv += int(float(t.get("roof:levels", 0)))
    except ValueError: pass
    top = max(lv * LEVEL + (16 if "roof:levels" in t else 0), LEVEL + 16)
    area_m2_ = abs(area2(p)) / 2 / (U * U)
    st_ = style_of(t, area_m2_)
    if t.get("addr:housenumber") == "29A" or is_club(p): st_ = "A"     # rear wing 29A and the TCC club look like the nr 29 tenement
    attic_ = "roof:levels" in t
    lh = LIDAR.get(t.get("_key"))
    pitch_u = 0
    if lh:                                   # real heights from the 2026 Geoportal LiDAR scan
        xs_ = [q_[0] for q_ in p]; ys_ = [q_[1] for q_ in p]
        short_m = min(max(xs_) - min(xs_), max(ys_) - min(ys_)) / U
        eave = max(2.4, lh["eave"]); ridge = min(lh["ridge"], eave + 0.6 * short_m + 0.5)
        top = max(LEVEL + 16, int(round(eave * U / 8.0)) * 8)
        lv_known = None
        try: lv_known = max(1, int(float(t["building:levels"]))) if t.get("building:levels") else None
        except ValueError: pass
        if lv_known is None and st0_ in DEFAULT_LV and not DEFAULT_LV[st0_][1]: lv_known = DEFAULT_LV[st0_][0]   # counted on the photos
        lv = lv_known or max(1, int(round(eave / 3.6)))
        lv = max(1, min(lv, int(eave / 2.6)))            # never squeeze a storey below 2.6 m
        if ridge - eave > 1.5: pitch_u = (ridge - eave) * U
        attic_ = False
        nominal = lv * LEVEL if lv > 1 else 96
    else:
        nominal = top
    facade = M + "f_%s%d" % (st_, nominal)
    STYLE_NEEDED[facade] = (st_, nominal, attic_, lv)
    CUR["top"], CUR["poly"], CUR["th"] = top, p, tex_h(nominal)
    rc = AERIAL["roofs"].get(t.get("_key"))
    roof = T[rc] if rc else (T["lupek"] if lv >= 3 else T["dach"])
    n = len(p)
    # pick door edge: long enough, outside free of other buildings, closest to a road
    best = None
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < DOOR_W + 2 * WALL + 16: continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        ox, oy = uy, -ux                     # outward normal for CCW polygon
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        fx, fy = mx + ox * 48, my + oy * 48
        if inside_any(fx, fy, bi) or point_in(p, fx, fy): continue
        if abs(fx) > LIM - 80 or abs(fy) > LIM - 80: continue
        score = near_road(fx, fy) - L * 0.05
        if is_club(p): score = math.hypot(fx - CLUB_YARD[0], fy - CLUB_YARD[1])   # door onto the courtyard
        if best is None or score < best[0]: best = (score, i, (fx, fy))
    door_edge = best[1] if best else None
    replace_doors = any(near_c(p, c_) for c_ in REPLACE_DOORS)
    if replace_doors:
        door_edge = next((j for j in range(n) if custom_ops(p[j], p[(j + 1) % n], math.dist(p[j], p[(j + 1) % n]))), door_edge)
        if door_edge is not None:
            a_, b_ = p[door_edge], p[(door_edge + 1) % n]; L_ = math.dist(a_, b_)
            hc_ = custom_ops(a_, b_, L_)[0][0]; ux_, uy_ = (b_[0] - a_[0]) / L_, (b_[1] - a_[1]) / L_
            best = (0, door_edge, (a_[0] + ux_ * hc_ + uy_ * 48, a_[1] + uy_ * hc_ - ux_ * 48))
    if best: door_pts.append(best[2])
    OVERRIDES.clear()
    if t.get("addr:street") == "Gabriela Narutowicza" and t.get("addr:housenumber") in PHOTOS and door_edge is not None:
        spec = PHOTOS[t["addr:housenumber"]]
        specs = spec if isinstance(spec, list) else [(spec[0], spec[1], spec[2], None, None)]
        for (tex, tw, th, want_dir, want_len) in specs:
            if want_dir is None:
                ei = door_edge
            else:                  # pick the wall facing the wanted direction with about the wanted length
                bests = None
                for j in range(n):
                    a, b = p[j], p[(j + 1) % n]; Lj = math.hypot(b[0] - a[0], b[1] - a[1])
                    if Lj < 3 * U: continue
                    oxj, oyj = (b[1] - a[1]) / Lj, -(b[0] - a[0]) / Lj
                    sc = math.cos(math.atan2(oyj, oxj) - math.radians(want_dir)) - abs(Lj / U - want_len) / want_len * 0.5
                    if bests is None or sc > bests[0]: bests = (sc, j)
                ei = bests[1]
            a, b = p[ei], p[(ei + 1) % n]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            ox, oy = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
            if abs(oy) >= abs(ox):     # Q2 projects onto XZ: s follows x, t follows -z
                x0, x1 = sorted((a[0], b[0]))
                if oy > 0: x0, x1 = x1, x0       # north-facing wall is seen mirrored -> flip
                xs = (x1 - x0) / tw
                xo = int(round(-x0 / xs))
            else:                     # YZ projection: s follows y
                y0, y1 = sorted((a[1], b[1]))
                if ox < 0: y0, y1 = y1, y0
                xs = (y1 - y0) / tw
                xo = int(round(-y0 / xs))
            ys = top / th
            OVERRIDES.append((a[0], a[1], b[0], b[1], ox, oy, tex, xs, ys, xo, th))
    # gate passage through the building (front opening -> back wall)
    passage = None
    num_ = t.get("addr:housenumber") if t.get("addr:street") == "Gabriela Narutowicza" else None
    if num_ in PASSAGES and door_edge is not None:
        pf, pw, ph = PASSAGES[num_]
        fa, fb = p[door_edge], p[(door_edge + 1) % n]
        FL_ = math.hypot(fb[0] - fa[0], fb[1] - fa[1]); fux, fuy = (fb[0] - fa[0]) / FL_, (fb[1] - fa[1]) / FL_
        left_a = fa[0] < fb[0] if abs(fuy) <= abs(fux) else fa[1] > fb[1]
        sp = pf * FL_ if left_a else (1 - pf) * FL_
        gx, gy = fa[0] + fux * sp, fa[1] + fuy * sp
        nx_, ny_ = -fuy, fux                                   # inward normal of the front edge
        hit = None
        for j in range(n):
            if j == door_edge: continue
            c0, c1 = p[j], p[(j + 1) % n]
            ex, ey = c1[0] - c0[0], c1[1] - c0[1]
            den = nx_ * ey - ny_ * ex
            if abs(den) < 1e-9: continue
            tr = ((c0[0] - gx) * ey - (c0[1] - gy) * ex) / den        # distance along the ray
            te = ((c0[0] - gx) * ny_ - (c0[1] - gy) * nx_) / den      # position along the edge (0..1)
            if tr > 1 and 0 <= te <= 1 and (hit is None or tr < hit[0]):
                hit = (tr, j, te * math.hypot(ex, ey))
        if hit:
            passage = dict(edge=hit[1], s=hit[2], w=pw, h=ph, depth=hit[0], g=(gx, gy), u=(fux, fuy), nrm=(nx_, ny_))
    # walls of the ground floor
    gate_b = t.get("_key") in GATE_BUILDINGS                 # walk-through gateway: only the long side walls on the ground floor
    if gate_b:
        e_ = max(range(n), key=lambda i: math.dist(p[i], p[(i + 1) % n])); Le_ = math.dist(p[e_], p[(e_ + 1) % n])
        gax, gay = (p[(e_ + 1) % n][0] - p[e_][0]) / Le_, (p[(e_ + 1) % n][1] - p[e_][1]) / Le_
        door_edge = None
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 2: continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        if gate_b and abs(ux * gax + uy * gay) < 0.5: continue   # open ends of the gateway
        ix_, iy_ = -uy, ux                   # inward normal
        def wall(s0, s1, z1, z2, ext0=0, ext1=0):
            pa = (a[0] + ux * (s0 - ext0), a[1] + uy * (s0 - ext0))
            pb = (a[0] + ux * (s1 + ext1), a[1] + uy * (s1 + ext1))
            W(prism([pa, pb, (pb[0] + ix_ * WALL, pb[1] + iy_ * WALL), (pa[0] + ix_ * WALL, pa[1] + iy_ * WALL)],
                    z1, z2, facade))
        if i != door_edge and not (passage and i == passage["edge"]) and custom_ops(a, b, L):
            ops = sorted(custom_ops(a, b, L)); s0 = 0
            for k, (hc, w, zb, zt, kind) in enumerate(ops):
                wall(s0, hc - w / 2, 0, LEVEL, ext0=WALL if k == 0 else 0)
                wall(hc - w / 2, hc + w / 2, zt, LEVEL)
                s0 = hc + w / 2
            wall(s0, L, 0, LEVEL, ext1=WALL)
            continue
        if i == door_edge:
            num = t.get("addr:housenumber") if t.get("addr:street") == "Gabriela Narutowicza" else None
            # f = position from the left edge of the facade texture (west end for a south-facing wall)
            left_is_a = a[0] < b[0] if abs(uy) <= abs(ux) else a[1] > b[1]
            def pos(f): return f * L if left_is_a else (1 - f) * L
            if is_club(p):
                ops = [(CLUB_DOOR_F * L, DOOR_W, 0, DOOR_H, "plain")]
            elif replace_doors:
                ops = custom_ops(a, b, L)
            elif num in OPENINGS:
                ops = [(pos(f), w, zb, zt, kind) for (f, w, zb, zt, kind) in OPENINGS[num]]
                if num == SHOP_SPAWN_AT[0]:                     # remember the shop door for the spawn point
                    s_ = pos(SHOP_SPAWN_AT[1]); qx, qy = a[0] + ux * s_, a[1] + uy * s_
                    nx_, ny_ = -uy, ux
                    if point_in(p, qx + nx_ * 20, qy + ny_ * 20): nx_, ny_ = -nx_, -ny_
                    SHOP_DOOR[:] = [qx, qy, nx_, ny_, ux, uy]
            else:
                ops = [(L / 2, DOOR_W, 0, DOOR_H, "plain")] + [(pos(f), DOOR_W, 0, DOOR_H, "plain") for f in EXTRA_DOORS.get(num, [])]
            if not replace_doors and not is_club(p):
                ops += [o_ for o_ in custom_ops(a, b, L) if all(abs(o_[0] - q_[0]) > (o_[1] + q_[1]) / 2 + 4 for q_ in ops)]
            ops.sort()
            s0 = 0
            for k, (hc, w, zb, zt, kind) in enumerate(ops):
                wall(s0, hc - w / 2, 0, LEVEL, ext0=WALL if k == 0 else 0)
                if zb > 0: wall(hc - w / 2, hc + w / 2, 0, zb)
                wall(hc - w / 2, hc + w / 2, zt, LEVEL)
                pa = (a[0] + ux * (hc - w / 2), a[1] + uy * (hc - w / 2))
                pb = (a[0] + ux * (hc + w / 2), a[1] + uy * (hc + w / 2))
                if kind == "glass":       # translucent pane in the middle of the wall
                    d0, d1 = WALL / 2 - 2, WALL / 2 + 2
                    W(prism([(pa[0] + ix_ * d0, pa[1] + iy_ * d0), (pb[0] + ix_ * d0, pb[1] + iy_ * d0),
                             (pb[0] + ix_ * d1, pb[1] + iy_ * d1), (pa[0] + ix_ * d1, pa[1] + iy_ * d1)],
                            zb, zt, T["szyba"], contents=2 | DETAIL, flags=16))
                if kind == "door":        # two red-brick steps in front of the door
                    for (wide, depth, z_) in ((14, 30, 8), (8, 15, 16)):
                        qa = (pa[0] - ux * wide, pa[1] - uy * wide); qb = (pb[0] + ux * wide, pb[1] + uy * wide)
                        W(prism([qa, qb, (qb[0] - ix_ * depth, qb[1] - iy_ * depth), (qa[0] - ix_ * depth, qa[1] - iy_ * depth)],
                                0, z_, M + "cegla"))
                s0 = hc + w / 2
            wall(s0, L, 0, LEVEL, ext1=WALL)
        elif passage and i == passage["edge"]:
            hc, w = passage["s"], passage["w"]
            wall(0, hc - w / 2, 0, LEVEL, ext0=WALL)
            wall(hc - w / 2, hc + w / 2, passage["h"], LEVEL)
            wall(hc + w / 2, L, 0, LEVEL, ext1=WALL)
        else:
            wall(0, L, 0, LEVEL, ext0=WALL, ext1=WALL)
    if passage:                                   # side walls of the passage, front to back
        (gx, gy), (fux, fuy), (nx_, ny_) = passage["g"], passage["u"], passage["nrm"]
        for side in (-1, 1):
            off = side * (passage["w"] / 2 + WALL / 2)
            for (d0, d1) in ((WALL, passage["depth"] - WALL),):
                c0 = (gx + fux * off + nx_ * d0, gy + fuy * off + ny_ * d0)
                c1 = (gx + fux * off + nx_ * d1, gy + fuy * off + ny_ * d1)
                hw_ = WALL / 2
                W(prism([(c0[0] - fux * hw_, c0[1] - fuy * hw_), (c0[0] + fux * hw_, c0[1] + fuy * hw_),
                         (c1[0] + fux * hw_, c1[1] + fuy * hw_), (c1[0] - fux * hw_, c1[1] - fuy * hw_)], 0, LEVEL, M + "tynk_bialy"))
        mx_, my_ = gx + nx_ * passage["depth"] / 2, gy + ny_ * passage["depth"] / 2
        boxp(mx_ - 10, my_ - 10, LEVEL - 4, mx_ + 10, my_ + 10, LEVEL, T["lampa"], flags=1, value=LLAMP)
        light(mx_, my_, LEVEL - 20, int(LIN * 0.7), "1 0.9 0.7")
    # floor + everything above the ground floor (solid mass with roof texture on top)
    if not gate_b: solid_poly(p, 0, 4, T["deski"])            # a gateway keeps the street / yard surface
    shaft = None
    is29a = near_c(p, REPLACE_DOORS[0]); isbak = near_c(p, REPLACE_DOORS[1])
    if is29a:
        pitch_u = 0
        CUR["poly"] = None
        c29, h29, ax29 = interior_29a(p, top)
        CUR["poly"] = p
        bx29 = (-ax29[1], ax29[0])
        hole29 = [(c29[0] + ax29[0] * su * h29 + bx29[0] * sv * h29, c29[1] + ax29[1] * su * h29 + bx29[1] * sv * h29) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        solid_poly_holed_poly(p, LEVEL, top, facade, roof, T["sufit"], hole29)
        xs29 = [q[0] for q in hole29]; ys29 = [q[1] for q in hole29]
        shaft = (min(xs29), min(ys29), max(xs29), max(ys29))
        ux_, uy_, _, _ = _29a_frame()
        rp = (A29[0] * U + ux_ * 3.0 * U - uy_ * 0 , A29[1] * U + uy_ * 3.0 * U)
        cxx = sum(q[0] for q in p) / len(p); cyy = sum(q[1] for q in p) / len(p)
        roof_spots.append(((rp[0] + cxx) / 2, (rp[1] + cyy) / 2, top))
    if isbak:
        CUR["poly"] = None; interior_bakery(p, top); CUR["poly"] = p
    if is29a:
        pass
    elif pitch_u <= FLAT_PITCH_M * U and top >= 2 * LEVEL and door_edge is not None and not is_club(p):
        ip0 = interior_point(p)
        avoid = ([(ip0[0], ip0[1], 24)] if ip0 else []) + ([(best[2][0], best[2][1], 40)] if best else [])
        if passage:
            (gx_, gy_), _, (pnx, pny) = passage["g"], passage["u"], passage["nrm"]
            for d_ in range(0, int(passage["depth"]) + 1, 16):
                avoid.append((gx_ + pnx * d_, gy_ + pny * d_, passage["w"] / 2 + WALL + 8))
        sh_ = find_shaft(p, avoid)
        if sh_:
            shaft = (sh_[0] - SHAFT, sh_[1] - SHAFT, sh_[0] + SHAFT, sh_[1] + SHAFT)
    if shaft and pitch_u:          # walkable terrace instead of the shallow pitched roof
        pitch_u = 0
    if is29a:
        pass
    elif shaft:
        solid_poly_holed(p, LEVEL, top, facade, roof, T["sufit"], shaft)
        cx_s, cy_s = (shaft[0] + shaft[2]) / 2, (shaft[1] + shaft[3]) / 2
        CUR["poly"] = None
        spiral_stairs(cx_s, cy_s, 4, top)
        CUR["poly"] = p
        # a spot on the roof for a weapon, away from the hole and the edges
        cand = [(x_, y_) for x_ in range(int(min(q[0] for q in p)), int(max(q[0] for q in p)), 24)
                for y_ in range(int(min(q[1] for q in p)), int(max(q[1] for q in p)), 24)
                if point_in(p, x_, y_) and max(abs(x_ - cx_s), abs(y_ - cy_s)) > SHAFT + 40
                and min(dist_seg(x_, y_, p[i_], p[(i_ + 1) % n]) for i_ in range(n)) > 40]
        if cand:
            rx, ry = min(cand, key=lambda q: math.hypot(q[0] - cx_s, q[1] - cy_s))
            roof_spots.append((rx, ry, top))
    else:
        solid_poly(p, LEVEL, top, facade, top_t=roof, bot_t=T["sufit"])
    if rc in ("papa", None) and lv >= 3 and not pitch_u:           # tenement roofs on the aerial close-up are full of chimneys
        area_m2 = abs(area2(p)) / 2 / (U * U)
        for k in range(min(8, int(area_m2 // 60) + 1)):
            for _try in range(12):
                qx = random.uniform(min(q[0] for q in p), max(q[0] for q in p))
                qy = random.uniform(min(q[1] for q in p), max(q[1] for q in p))
                if shaft and shaft[0] - 24 < qx < shaft[2] + 24 and shaft[1] - 24 < qy < shaft[3] + 24: continue
                if point_in(p, qx, qy) and min(dist_seg(qx, qy, p[i_], p[(i_ + 1) % n]) for i_ in range(n)) > 24:
                    boxp(qx - 9, qy - 12, top, qx + 9, qy + 12, top + 32, M + "cegla_ciemna")
                    break
    if pitch_u:                                    # pitched roof measured by LiDAR -> gable per quad part
        for part in convex_parts(p):
            if len(part) == 4: gable(part, top, roof, rh=pitch_u)
    elif rc in ("dachowka", "dachowka_br") and not lh:
        for part in convex_parts(p):
            if len(part) == 4: gable(part, top, roof)
    ip = interior_point(p) if not (is29a or isbak) else None      # custom interiors have their own lights
    if ip and passage:                                             # keep the lamp and spawn clear of the gate passage
        (gx_, gy_), (fux_, fuy_) = passage["g"], passage["u"]
        s_ = (ip[0] - gx_) * fux_ + (ip[1] - gy_) * fuy_; need = passage["w"] / 2 + WALL + 48
        if abs(s_) < need:
            for sg in ((1 if s_ >= 0 else -1), (-1 if s_ >= 0 else 1)):
                q_ = (ip[0] + fux_ * (sg * need - s_), ip[1] + fuy_ * (sg * need - s_))
                if point_in(p, *q_): ip = q_; break
    if ip and min(dist_seg(ip[0], ip[1], p[i], p[(i + 1) % n]) for i in range(n)) < WALL + 40:
        ip = None
    if ip:
        x, y = ip
        boxp(x - 16, y - 16, LEVEL - 4, x + 16, y + 16, LEVEL, T["lampa"], flags=1, value=LLAMP)
        light(x, y, LEVEL - 20, LIN, "1 0.9 0.7")
        if door_edge is not None:
            building_spots.append((x, y, best[2]))
        if point_in(p, 0, 0):
            home_spot = (x, y, best[2] if best else None)
    for (c_m, lbl_, side_) in PARTITIONS:
        if point_in(p, c_m[0] * U, c_m[1] * U):
            CUR["poly"] = None
            partition_wall(p, c_m, side_)
    if is_club(p) and door_edge is not None:
        CUR["poly"] = None; CUR_TOP[0] = top
        club_interior(p, door_edge)

OVERRIDES.clear()
CUR["poly"] = None
json.dump(STYLE_NEEDED, open(os.path.join(os.path.dirname(os.path.abspath(DST)), "styles_needed.json"), "w"), indent=0)

# ------------------------------------------------------------------ barriers (walls / fences)
for t, g in barriers:
    h = 64 if t["barrier"] in ("fence", "guard_rail") else 72
    tex = T["kamien"] if t["barrier"] == "wall" else "e1u1/metal2_1"
    for line in clip_line(g, LIM - 40):
        for a, b in zip(line, line[1:]):
            segment(a, b, 4, 0, h, tex, ext=4)

# ------------------------------------------------------------------ trees
trees += [(x * U, y * U) for x, y in AERIAL["trees"]]
tree_n = 0
for (x, y) in trees:
    if abs(x) > LIM - 120 or abs(y) > LIM - 120: continue
    if inside_any(x, y): continue
    h = random.choice([96, 112, 128])
    r = random.choice([48, 56, 64])
    boxp(x - 8, y - 8, 0, x + 8, y + 8, h + 16, T["kora"])
    boxp(x - r, y - r, h, x + r, y + r, h + r + 32, T["liscie"])
    boxp(x - r * 0.6, y - r * 0.6, h + r + 32, x + r * 0.6, y + r * 0.6, h + r + 64, T["liscie"])
    tree_n += 1

# ------------------------------------------------------------------ cover: car wrecks, barricades, containers
T.update(wrak=M + "wrak", beton=M + "beton")
CONTAINERS = [M + "kontener_n", M + "kontener_c", M + "kontener_z"]
cover = []          # (x, y, radius)
rnd = random.Random(1945)

def obox(cx, cy, ang, length, width, z0, z1, tex, along=0.0):
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    cx, cy = cx + ux * along, cy + uy * along
    hl, hw = length / 2, width / 2
    return W(prism([(cx - ux * hl - nx * hw, cy - uy * hl - ny * hw), (cx + ux * hl - nx * hw, cy + uy * hl - ny * hw),
                    (cx + ux * hl + nx * hw, cy + uy * hl + ny * hw), (cx - ux * hl + nx * hw, cy - uy * hl + ny * hw)], z0, z1, tex))

def place_ok(x, y, r):
    if abs(x) > LIM - 140 or abs(y) > LIM - 140: return False
    for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r), (r * .7, r * .7), (-r * .7, -r * .7), (r * .7, -r * .7), (-r * .7, r * .7)):
        if inside_any(x + dx, y + dy): return False
    for (px, py) in door_pts:
        if math.hypot(px - x, py - y) < r + 90: return False
    for (tx, ty) in trees:
        if math.hypot(tx - x, ty - y) < r + 50: return False
    for (cx, cy, cr) in cover:
        if math.hypot(cx - x, cy - y) < r + cr + 70: return False
    return True

def car(x, y, ang):
    obox(x, y, ang, 112, 46, 0, 30, T["wrak"])
    obox(x, y, ang, 60, 42, 30, 50, T["wrak"], along=-8)

def barricade(x, y, ang, n):
    for k in range(n):
        off = (k - (n - 1) / 2) * 52
        obox(x, y, ang, 50, 18, 0, 10, T["beton"], along=off)
        obox(x, y, ang, 50, 12, 10, 28, T["beton"], along=off)

def container(x, y, ang, stack):
    obox(x, y, ang, 150, 60, 0, 65, rnd.choice(CONTAINERS))
    if stack: obox(x, y, ang + rnd.uniform(-0.15, 0.15), 150, 60, 65, 130, rnd.choice(CONTAINERS))

# real parked cars read off the aerial close-up -> wrecks exactly where cars stand
CARS = False      # car wrecks removed at the user's request (barricades and containers stay)
for (x_, y_, an_) in (AERIAL.get("cars", []) if CARS else []):
    px, py = x_ * U, y_ * U
    if abs(px) > LIM - 140 or abs(py) > LIM - 140 or inside_any(px, py): continue
    car(px, py, an_ + (rnd.uniform(-0.12, 0.12)))
    cover.append((px, py, 58))
n_real = len(cover)

road_samples = []
for hw, line, w in road_lines:
    for a_, b_ in zip(line, line[1:]):
        L_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        if L_ < 1: continue
        ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        for j in range(int(L_ // 160)):
            s_ = (j + 0.5) * 160 / L_
            road_samples.append((a_[0] + (b_[0] - a_[0]) * s_, a_[1] + (b_[1] - a_[1]) * s_, ang, w, hw))
rnd.shuffle(road_samples)

SHOP_ZONE = (SHOP_DOOR[0] + SHOP_DOOR[2] * 90, SHOP_DOOR[1] + SHOP_DOOR[3] * 90, 170)   # keep the shop front clear for the spawns
cover.append(SHOP_ZONE)
n_car = n_bar = n_cont = 0
for (x, y, ang, w, hw) in road_samples:
    nx, ny = -math.sin(ang), math.cos(ang)
    side = rnd.choice((-1, 1))
    if n_cont < 10 and w >= 90 and rnd.random() < 0.35:          # containers on wide roads, by the kerb
        px, py = x + nx * side * (w - 40), y + ny * side * (w - 40)
        if place_ok(px, py, 80):
            container(px, py, ang + rnd.uniform(-0.2, 0.2), rnd.random() < 0.35); cover.append((px, py, 80)); n_cont += 1
            continue
    if n_bar < 9 and rnd.random() < 0.25:                         # barricade across half of the road
        px, py = x + nx * side * w * 0.45, y + ny * side * w * 0.45
        n = 2 if w < 70 else 3
        if place_ok(px, py, 26 * n):
            barricade(px, py, ang + math.pi / 2 + rnd.uniform(-0.3, 0.3), n); cover.append((px, py, 26 * n)); n_bar += 1
            continue
    if CARS and n_car < 14:                                       # extra wrecks away from the photographed area
        px, py = x + nx * side * w * 0.55, y + ny * side * w * 0.55
        a2_ = ang + (rnd.uniform(-0.25, 0.25) if rnd.random() < 0.7 else rnd.uniform(0.6, 1.2) * rnd.choice((-1, 1)))
        if place_ok(px, py, 60):
            car(px, py, a2_); cover.append((px, py, 60)); n_car += 1
for g in parkings:                                               # containers on parking lots
    p_ = clip_square(ccw(clean(g)), LIM - 140)
    if p_ and len(p_) >= 3 and n_cont < 14:
        cx_ = sum(q[0] for q in p_) / len(p_); cy_ = sum(q[1] for q in p_) / len(p_)
        if point_in(p_, cx_, cy_) and place_ok(cx_, cy_, 80):
            container(cx_, cy_, rnd.uniform(0, math.pi), True); cover.append((cx_, cy_, 80)); n_cont += 1
cover.remove(SHOP_ZONE)
print("cover:", n_real, "cars from photo +", n_car, "extra cars,", n_bar, "barricades,", n_cont, "containers")

# ------------------------------------------------------------------ outdoor light
for x in range(int(-LIM) + 256, int(LIM), 512):
    for y in range(int(-LIM) + 256, int(LIM), 512):
        light(x, y, LZ, LOUT, "1 0.97 0.92")   # single grid of daylight fill, no stacking

# ------------------------------------------------------------------ spawns & items
def free(x, y, m=40):
    if abs(x) > LIM - 120 or abs(y) > LIM - 120: return False
    for dx, dy in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m)):
        if inside_any(x + dx, y + dy): return False
    for (tx, ty) in trees:
        if abs(tx - x) < 80 and abs(ty - y) < 80: return False
    for (cx, cy, cr) in cover:
        if math.hypot(cx - x, cy - y) < cr + 48: return False
    return True

street_pts = []
for hw, line, w in road_lines:
    for a, b in zip(line, line[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = int(L // 256)
        for j in range(1, k + 1):
            s = j * 256 / L
            x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s
            if free(x, y): street_pts.append((x, y))
random.shuffle(street_pts)

# every spawn (single player and deathmatch) is on the pavement in front of "Delikatesy u Teresy", facing the shop
qx, qy, nx_, ny_, ux_, uy_ = SHOP_DOOR
ang = int(round(math.degrees(math.atan2(-ny_, -nx_)))) % 360
spots = []
for d_, o_ in ((56, 0), (56, -64), (56, 64), (120, 0), (120, -64), (120, 64)):
    x, y = qx + nx_ * d_ + ux_ * o_, qy + ny_ * d_ + uy_ * o_
    if not inside_any(x, y) and free(x, y): spots.append((x, y))
assert spots, "no free spot in front of the shop"
ent("info_player_start", spots[0][0], spots[0][1], 32, angle=str(ang))
for x, y in spots:
    ent("info_player_deathmatch", x, y, 32, angle=str(ang))
chosen = list(spots)

weapons = ["weapon_supershotgun", "weapon_machinegun", "weapon_chaingun", "weapon_grenadelauncher",
           "weapon_rocketlauncher", "weapon_hyperblaster", "weapon_railgun"]
ammo = {"weapon_supershotgun": "ammo_shells", "weapon_machinegun": "ammo_bullets", "weapon_chaingun": "ammo_bullets",
        "weapon_grenadelauncher": "ammo_grenades", "weapon_rocketlauncher": "ammo_rockets",
        "weapon_hyperblaster": "ammo_cells", "weapon_railgun": "ammo_slugs"}
spots = [q for q in street_pts if all(math.hypot(q[0] - c[0], q[1] - c[1]) > 200 for c in chosen)]
# every weapon goes on a roof reachable by a spiral staircase, spread over the whole map
weapons = ["weapon_railgun", "weapon_rocketlauncher", "weapon_bfg", "weapon_hyperblaster", "weapon_chaingun",
           "weapon_grenadelauncher", "weapon_supershotgun", "weapon_machinegun", "weapon_shotgun"]
ammo.update({"weapon_bfg": "ammo_cells", "weapon_shotgun": "ammo_shells"})
order, left = [], list(roof_spots)
while left:
    q = max(left, key=lambda r: min([math.hypot(r[0] - c[0], r[1] - c[1]) for c in order] or [1e9]))
    order.append(q); left.remove(q)
for k, (x, y, z) in enumerate(order):
    wpn = weapons[k % len(weapons)]
    ent(wpn, x, y, z + 24)
    ent(ammo[wpn], x + 32, y, z + 24)
print("schody/dachy z bronia:", len(roof_spots))
# weapons and ammo in the flour store (behind the new 7/8 wall) and in the pastry shop (Ciastkarnia), metres
ROOM_ITEMS = [
    # Magazyn mąki: weapons along the west wall, ammo along the courtyard wall
    ("weapon_rocketlauncher", -13.2, 26.5), ("weapon_supershotgun", -13.75, 29.2), ("weapon_machinegun", -14.28, 31.8),
    ("weapon_grenadelauncher", -14.77, 34.2),
    ("ammo_rockets", -11.12, 26.5), ("ammo_shells", -11.74, 29.2), ("ammo_bullets", -12.34, 31.8), ("ammo_grenades", -12.9, 34.2),
    # Ciastkarnia
    ("weapon_hyperblaster", -13.79, 16.59), ("weapon_chaingun", -17.19, 18.79), ("weapon_shotgun", -14.39, 19.39),
    ("ammo_cells", -16.54, 15.94), ("ammo_bullets", -14.09, 17.99), ("ammo_shells", -16.87, 17.37),
]
for (cn, xm, ym) in ROOM_ITEMS:
    assert inside_any(xm * U, ym * U), cn
    ent(cn, xm * U, ym * U, 32)
# "Lulek" enemies at the far (west) end of ul. Narutowicza; single player only (deathmatch removes monsters)
LULEK_TYPES = ["monster_soldier_ss", "monster_soldier", "monster_soldier_light", "monster_soldier", "monster_soldier_ss"]
def _naru_line():
    cands = [ln for hw, ln, w in road_lines if hw == "residential" and min(q[0] for q in ln) < -2000 and max(q[0] for q in ln) > 300]
    ln = cands[0]
    return ln if ln[0][0] < ln[-1][0] else ln[::-1]            # from the west end
_nl = _naru_line(); _seg = [math.dist(_nl[i], _nl[i + 1]) for i in range(len(_nl) - 1)]
def _along(d):
    for i, L_ in enumerate(_seg):
        if d <= L_:
            a, b = _nl[i], _nl[i + 1]; u_ = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
            return a[0] + u_[0] * d, a[1] + u_[1] * d, u_
        d -= L_
LULKI = []
d_ = 260
for k, cn in enumerate(LULEK_TYPES):
    while True:                                                  # next free spot along the street (no barricade / container / building)
        x, y, u_ = _along(d_)
        off = (-1) ** k * 28
        x, y = x - u_[1] * off, y + u_[0] * off
        d_ += 40
        if not inside_any(x, y) and free(x, y) and abs(x) < LIM - 64 and abs(y) < LIM - 64: break
    d_ += 90
    ang = int(round(math.degrees(math.atan2(u_[1], u_[0])))) % 360      # facing along the street, towards the shop
    ent(cn, x, y, 32, angle=str(ang), targetname="lulek")
    LULKI.append((x, y))
print("Lulki:", [(round(x), round(y)) for x, y in LULKI])
inside_items = ["item_health", "item_armor_shard", "ammo_shells", "ammo_bullets", "item_health_large", "item_armor_jacket"]
for k, (x, y, door) in enumerate(building_spots[1::3]):
    ent(inside_items[k % len(inside_items)], x + 24, y, 32)
if building_spots:
    q = max(building_spots, key=lambda s: math.hypot(s[0], s[1]))
    ent("item_quad", q[0], q[1], 32)
ent("item_armor_body", *spots[30], 32) if len(spots) > 30 else None
ent("item_health_mega", *spots[33], 32) if len(spots) > 33 else None

world = '{\n"classname" "worldspawn"\n"message" "Grudziadz - Narutowicza"\n"sky" "unit1_"\n' + "".join(WORLD) + "}\n"
with open(DST, "w", newline="\r\n") as f:
    f.write("// Game: Quake 2\n// Format: Quake2\n// Grudziadz, ul. Narutowicza 29 - generated from OpenStreetMap (c) OpenStreetMap contributors, ODbL\n" + world + "".join(PENTS))
print(len(WORLD), "brushes,", len(PENTS), "entities,", len(polys), "buildings,", tree_n, "trees, home:", home_spot is not None)
