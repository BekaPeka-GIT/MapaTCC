"""Hand-drawn facades (no photo pixels) for Narutowicza 31, 33 and the corner house 35 (3 walls).
Layout (window positions as fractions of the facade width, storeys, colours) taken from reference photos.
Writes Quake 2 .wal files in the game palette + PNG previews."""
import random, struct, sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PAL = bytes.fromhex(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")).read().strip())
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "miasto")
PREV = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "podglad")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"

def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

class F:
    """facade canvas; x in fractions of width, z in map units (0 = ground, top = roof line)"""
    def __init__(self, W, H, top, wall):
        self.W, self.H, self.top = W, H, top
        self.img = Image.new("RGB", (W, H), wall); self.d = ImageDraw.Draw(self.img); self.wall = wall
    def X(self, f): return f * self.W
    def Y(self, z): return (1 - z / self.top) * self.H
    def rect(self, f0, f1, z0, z1, col, outline=None):
        self.d.rectangle((self.X(f0), self.Y(z1), self.X(f1), self.Y(z0)), fill=col, outline=outline)
    def window(self, fc, w, z0, z1, arch=False, frame=(232, 230, 222), glass=(62, 78, 96), curtain=False, surround=None):
        x0, x1 = self.X(fc) - w / 2, self.X(fc) + w / 2; y0, y1 = self.Y(z1), self.Y(z0); d = self.d
        if surround: d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 3), fill=surround)
        if arch:
            d.pieslice((x0 - 3, y0 - (x1 - x0) / 2 - 3, x1 + 3, y0 + (x1 - x0) / 2 + 3), 180, 360, fill=sh(frame, 0.85))
            d.pieslice((x0, y0 - (x1 - x0) / 2, x1, y0 + (x1 - x0) / 2), 180, 360, fill=frame)
        d.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=sh(frame, 0.85)); d.rectangle((x0, y0, x1, y1), fill=frame)
        g = 2; xm = (x0 + x1) / 2; ym = y0 + (y1 - y0) * 0.33
        panes = [(x0 + g, y0 + g, xm - 1, ym - 1), (xm + 1, y0 + g, x1 - g, ym - 1), (x0 + g, ym + 1, xm - 1, y1 - g), (xm + 1, ym + 1, x1 - g, y1 - g)]
        for (a, b, c, e) in panes:
            for yy in range(int(b), int(e) + 1):
                t = (yy - b) / max(1, e - b)
                d.line((a, yy, c, yy), fill=tuple(int(glass[i] * (1.3 - 0.5 * t)) for i in range(3)))
            if curtain: d.rectangle((a, b, a + (c - a) * 0.35, e), fill=(225, 222, 214))
        if arch:
            d.pieslice((x0 + g, y0 - (x1 - x0) / 2 + g, x1 - g, y0 + (x1 - x0) / 2 - g), 180, 360, fill=sh(glass, 1.25))
        d.rectangle((x0 - 4, y1 + 1, x1 + 4, y1 + 4), fill=sh(frame, 0.7))     # sill
    def band(self, z, h, col, shadow=True):
        self.d.rectangle((0, self.Y(z + h), self.W, self.Y(z)), fill=col)
        if shadow: self.d.line((0, self.Y(z) + 1, self.W, self.Y(z) + 1), fill=sh(col, 0.5), width=2)
    def brick(self, f0, f1, z0, z1, col=(150, 64, 46), seed=0):
        rnd = random.Random(seed); x0, x1, y0, y1 = int(self.X(f0)), int(self.X(f1)), int(self.Y(z1)), int(self.Y(z0))
        self.d.rectangle((x0, y0, x1, y1), fill=(120, 100, 88))
        for yy in range(y0, y1, 5):
            off = 5 * ((yy // 5) % 2)
            for xx in range(x0 - off, x1, 10):
                self.d.rectangle((max(x0, xx), yy, min(x1, xx + 8), min(y1, yy + 3)), fill=sh(col, 0.8 + 0.35 * rnd.random()))
    def tiles(self, f0, f1, z0, z1, col, seed=0):
        x0, x1, y0, y1 = int(self.X(f0)), int(self.X(f1)), int(self.Y(z1)), int(self.Y(z0))
        for yy in range(y0, y1, 6):
            off = 4 * ((yy // 6) % 2)
            for xx in range(x0 - off, x1, 8):
                self.d.rectangle((max(x0, xx), yy, min(x1, xx + 7), min(y1, yy + 5)), fill=sh(col, 0.85 if (xx // 8) % 3 else 1.08))
                self.d.line((max(x0, xx), yy + 5, min(x1, xx + 7), yy + 5), fill=sh(col, 0.55))
    def dormer(self, fc, w, z0, z1, roof_col, wall, pointed=True):
        x0, x1 = self.X(fc) - w / 2, self.X(fc) + w / 2; y0, y1 = self.Y(z1), self.Y(z0)
        self.d.rectangle((x0, y0, x1, y1), fill=wall)
        if pointed: self.d.polygon([(x0 - 5, y0 + 2), (x1 + 5, y0 + 2), ((x0 + x1) / 2, y0 - (x1 - x0) * 0.45)], fill=roof_col)
        else: self.d.rectangle((x0 - 4, y0 - 6, x1 + 4, y0 + 2), fill=roof_col)
        self.window(fc, w * 0.62, z0 + (z1 - z0) * 0.12, z1 - (z1 - z0) * 0.12)
    def balcony(self, f0, f1, z, flowers=True, col=(45, 130, 75)):
        x0, x1, y = self.X(f0), self.X(f1), self.Y(z); d = self.d
        d.rectangle((x0 - 2, y, x1 + 2, y + 5), fill=(100, 100, 98))
        d.rectangle((x0, y - 18, x1, y), fill=col)
        for k in range(int(x0) + 3, int(x1) - 2, 4): d.line((k, y - 17, k, y - 1), fill=sh(col, 0.65))
        if flowers:
            rnd = random.Random(int(x0 + y))
            for k in range(int(x0), int(x1), 3):
                d.ellipse((k, y - 25 + rnd.randint(0, 3), k + 4, y - 18), fill=rnd.choice([(205, 40, 50), (235, 120, 170), (60, 140, 50), (250, 240, 240)]))
    def door(self, fc, w, z1, col=(110, 62, 40), arch=False, frame=(205, 200, 190)):
        x0, x1 = self.X(fc) - w / 2, self.X(fc) + w / 2; y0, y1 = self.Y(z1), self.H - 1; d = self.d
        d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1), fill=frame)
        if arch: d.pieslice((x0 - 4, y0 - w / 2 - 4, x1 + 4, y0 + w / 2 + 4), 180, 360, fill=frame)
        d.rectangle((x0, y0, x1, y1), fill=col)
        if arch: d.pieslice((x0, y0 - w / 2, x1, y0 + w / 2), 180, 360, fill=sh(col, 1.1))
        d.line(((x0 + x1) / 2, y0 - (w / 2 if arch else 0), (x0 + x1) / 2, y1), fill=sh(col, 0.6), width=2)
        for k in (0.25, 0.6): d.rectangle((x0 + 3, y0 + (y1 - y0) * k, x1 - 3, y0 + (y1 - y0) * k + 2), fill=sh(col, 0.75))
    def shop(self, f0, f1, z0, z1, lattice=False, glass=(55, 66, 78), frame=(70, 58, 48)):
        x0, x1, y0, y1 = self.X(f0), self.X(f1), self.Y(z1), self.Y(z0); d = self.d
        d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1), fill=frame)
        for yy in range(int(y0), int(y1)):
            t = (yy - y0) / max(1, y1 - y0); d.line((x0, yy, x1, yy), fill=tuple(int(glass[i] * (1.35 - 0.5 * t)) for i in range(3)))
        if lattice:                       # diagonal grille, clipped to the opening
            w_, h_ = int(x1 - x0) + 1, int(y1 - y0) + 1
            lat = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ld = ImageDraw.Draw(lat)
            for k in range(-h_, w_, 7):
                ld.line((k, h_, k + h_, 0), fill=(200, 200, 205, 255)); ld.line((k, 0, k + h_, h_), fill=(200, 200, 205, 255))
            self.img.paste(lat, (int(x0), int(y0)), lat)
            d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1), outline=frame, width=3)
    def sign(self, f0, f1, z0, z1, text, bg, fg, outline=None):
        x0, x1, y0, y1 = self.X(f0), self.X(f1), self.Y(z1), self.Y(z0); d = self.d
        d.rectangle((x0, y0, x1, y1), fill=bg, outline=outline or sh(bg, 0.6), width=2)
        s = 30
        while s > 6:
            f = ImageFont.truetype(FB, s); b = d.textbbox((0, 0), text, font=f)
            if b[2] - b[0] <= (x1 - x0) - 8 and b[3] - b[1] <= (y1 - y0) - 4: break
            s -= 1
        d.text(((x0 + x1) / 2 - (b[2] - b[0]) / 2 - b[0], (y0 + y1) / 2 - (b[3] - b[1]) / 2 - b[1]), text, font=f, fill=fg)
    def dish(self, fc, z, r=7):
        x, y = self.X(fc), self.Y(z)
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=(232, 232, 230), outline=(150, 150, 150))
        self.d.line((x, y, x + r + 2, y + 2), fill=(90, 90, 90))
    def noise(self, amt=0.05, seed=1):
        n = Image.effect_noise((self.W, self.H), 35).filter(ImageFilter.GaussianBlur(1.0))
        n2 = Image.effect_noise((max(1, self.W // 8), max(1, self.H // 8)), 55).resize((self.W, self.H), Image.BICUBIC)
        px = self.img.load(); a = n.load(); b = n2.load()
        for y in range(self.H):
            for x in range(self.W):
                k = 1 + ((a[x, y] - 128) / 128) * amt + ((b[x, y] - 128) / 128) * amt
                r, g, bb = px[x, y]; px[x, y] = (min(255, int(r * k)), min(255, int(g * k)), min(255, int(bb * k)))
    def save(self, name):
        self.noise()
        pimg = Image.new("P", (1, 1)); pimg.putpalette(list(PAL[:224 * 3]) + list(PAL[:3]) * 32)
        mips = []
        for m in range(4):
            w, h = self.W >> m, self.H >> m
            r = self.img if m == 0 else self.img.resize((w, h), Image.LANCZOS)
            q = r.quantize(palette=pimg, dither=Image.Dither.FLOYDSTEINBERG if m < 2 else Image.Dither.NONE)
            mips.append(bytes(v if v < 224 else 0 for v in q.tobytes()))
        offs, o = [], 100
        for b in mips: offs.append(o); o += len(b)
        open(os.path.join(OUT, name + ".wal"), "wb").write(struct.pack("<32sII4I32sIII", ("miasto/" + name).encode(), self.W, self.H, *offs, b"", 0, 0, 0) + b"".join(mips))
        p = Image.frombytes("P", (self.W, self.H), mips[0]); p.putpalette(PAL); p.convert("RGB").save(os.path.join(PREV, "prev_%s.png" % name))

# ------------------------------------------------------------ nr 31 (16.6 m, ground + 2 floors + attic, top 336)
def n31():
    wall = (150, 126, 104); mid = (176, 152, 124); roof = (98, 62, 46); brick = (150, 62, 44)
    f = F(512, 416, 336, wall)
    f.rect(0.41, 0.65, 0, 336, mid)                                     # central bay
    f.tiles(0, 0.41, 240, 336, roof, 1); f.tiles(0.65, 1, 240, 336, roof, 2)
    f.rect(0.41, 0.65, 240, 336, mid)
    f.d.polygon([(f.X(0.41), f.Y(330)), (f.X(0.45), f.Y(336) - 2), (f.X(0.61), f.Y(336) - 2), (f.X(0.65), f.Y(330))], fill=sh(mid, 0.9))
    for fc in (0.415, 0.53, 0.645):                                     # brick pilasters on the central bay
        f.brick(fc - 0.012, fc + 0.012, 80, 334, brick, int(fc * 100))
    for fc in (0.15, 0.33): f.dormer(fc, 44, 262, 318, sh(roof, 0.85), wall)
    for fc in (0.70, 0.87): f.dormer(fc, 40, 262, 318, sh(roof, 0.85), wall)
    f.band(238, 5, sh(wall, 0.8))
    for fc in (0.47, 0.59): f.window(fc, 28, 262, 310, arch=True)       # attic windows of the bay
    # 2nd floor
    f.window(0.18, 46, 172, 226); f.window(0.365, 26, 172, 226); f.balcony(0.26, 0.42, 168, True)
    for fc in (0.47, 0.59): f.window(fc, 28, 172, 224); f.brick(fc - 0.04, fc + 0.04, 226, 232, brick)
    f.window(0.69, 28, 172, 226); f.window(0.86, 28, 172, 226)
    # 1st floor
    f.window(0.165, 44, 92, 146, arch=True); f.window(0.355, 28, 92, 146, arch=True); f.balcony(0.25, 0.41, 90, True)
    for fc in (0.47, 0.59): f.window(fc, 28, 92, 144, arch=True); f.brick(fc - 0.04, fc + 0.04, 152, 158, brick)
    f.window(0.69, 28, 92, 146); f.window(0.86, 28, 92, 146); f.balcony(0.80, 0.94, 90, False)
    f.dish(0.43, 210); f.dish(0.75, 205); f.dish(0.92, 185)
    # ground floor: red brick band
    f.brick(0, 1, 0, 80, (156, 66, 48), 7); f.band(80, 4, (180, 90, 70))
    f.shop(0.05, 0.23, 8, 70, glass=(80, 70, 90))
    f.door(0.37, 40, 70, col=(120, 70, 45))
    f.door(0.53, 50, 66, col=(125, 60, 40), arch=True, frame=(175, 85, 62))
    f.shop(0.66, 0.71, 22, 66); f.shop(0.80, 0.86, 22, 66); f.shop(0.89, 0.95, 22, 66)
    f.rect(0.73, 0.78, 40, 58, (40, 60, 140)); f.rect(0.735, 0.775, 44, 50, (200, 205, 220))   # blue plaques by the door
    f.save("n31")

# ------------------------------------------------------------ nr 33 (16.8 m) driving school, cream with red roof
def n33():
    wall = (214, 198, 172); bay = (204, 186, 158); roof = (168, 86, 62)
    f = F(512, 416, 336, wall)
    f.tiles(0, 1, 240, 336, roof, 3)
    f.rect(0.44, 0.66, 0, 300, bay)                                     # central bay (wykusz)
    f.d.chord((f.X(0.47), f.Y(336) - 6, f.X(0.63), f.Y(270)), 180, 360, fill=bay, outline=sh(bay, 0.7))   # curved gable
    f.rect(0.47, 0.63, 240, 300, bay)
    f.window(0.55, 26, 262, 296, arch=True)
    for fc in (0.16, 0.39, 0.70): f.dormer(fc, 46, 262, 318, sh(roof, 0.85), (225, 220, 210), pointed=False)
    f.band(238, 6, sh(wall, 0.82)); f.band(160, 3, sh(wall, 0.88), False)
    for fc, ar in ((0.10, True), (0.23, True), (0.49, False), (0.61, False), (0.75, True), (0.90, True)):
        f.window(fc, 30, 172, 226, arch=ar, curtain=fc < 0.3)
    for fc in (0.08, 0.22, 0.49, 0.61, 0.76, 0.90):
        f.window(fc, 30, 92, 148, curtain=fc in (0.08, 0.76))
    for fc in (0.44, 0.66): f.rect(fc - 0.008, fc + 0.008, 84, 300, sh(bay, 0.8))
    f.rect(0.44, 0.66, 84, 92, sh(bay, 0.75))
    for fc, z in ((0.12, 200), (0.30, 130), (0.52, 205), (0.70, 125), (0.94, 160)): f.dish(fc, z, 8)
    # ground floor: red brick
    f.brick(0, 1, 0, 80, (165, 78, 60), 9); f.band(80, 4, (190, 110, 90))
    f.shop(0.02, 0.24, 6, 62, lattice=True, glass=(90, 80, 70))
    f.sign(0.02, 0.24, 64, 78, "SZKOŁA KIEROWCÓW", (175, 45, 40), (250, 215, 90))
    f.window(0.40, 26, 22, 64, arch=True)
    f.door(0.575, 48, 64, col=(120, 62, 42), arch=True, frame=(175, 95, 75))
    for fc in (0.685, 0.76, 0.84, 0.92): f.window(fc, 24, 22, 62, arch=True)
    f.save("n33")

# ------------------------------------------------------------ nr 35: corner house, 4 floors + attic (top 416)
SAND = (188, 140, 116); SAND2 = (200, 156, 132); GROUND = (196, 192, 184); TILE = (172, 88, 62)
def cornice(f, z):
    f.band(z, 8, (215, 212, 205))
    for k in range(0, f.W, 9): f.d.rectangle((k, f.Y(z) + 1, k + 4, f.Y(z) + 5), fill=(170, 166, 160))

def n35s():                         # Narutowicza side, 14 m
    f = F(320, 384, 416, SAND)
    f.tiles(0, 1, 330, 416, TILE, 4)
    for fc in (0.30, 0.62): f.dormer(fc, 34, 352, 404, sh(TILE, 0.8), (225, 222, 215), pointed=False)
    cornice(f, 322)
    for fc in (0.08, 0.36, 0.66, 0.92): f.rect(fc - 0.025, fc + 0.025, 84, 322, SAND2)          # pilasters
    for z0 in (96, 176, 256):
        for fc in (0.17, 0.27, 0.47, 0.56, 0.78):
            f.window(fc, 22, z0, z0 + 56)
        for fc in (0.17, 0.27, 0.47, 0.56):
            f.rect(fc - 0.035, fc + 0.035, z0 - 14, z0 - 4, sh(SAND, 0.82))                         # ornamental panels
    f.rect(0, 1, 0, 84, GROUND); cornice(f, 80); f.band(86, 3, (230, 228, 222), False)
    f.window(0.15, 30, 22, 66); f.window(0.29, 30, 22, 66)
    f.shop(0.43, 0.57, 6, 70, lattice=True)
    f.sign(0.43, 0.57, 56, 70, "MULTI-OFFICE", (30, 45, 100), (240, 240, 240))
    f.window(0.72, 30, 22, 66)
    x0, x1 = f.X(0.91) - 22, f.X(0.91) + 22
    f.d.polygon([(x0 - 8, f.Y(76)), (x1 + 8, f.Y(76)), ((x0 + x1) / 2, f.Y(100))], fill=(222, 220, 214), outline=(150, 148, 142))
    f.d.ellipse(((x0 + x1) / 2 - 7, f.Y(94), (x0 + x1) / 2 + 7, f.Y(80)), fill=(70, 60, 60), outline=(240, 240, 240))
    f.door(0.91, 44, 70, col=(118, 70, 48))
    f.save("n35s")

def n35r():                         # chamfered corner with the bay window, 6.8 m
    f = F(128, 320, 416, SAND)
    f.tiles(0, 1, 330, 416, TILE, 5)
    f.d.polygon([(f.X(0.2), f.Y(330)), (f.X(0.8), f.Y(330)), (f.X(0.5), f.Y(412))], fill=sh(TILE, 0.9))
    cornice(f, 322)
    for z0 in (176, 256): f.window(0.32, 22, z0, z0 + 56); f.window(0.68, 22, z0, z0 + 56)
    f.rect(0.08, 0.92, 90, 160, SAND2)                                  # bay window box
    f.d.line((f.X(0.08), f.Y(90) + 2, f.X(0.92), f.Y(90) + 2), fill=sh(SAND, 0.5), width=3)
    f.window(0.32, 20, 100, 150); f.window(0.68, 20, 100, 150)
    f.tiles(0.06, 0.94, 160, 172, TILE, 6)
    f.rect(0, 1, 0, 84, GROUND); cornice(f, 80)
    f.shop(0.1, 0.9, 6, 70, lattice=True)
    f.sign(0.5, 0.95, 40, 60, "SPRZEDAM", (245, 205, 40), (40, 30, 20))
    f.save("n35r")

def n35e():                         # side street, 10.1 m, central semicircular gable
    f = F(256, 416, 416, SAND)
    f.tiles(0, 1, 330, 416, TILE, 7)
    f.d.chord((f.X(0.28), f.Y(416), f.X(0.72), f.Y(330) + 40), 180, 360, fill=SAND2, outline=(225, 222, 215))
    f.rect(0.28, 0.72, 330, 352, SAND2)
    f.d.ellipse((f.X(0.5) - 9, f.Y(398), f.X(0.5) + 9, f.Y(380)), fill=(70, 60, 60), outline=(235, 235, 235), width=2)
    f.window(0.40, 20, 336, 372); f.window(0.60, 20, 336, 372)
    cornice(f, 322)
    for fc in (0.05, 0.95): f.rect(fc - 0.04, fc + 0.04, 84, 322, SAND2)
    for z0 in (96, 176, 256):
        for fc in (0.16, 0.30, 0.70, 0.84): f.window(fc, 22, z0, z0 + 56)
        for fc in (0.16, 0.30, 0.70, 0.84): f.rect(fc - 0.045, fc + 0.045, z0 - 14, z0 - 4, sh(SAND, 0.82))
    f.window(0.45, 18, 176, 232); f.window(0.55, 18, 176, 232)
    f.rect(0.36, 0.64, 240, 252, (212, 208, 200)); f.tiles(0.34, 0.66, 252, 262, TILE, 8)      # balcony with tiled canopy
    for k in range(9): f.rect(0.37 + k * 0.03, 0.38 + k * 0.03, 160, 176, (200, 196, 188))
    f.window(0.45, 18, 256, 312); f.window(0.55, 18, 256, 312)
    f.rect(0, 1, 0, 84, GROUND); cornice(f, 80)
    for fc in (0.20, 0.38, 0.62, 0.80): f.window(fc, 26, 22, 66)
    f.sign(0.03, 0.11, 20, 56, "L", (30, 80, 170), (255, 255, 255))
    f.save("n35e")

if __name__ == "__main__":
    n31(); n33(); n35s(); n35r(); n35e(); print("ok")
