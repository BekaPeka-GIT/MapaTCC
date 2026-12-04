"""Hand-drawn (procedural) facades for Narutowicza 27, 31, 33 -> Quake 2 .wal (512x368).
Texture rows: ground floor = bottom 88 px, each upper storey 88 px, top 104 px = attic/roof band."""
import os, random, struct, sys
from PIL import Image, ImageDraw, ImageFilter

W, H = 512, 368
FLOOR = 88
PAL = bytes.fromhex(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")).read().strip())
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "miasto")

def noise_layer(img, amt, seed, blur=1.2):
    rnd = random.Random(seed)
    n = Image.effect_noise((W, H), 40).filter(ImageFilter.GaussianBlur(blur))
    n2 = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC)
    px = img.load(); a = n.load(); b = n2.load()
    for y in range(H):
        for x in range(W):
            k = 1 + ((a[x, y] - 128) / 128) * amt + ((b[x, y] - 128) / 128) * amt * 0.8
            r, g, bb = px[x, y]
            px[x, y] = (int(min(255, r * k)), int(min(255, g * k)), int(min(255, bb * k)))

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def window(d, x, y, w, h, frame=(232, 230, 222), glass=(70, 85, 100), arch=False, curtains=False):
    d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill=shade(frame, 0.85))
    if arch:
        d.pieslice((x - 3, y - w // 2 - 3, x + w + 3, y + w // 2 + 3), 180, 360, fill=shade(frame, 0.85))
        d.pieslice((x, y - w // 2, x + w, y + w // 2), 180, 360, fill=frame)
    d.rectangle((x, y, x + w, y + h), fill=frame)
    gx = 3
    for (x0, x1) in ((x + gx, x + w // 2 - 1), (x + w // 2 + 2, x + w - gx)):
        for (y0, y1) in ((y + gx, y + h // 3), (y + h // 3 + 3, y + h - gx)):
            for yy in range(y0, y1 + 1):
                t = (yy - y0) / max(1, y1 - y0)
                d.line((x0, yy, x1, yy), fill=tuple(int(glass[i] * (1.25 - 0.45 * t)) for i in range(3)))
            if curtains:
                d.rectangle((x0, y0, x0 + (x1 - x0) // 3, y1), fill=(225, 222, 215))
    if arch:
        d.pieslice((x + gx, y - w // 2 + gx, x + w - gx, y + w // 2 - gx), 180, 360, fill=shade(glass, 1.2))
    d.rectangle((x - 5, y + h + 2, x + w + 5, y + h + 6), fill=shade(frame, 0.75))   # sill

def pediment_tri(d, x, y, w, col):
    d.polygon([(x - 6, y), (x + w + 6, y), (x + w // 2, y - 16)], fill=shade(col, 1.12), outline=shade(col, 0.6))
    d.line((x - 6, y + 1, x + w + 6, y + 1), fill=shade(col, 0.55), width=2)

def pediment_arch(d, x, y, w, col):
    d.chord((x - 6, y - 16, x + w + 6, y + 14), 180, 360, fill=shade(col, 1.12), outline=shade(col, 0.6))
    for k in range(5):
        cx = x + w // 2
        d.line((cx, y - 1, cx + (k - 2) * (w // 6), y - 10), fill=shade(col, 0.75))
    d.line((x - 6, y + 1, x + w + 6, y + 1), fill=shade(col, 0.55), width=2)

def cornice(d, y, col, h=6):
    d.rectangle((0, y, W, y + h), fill=shade(col, 1.15))
    d.line((0, y + h, W, y + h), fill=shade(col, 0.55), width=2)

def rustication(d, y0, y1, col):
    d.rectangle((0, y0, W, y1), fill=col)
    for yy in range(y0 + 10, y1, 11):
        d.line((0, yy, W, yy), fill=shade(col, 0.68), width=2)

def brick_area(d, x0, y0, x1, y1, col=(150, 62, 44)):
    rnd = random.Random(x0 * 7 + y0)
    for yy in range(y0, y1, 6):
        off = 6 * ((yy // 6) % 2)
        for xx in range(x0 - off, x1, 12):
            c = shade(col, 0.8 + 0.35 * rnd.random())
            d.rectangle((max(x0, xx), yy, min(x1, xx + 10), min(y1, yy + 4)), fill=c)
    # mortar lines are the gaps (background)

def roof_band(d, y0, y1, col, dormers, wall_col):
    for yy in range(y0, y1, 8):
        off = 6 * ((yy // 8) % 2)
        for xx in range(-off, W, 12):
            d.rectangle((xx, yy, xx + 11, yy + 7), fill=shade(col, 0.9 if (xx // 12) % 3 else 1.05))
            d.line((xx, yy + 7, xx + 11, yy + 7), fill=shade(col, 0.55))
    for dx in dormers:
        d.rectangle((dx - 22, y0 + 26, dx + 22, y1), fill=wall_col)
        d.polygon([(dx - 28, y0 + 28), (dx + 28, y0 + 28), (dx, y0 + 2)], fill=shade(col, 0.8))
        window(d, dx - 13, y0 + 38, 26, 30)

def door_arch(d, x, w, col=(115, 70, 45), frame=(200, 195, 185)):
    y1 = H - 2; y0 = H - 74
    d.rectangle((x - 4, y0 - 4, x + w + 4, y1), fill=frame)
    d.pieslice((x - 4, y0 - w // 2 - 4, x + w + 4, y0 + w // 2 + 4), 180, 360, fill=frame)
    d.rectangle((x, y0, x + w, y1), fill=col)
    d.pieslice((x, y0 - w // 2, x + w, y0 + w // 2), 180, 360, fill=shade(col, 1.1))
    d.line((x + w // 2, y0 - w // 2, x + w // 2, y1), fill=shade(col, 0.6), width=2)

def shop(d, x, w, sign=None, glass=(55, 65, 75)):
    y0 = H - 70
    d.rectangle((x - 3, y0 - 3, x + w + 3, H - 6), fill=(60, 50, 40))
    for yy in range(y0, H - 8):
        t = (yy - y0) / 60
        d.line((x, yy, x + w, yy), fill=tuple(int(glass[i] * (1.3 - 0.5 * t)) for i in range(3)))
    d.line((x + w // 2, y0, x + w // 2, H - 8), fill=(60, 50, 40), width=2)
    if sign:
        d.rectangle((x, y0 - 18, x + w, y0 - 6), fill=sign)

def balcony(d, x, y, w, flowers=True):
    d.rectangle((x, y, x + w, y + 4), fill=(110, 110, 105))
    d.rectangle((x + 2, y - 16, x + w - 2, y), fill=(40, 120, 60))
    for k in range(x + 4, x + w - 4, 5):
        d.line((k, y - 15, k, y - 1), fill=(25, 80, 40))
    if flowers:
        rnd = random.Random(x + y)
        for k in range(x + 2, x + w - 2, 3):
            d.ellipse((k, y - 22 + rnd.randint(0, 3), k + 4, y - 16), fill=rnd.choice([(200, 40, 50), (230, 120, 160), (60, 140, 50)]))

def finalize(img, name, seed, amt=0.07):
    noise_layer(img, amt, seed)
    pimg = Image.new("P", (1, 1)); pimg.putpalette(list(PAL[:224 * 3]) + list(PAL[:3]) * 32)
    mips = []
    for m in range(4):
        w, h = W >> m, H >> m
        r = img if m == 0 else img.resize((w, h), Image.LANCZOS)
        q = r.quantize(palette=pimg, dither=Image.Dither.FLOYDSTEINBERG if m < 2 else Image.Dither.NONE)
        mips.append(bytes(v if v < 224 else 0 for v in q.tobytes()))
    offs, o = [], 100
    for b in mips: offs.append(o); o += len(b)
    open("%s/%s.wal" % (OUT, name), "wb").write(struct.pack("<32sII4I32sIII", ("miasto/" + name).encode(), W, H, *offs, b"", 0, 0, 0) + b"".join(mips))
    p = Image.frombytes("P", (W, H), mips[0]); p.putpalette(PAL); p.convert("RGB").save(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "podglad"), "prev_%s.png" % name))

FL = [H - FLOOR, H - 2 * FLOOR, H - 3 * FLOOR]   # tops of ground, 1st, 2nd floor

# ---------------- nr 27: light beige tenement, rusticated ground floor, arched door + arched windows
def n27():
    base = (205, 185, 158)
    img = Image.new("RGB", (W, H), base); d = ImageDraw.Draw(img)
    rustication(d, FL[0], H, (185, 178, 165))
    cornice(d, FL[0] - 6, base)
    cornice(d, 14, base, 10)
    axes = [40 + i * 72 for i in range(7)]
    for i, ax in enumerate(axes):
        if i in (1, 5): door_arch(d, ax - 4, 40) if i == 1 else None
        if i == 1: continue
        window(d, ax, FL[0] + 22, 28, 50, frame=(225, 222, 212), arch=True)
        for f, (yy, ped) in enumerate(((FL[1] + 22, pediment_tri), (FL[2] + 22, pediment_arch))):
            window(d, ax, yy, 28, 52)
            (pediment_tri if (i % 2 == 0) == (f == 0) else pediment_arch)(d, ax, yy - 6, 28, base)
    for i, ax in enumerate(axes):
        if i == 1: continue
        window(d, ax + 2, 36, 24, 40)
    for ax in (axes[3] - 40, axes[3] + 68):      # pilasters around the middle
        d.rectangle((ax, 24, ax + 8, FL[0] - 6), fill=shade(base, 1.08))
    for i, ax in enumerate(axes):
        if i == 1: continue
        d.rectangle((ax - 2, FL[0] + 4, ax + 30, FL[0] + 18), fill=shade(base, 0.92))
    finalize(img, "n27", 27)

# ---------------- nr 31: brown roof with dormers, central brick-pilaster bay, green flower balconies, red ground floor
def n31():
    wall = (178, 150, 120); brick = (150, 62, 44)
    img = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(img)
    roof_band(d, 0, 92, (110, 58, 40), [70, 150, 380, 450], wall)
    # central tall bay with brick pilasters and gable
    bx0, bx1 = 196, 330
    d.rectangle((bx0, 0, bx1, H), fill=(200, 175, 150))
    d.polygon([(bx0, 20), (bx1, 20), (bx1 - 20, 0), (bx0 + 20, 0)], fill=(200, 175, 150))
    for px in (bx0, bx0 + 62, bx1 - 10):
        brick_area(d, px, 0, px + 10, H - FLOOR, brick)
    # ground floor red/brick band
    d.rectangle((0, FL[0], W, H), fill=(165, 75, 55))
    brick_area(d, 0, FL[0], W, H, (160, 70, 50))
    cornice(d, FL[0] - 6, wall)
    shop(d, 34, 92, sign=(200, 180, 120), glass=(150, 90, 110))
    door_arch(d, 236, 50, col=(120, 60, 40), frame=(170, 80, 60))
    shop(d, 360, 52); shop(d, 430, 52)
    for f, yy in enumerate((FL[1] + 20, FL[2] + 20)):
        for ax in (40, 112, 360, 432):
            window(d, ax, yy, 30, 52, arch=(f == 0 and ax >= 360))
        for ax in (bx0 + 22, bx0 + 84):
            window(d, ax, yy, 26, 52, arch=True)
    balcony(d, 100, FL[1] + 86, 60); balcony(d, 100, FL[2] + 86, 60, flowers=False)
    balcony(d, 420, FL[1] + 86, 56)
    for ax in (bx0 + 22, bx0 + 84):
        window(d, ax, 40, 26, 40, arch=True)
    finalize(img, "n31", 31)

# ---------------- nr 33: cream tenement, red roof with dormers, brick ground floor with a shop
def n33():
    wall = (222, 214, 196)
    img = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(img)
    roof_band(d, 0, 90, (165, 75, 55), [120, 256, 392], wall)
    d.rectangle((0, FL[0], W, H), fill=(160, 70, 50))
    brick_area(d, 0, FL[0], W, H, (155, 66, 46))
    cornice(d, FL[0] - 6, wall)
    for ax in range(30, W - 30, 78):
        for yy in (FL[1] + 20, FL[2] + 20):
            window(d, ax, yy, 30, 54, curtains=(ax // 78) % 2 == 0)
    shop(d, 60, 96, sign=(230, 200, 60))
    door_arch(d, 236, 42, col=(110, 60, 40), frame=(180, 90, 70))
    shop(d, 330, 60); window(d, 430, H - 72, 30, 50, arch=True)
    for ax in (150, 400):
        d.ellipse((ax, FL[1] + 2, ax + 18, FL[1] + 20), fill=(235, 235, 235), outline=(150, 150, 150))   # satellite dishes
    finalize(img, "n33", 33)

n27(); n31(); n33()
print("ok")
