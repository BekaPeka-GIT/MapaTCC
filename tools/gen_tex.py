"""Procedural Quake 2 .wal textures for the 'miasto' map. Pure Python (no numpy)."""
import math, random, struct, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "textures/miasto"
PAK = sys.argv[2] if len(sys.argv) > 2 else None

def load_palette():
    if PAK and os.path.exists(PAK):
        d = open(PAK, "rb").read()
        o, l = struct.unpack("<ii", d[4:12])
        for i in range(l // 64):
            e = d[o + i * 64:o + i * 64 + 64]
            if e[:56].split(b"\0")[0] == b"pics/colormap.pcx":
                p, s = struct.unpack("<ii", e[56:64])
                raw = d[p + s - 768:p + s]
                break
    else:
        raw = bytes.fromhex(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")).read().strip())
    return [tuple(raw[i * 3:i * 3 + 3]) for i in range(256)]

PAL = load_palette()
FULLBRIGHT_FROM = 224  # Q2 palette entries 224..255 are fullbright; avoid them except for lamps
_cache = {}
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def quant(c, allow_bright=False, x=0, y=0, amp=10):
    dth = (BAYER[y & 3][x & 3] / 15.0 - 0.5) * amp
    r, g, b = (max(0, min(255, int(v + dth))) for v in c)
    key = (r >> 2, g >> 2, b >> 2, allow_bright)
    q = _cache.get(key)
    if q is None:
        best, bd = 0, 1e18
        lim = 255 if allow_bright else FULLBRIGHT_FROM
        for i in range(lim):
            pr, pg, pb = PAL[i]
            dd = (pr - r) ** 2 * 3 + (pg - g) ** 2 * 4 + (pb - b) ** 2 * 2
            if dd < bd:
                bd, best = dd, i
        q = _cache[key] = best
    return q

# ---- tileable value noise ----
def make_noise(period, seed):
    rnd = random.Random(seed)
    g = [[rnd.random() for _ in range(period)] for _ in range(period)]
    def n(x, y):
        xi, yi = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = g[yi % period][xi % period]; b = g[yi % period][(xi + 1) % period]
        c = g[(yi + 1) % period][xi % period]; d = g[(yi + 1) % period][(xi + 1) % period]
        return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return n

def fbm(W, seed, octaves=4, base=4):
    ns = [make_noise(base * 2 ** o, seed + o) for o in range(octaves)]
    def f(x, y):
        v, amp, tot = 0, 1, 0
        for o, n in enumerate(ns):
            s = base * 2 ** o / W
            v += amp * n(x * s, y * s); tot += amp; amp *= 0.5
        return v / tot
    return f

def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def mul(c, k): return tuple(v * k for v in c)

# ---- texture recipes: return function(x,y)->rgb ----
def brick(W, H, seed, base=(150, 62, 42), mortar=(165, 160, 150), bw=32, bh=16):
    nz = fbm(W, seed, 4, 8); rnd = random.Random(seed)
    tints = {}
    def f(x, y):
        row = y // bh; off = (bw // 2) * (row % 2)
        col = ((x + off) // bw)
        lx, ly = (x + off) % bw, y % bh
        n = nz(x, y)
        if lx < 2 or ly < 2:
            return mul(mortar, 0.8 + 0.3 * n)
        k = tints.setdefault((row, col % (W // bw)), 0.75 + 0.4 * rnd.random())
        edge = 0.9 if (lx < 4 or ly < 4) else 1.0
        return mul(base, k * edge * (0.75 + 0.5 * n))
    return f

def plaster(W, H, seed, base):
    nz = fbm(W, seed, 5, 4); nz2 = fbm(W, seed + 50, 3, 16)
    def f(x, y):
        n = nz(x, y) * 0.7 + nz2(x, y) * 0.3
        return mul(base, 0.9 + 0.16 * n)
    return f

def plaster_brick_base(W, H, seed, base):
    """plaster wall with a brick plinth at the bottom quarter"""
    p = plaster(W, H, seed, base); b = brick(W, H, seed + 1, base=(120, 110, 100), mortar=(70, 66, 60), bw=32, bh=16)
    def f(x, y):
        return b(x, y) if y >= H - 32 else (mul(p(x, y), 0.8) if y >= H - 36 else p(x, y))
    return f

def wood(W, H, seed, base=(120, 80, 45), plank=16, vertical=False):
    nz = fbm(W, seed, 4, 4); rnd = random.Random(seed); tint = {}
    def f(x, y):
        if vertical: x, y = y, x
        row = y // plank; ly = y % plank
        k = tint.setdefault(row, 0.8 + 0.35 * rnd.random())
        grain = 0.5 + 0.5 * math.sin((x * 0.15 + nz(x, y + row * 7) * 18) + row)
        c = mul(base, k * (0.8 + 0.25 * grain))
        if ly < 1: c = mul(c, 0.45)
        # plank joints
        if (x + row * 37) % 64 < 1: c = mul(c, 0.5)
        return c
    return f

def roof_tiles(W, H, seed, base=(165, 70, 40), tw=16, th=16):
    nz = fbm(W, seed, 4, 8); rnd = random.Random(seed); tint = {}
    def f(x, y):
        row = y // th; off = (tw // 2) * (row % 2)
        col = (x + off) // tw
        lx, ly = (x + off) % tw, y % th
        k = tint.setdefault((row, col % (W // tw)), 0.8 + 0.3 * rnd.random())
        # rounded tile shading: brighter in the middle, dark at the bottom edge
        sh = 0.75 + 0.35 * math.sin(math.pi * (lx + 0.5) / tw)
        sh *= 1.0 - 0.45 * (ly / th) ** 3
        if lx == 0: sh *= 0.6
        return mul(base, k * sh * (0.85 + 0.3 * nz(x, y)))
    return f

def cobble(W, H, seed, base=(110, 108, 104), gap=(45, 42, 38)):
    rnd = random.Random(seed); nz = fbm(W, seed, 4, 8)
    pts = []
    grid = 16
    for gy in range(0, H, grid):
        for gx in range(0, W, grid):
            pts.append((gx + rnd.randint(3, grid - 3), gy + rnd.randint(3, grid - 3), 0.75 + 0.4 * rnd.random()))
    def f(x, y):
        d1 = d2 = 1e9; k1 = 1
        for (px, py, k) in pts:
            dx = min(abs(x - px), W - abs(x - px)); dy = min(abs(y - py), H - abs(y - py))
            d = dx * dx + dy * dy
            if d < d1: d2, d1, k1 = d1, d, k
            elif d < d2: d2 = d
        edge = math.sqrt(d2) - math.sqrt(d1)
        n = nz(x, y)
        if edge < 1.6: return mul(gap, 0.8 + 0.4 * n)
        return mul(base, k1 * (0.8 + 0.35 * n) * min(1, 0.75 + edge / 12))
    return f

def slabs(W, H, seed, base=(150, 148, 140), s=32):
    nz = fbm(W, seed, 4, 8); rnd = random.Random(seed); tint = {}
    def f(x, y):
        k = tint.setdefault((x // s, y // s), 0.88 + 0.2 * rnd.random())
        if x % s < 1 or y % s < 1: return mul(base, 0.5)
        return mul(base, k * (0.82 + 0.3 * nz(x, y)))
    return f

def grass(W, H, seed):
    nz = fbm(W, seed, 5, 8); rnd = random.Random(seed)
    blades = {(rnd.randrange(W), rnd.randrange(H)) for _ in range(W * H // 6)}
    def f(x, y):
        n = nz(x, y)
        c = mix((40, 70, 20), (95, 125, 40), n)
        if (x, y) in blades: c = mul(c, 1.25)
        return c
    return f

def stone_blocks(W, H, seed, base=(125, 118, 105), bw=64, bh=32):
    nz = fbm(W, seed, 5, 8); rnd = random.Random(seed); tint = {}
    def f(x, y):
        row = y // bh; off = (bw // 2) * (row % 2)
        col = (x + off) // bw
        lx, ly = (x + off) % bw, y % bh
        k = tint.setdefault((row, col % (W // bw)), 0.78 + 0.35 * rnd.random())
        if lx < 2 or ly < 2: return mul(base, 0.35)
        bev = 1.15 if ly < 4 else (0.8 if ly > bh - 4 else 1.0)
        return mul(base, k * bev * (0.7 + 0.5 * nz(x, y)))
    return f

def lamp(W, H, seed):
    def f(x, y):
        cx, cy = (x - W / 2 + 0.5) / (W / 2), (y - H / 2 + 0.5) / (H / 2)
        if max(abs(cx), abs(cy)) > 0.85: return (90, 85, 70)
        r = math.hypot(cx, cy)
        return mix((255, 250, 220), (235, 200, 120), min(1, r))
    return f

def jumppad(W, H, seed):
    def f(x, y):
        cx, cy = x - W / 2 + 0.5, y - H / 2 + 0.5
        if max(abs(cx), abs(cy)) > W / 2 - 4: return (60, 60, 60)
        # chevron arrow pointing to +y (texture "up")
        if abs(cx) < W / 2 - 10 and ((-(cy) + abs(cx)) % 16) < 7: return (255, 220, 40)
        return (40, 35, 30) if ((x + y) // 8) % 2 else (230, 180, 20)
    return f

def plate(W, H, seed):
    nz = fbm(W, seed, 3, 4)
    def f(x, y):
        c = mul((120, 122, 125), 0.85 + 0.25 * nz(x, y))
        lx, ly = x % 16, y % 16
        if (lx - 8) * (lx - 8) / 9 + (ly - 4) ** 2 < 2 or (lx) ** 2 / 9 + (ly - 12) ** 2 < 2: c = mul(c, 1.35)
        if x % 64 == 0 or y % 64 == 0: c = mul(c, 0.5)
        return c
    return f

def door(W, H, seed):
    w = wood(W, H, seed, base=(105, 62, 32), plank=16, vertical=True)
    def f(x, y):
        if x < 4 or x >= W - 4 or y < 4: return (50, 35, 22)
        c = w(x, y)
        if 20 <= y < 24 or H - 28 <= y < H - 24: c = (45, 45, 48)  # iron bands
        if (x - (W - 14)) ** 2 + (y - H // 2) ** 2 < 6: c = (200, 170, 60)
        return c
    return f

def window(W, H, seed):
    def f(x, y):
        if x < 6 or x >= W - 6 or y < 6 or y >= H - 6 or abs(x - W // 2) < 3 or abs(y - H // 2) < 3:
            return (225, 220, 205)
        t = (x + y) / (W + H)
        return mix((140, 170, 200), (40, 60, 95), t)
    return f

def asphalt(W, H, seed):
    nz = fbm(W, seed, 5, 8); rnd = random.Random(seed)
    specks = {(rnd.randrange(W), rnd.randrange(H)): rnd.choice([0.6, 1.5]) for _ in range(W * H // 10)}
    def f(x, y):
        c = mul((72, 72, 74), 0.85 + 0.3 * nz(x, y))
        k = specks.get((x, y))
        return mul(c, k) if k else c
    return f

def leaves(W, H, seed):
    nz = fbm(W, seed, 5, 8); rnd = random.Random(seed)
    blobs = [(rnd.randrange(W), rnd.randrange(H), rnd.randint(3, 7), 0.7 + 0.6 * rnd.random()) for _ in range(140)]
    def f(x, y):
        k = 0.55
        for (bx, by, r, kk) in blobs:
            dx = min(abs(x - bx), W - abs(x - bx)); dy = min(abs(y - by), H - abs(y - by))
            if dx * dx + dy * dy < r * r: k = max(k, kk * (1 - (dx * dx + dy * dy) / (r * r) * 0.4))
        return mix((25, 55, 15), (85, 140, 40), min(1, k * (0.6 + 0.5 * nz(x, y))))
    return f

def bark(W, H, seed):
    nz = fbm(W, seed, 4, 4)
    def f(x, y):
        g = 0.5 + 0.5 * math.sin(x * 0.9 + nz(x * 3, y * 0.3) * 12)
        return mul((95, 70, 45), 0.6 + 0.45 * g)
    return f

def glass(W, H, seed):
    def f(x, y):
        t = (x + y) / (W + H)
        c = mix((150, 175, 195), (70, 95, 120), t)
        if 10 < (x - y) % 64 < 16: c = mix(c, (230, 240, 245), 0.6)
        return c
    return f

def rust(W, H, seed):
    nz = fbm(W, seed, 5, 8); nz2 = fbm(W, seed + 9, 4, 16)
    def f(x, y):
        n = nz(x, y); m = nz2(x, y)
        c = mix((70, 72, 78), (130, 60, 30), min(1, max(0, (n - 0.35) * 2.2)))
        if m > 0.68: c = mix(c, (35, 30, 28), 0.6)          # scorch
        return mul(c, 0.8 + 0.35 * nz(x + 50, y))
    return f

def container(W, H, seed, col):
    nz = fbm(W, seed, 4, 8)
    def f(x, y):
        k = 0.82 + 0.3 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 8))      # corrugation
        c = mul(col, k * (0.88 + 0.2 * nz(x, y)))
        if y < 4 or y >= H - 4: c = mul(col, 0.6)
        if nz(x * 2, y * 2) > 0.72: c = mix(c, (120, 60, 30), 0.5)       # rust spots
        return c
    return f

def concrete(W, H, seed):
    nz = fbm(W, seed, 5, 8); rnd = random.Random(seed)
    pores = {(rnd.randrange(W), rnd.randrange(H)) for _ in range(W * H // 25)}
    def f(x, y):
        c = mul((165, 162, 155), 0.82 + 0.28 * nz(x, y))
        if (x, y) in pores: c = mul(c, 0.7)
        if y in (H // 2, H // 2 + 1): c = (205, 60, 50) if (x // 8) % 2 else (230, 230, 225)   # red/white band
        return c
    return f

def felt(W, H, seed, base):
    nz = fbm(W, seed, 5, 8)
    def f(x, y):
        c = mul(base, 0.85 + 0.25 * nz(x, y))
        if y % 32 < 2: c = mul(c, 0.7)          # overlapping strips of roofing felt
        return c
    return f

TEX = [
    # name, size, recipe, flags, value, allow fullbright
    ("cegla",        128, lambda W, H: brick(W, H, 1), 0, 0, False),
    ("cegla_ciemna", 128, lambda W, H: brick(W, H, 2, base=(105, 48, 36), mortar=(95, 90, 85)), 0, 0, False),
    ("tynk_bez",     128, lambda W, H: plaster_brick_base(W, H, 3, (152, 126, 88)), 0, 0, False),
    ("tynk_zolty",   128, lambda W, H: plaster_brick_base(W, H, 4, (205, 150, 76)), 0, 0, False),
    ("tynk_bialy",   128, lambda W, H: plaster_brick_base(W, H, 5, (200, 200, 196)), 0, 0, False),
    ("tynk_rozowy",  128, lambda W, H: plaster_brick_base(W, H, 6, (200, 150, 140)), 0, 0, False),
    ("drewno",       128, lambda W, H: wood(W, H, 7), 0, 0, False),
    ("deski",        128, lambda W, H: wood(W, H, 8, base=(140, 100, 60), plank=16, vertical=True), 0, 0, False),
    ("dachowka",     128, lambda W, H: roof_tiles(W, H, 9), 0, 0, False),
    ("dachowka_br",  128, lambda W, H: roof_tiles(W, H, 10, base=(120, 75, 50)), 0, 0, False),
    ("lupek",        128, lambda W, H: roof_tiles(W, H, 11, base=(80, 85, 95), tw=16, th=12), 0, 0, False),
    ("bruk",         128, lambda W, H: cobble(W, H, 12), 0, 0, False),
    ("chodnik",      128, lambda W, H: slabs(W, H, 13), 0, 0, False),
    ("trawa",        128, lambda W, H: grass(W, H, 14), 0, 0, False),
    ("kamien",       128, lambda W, H: stone_blocks(W, H, 15), 0, 0, False),
    ("sufit",        64,  lambda W, H: plaster(W, H, 16, (215, 212, 200)), 0, 0, False),
    ("lampa",        32,  lambda W, H: lamp(W, H, 17), 1, 400, True),
    ("skocznia",     64,  lambda W, H: jumppad(W, H, 18), 1, 150, True),
    ("winda",        64,  lambda W, H: plate(W, H, 19), 0, 0, False),
    ("drzwi",        64,  lambda W, H: door(W, H, 20), 0, 0, False),
    ("okno",         64,  lambda W, H: window(W, H, 21), 0, 0, False),
    ("asfalt",       128, lambda W, H: asphalt(W, H, 22), 0, 0, False),
    ("liscie",       64,  lambda W, H: leaves(W, H, 23), 0, 0, False),
    ("kora",         64,  lambda W, H: bark(W, H, 24), 0, 0, False),
    ("szyba",        64,  lambda W, H: glass(W, H, 25), 16, 0, False),
    ("wrak",         64,  lambda W, H: rust(W, H, 26), 0, 0, False),
    ("kontener_n",   64,  lambda W, H: container(W, H, 27, (50, 80, 130)), 0, 0, False),
    ("kontener_c",   64,  lambda W, H: container(W, H, 28, (150, 50, 40)), 0, 0, False),
    ("kontener_z",   64,  lambda W, H: container(W, H, 29, (60, 110, 60)), 0, 0, False),
    ("beton",        64,  lambda W, H: concrete(W, H, 30), 0, 0, False),
    ("papa",         64,  lambda W, H: felt(W, H, 31, (78, 80, 86)), 0, 0, False),
    ("papa_jasna",   64,  lambda W, H: felt(W, H, 32, (165, 165, 160)), 0, 0, False),
]

def build(name, size, recipe, flags, value, bright):
    W = H = size
    f = recipe(W, H)
    rgb = [[f(x, y) for x in range(W)] for y in range(H)]
    mips = []
    cur = rgb
    for m in range(4):
        w, h = W >> m, H >> m
        if m > 0:
            prev = cur
            cur = [[tuple(sum(prev[2 * y + dy][2 * x + dx][i] for dx in (0, 1) for dy in (0, 1)) / 4 for i in range(3))
                    for x in range(w)] for y in range(h)]
        mips.append(bytes(quant(cur[y][x], bright, x, y) for y in range(h) for x in range(w)))
    hdr_size = 100
    offs, o = [], hdr_size
    for m in mips:
        offs.append(o); o += len(m)
    hdr = struct.pack("<32sII4I32sIII", ("miasto/" + name).encode(), W, H, *offs, b"", flags, 0, value)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".wal"), "wb") as fo:
        fo.write(hdr); [fo.write(m) for m in mips]
    return mips[0]

if __name__ == "__main__":
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    for t in TEX:
        if only and t[0] not in only: continue
        build(*t)
        print("ok", t[0])
