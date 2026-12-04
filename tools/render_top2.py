"""Top-view renderer. Needs /tmp/topview.pkl dumped by an instrumented run of gen_grudziadz.py (prism footprints,
buildings, entities, stair shafts); call render(x0m, x1m, y0m, y1m, px_per_unit, grid_m, out_png, title)."""
import pickle, math, re, sys
from PIL import Image, ImageDraw, ImageFont
d = pickle.load(open('/tmp/topview.pkl', 'rb'))
U = 25.0; LEVEL = 80
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def render(x0m, x1m, y0m, y1m, S, cell_m, out, title, labels=True):
    X0, X1, Y0, Y1 = x0m * U, x1m * U, y0m * U, y1m * U
    ML, MT = 60, 70
    W, H = int((X1 - X0) * S) + ML + 20, int((Y1 - Y0) * S) + MT + 20
    im = Image.new('RGB', (W, H), (236, 233, 222)); dr = ImageDraw.Draw(im, 'RGBA')
    fx = lambda x: ML + (x - X0) * S; fy = lambda y: MT + (Y1 - y) * S
    P = lambda q: (fx(q[0]), fy(q[1]))
    ground = {"miasto/asfalt": (88, 88, 92), "miasto/chodnik": (190, 188, 182), "miasto/bruk": (150, 138, 124), "miasto/trawa": (120, 165, 90)}
    rec = d['rec']
    def inview(poly): return any(X0 - 200 < q[0] < X1 + 200 and Y0 - 200 < q[1] < Y1 + 200 for q in poly)
    # 1) ground layers
    for poly, z1, z2, side, top in sorted(rec, key=lambda r: r[2]):
        if z2 <= 4 and z1 >= 0 and (top or side) in ground and inview(poly):
            dr.polygon([P(q) for q in poly], fill=ground[top or side])
    # 2) buildings (footprint)
    for t, p in d['polys']:
        if inview(p): dr.polygon([P(q) for q in p], fill=(222, 204, 178), outline=(120, 90, 60))
    # 3) everything standing on the ground up to the ground-floor ceiling (walls with door gaps, furniture, cover, stairs)
    col = {"miasto/drewno": (140, 90, 45), "miasto/papa": (45, 45, 45), "miasto/monitor": (40, 140, 255), "miasto/kontener_n": (40, 70, 170),
           "miasto/kontener_c": (190, 50, 40), "miasto/kontener_z": (50, 140, 60), "miasto/deski": (190, 140, 80), "miasto/beton": (125, 125, 125), "miasto/cegla": (170, 70, 50), "miasto/cegla_ciemna": (120, 50, 40),
           "miasto/szyba": (150, 200, 225), "miasto/kamien": (95, 90, 85), "e1u1/metal2_1": (80, 80, 90), "miasto/kora": (90, 60, 30),
           "miasto/wrak": (100, 70, 60), "miasto/szyld_tcc": (0, 180, 255), "miasto/napis_tcc": (230, 200, 40)}
    for poly, z1, z2, side, top in sorted(rec, key=lambda r: r[2]):
        if not inview(poly) or z2 <= 4 or z1 >= 70: continue
        if side.startswith("miasto/f_") or side.startswith("miasto/n2") or side.startswith("miasto/n3") or side == "miasto/tynk_bialy" or side.startswith("miasto/cegla_x"):
            if z1 <= 4 and z2 >= 60: dr.polygon([P(q) for q in poly], fill=(70, 50, 35))       # ground-floor walls
            continue
        if side == "miasto/liscie": continue
        c = col.get(side)
        if c: dr.polygon([P(q) for q in poly], fill=c)
    # tree crowns
    for poly, z1, z2, side, top in rec:
        if side == "miasto/liscie" and inview(poly) and z1 > 100:
            dr.polygon([P(q) for q in poly], fill=(60, 140, 60, 110))
    # grid
    f = ImageFont.truetype(FR, 12 if S < 1 else 14); fb = ImageFont.truetype(FB, 13 if S < 1 else 16)
    cell = cell_m * U
    cols = []
    k = 0
    xg = math.floor(X0 / cell) * cell
    while xg <= X1:
        if xg >= X0: dr.line((fx(xg), MT, fx(xg), H - 20), fill=(60, 60, 200, 90))
        if xg + cell / 2 >= X0 and xg + cell / 2 <= X1:
            name = (chr(65 + k // 26 - 1) if k >= 26 else "") + chr(65 + k % 26); dr.text((fx(xg + cell / 2) - 6, MT - 22), name, font=fb, fill=(40, 40, 160)); k += 1
        xg += cell
    j = 1; yg = math.ceil(Y1 / cell) * cell
    while yg >= Y0:
        if yg <= Y1: dr.line((ML, fy(yg), W - 20, fy(yg)), fill=(60, 60, 200, 90))
        if Y0 <= yg - cell / 2 <= Y1: dr.text((8, fy(yg - cell / 2) - 8), str(j), font=fb, fill=(40, 40, 160)); j += 1
        yg -= cell
    # building numbers
    if labels:
        for t, p in d['polys']:
            if not inview(p): continue
            cx = sum(q[0] for q in p) / len(p); cy = sum(q[1] for q in p) / len(p)
            if not (X0 < cx < X1 and Y0 < cy < Y1): continue
            nm = t.get("addr:housenumber") or ("KLUB TCC" if t.get("name", "").startswith("Klub") else "")
            if nm: dr.text((fx(cx) - 4 * len(nm), fy(cy) - 7), nm, font=fb, fill=(30, 20, 10))
    # stairs
    for cx, cy, top, num in d['shafts']:
        if X0 < cx < X1 and Y0 < cy < Y1:
            dr.ellipse((fx(cx) - 70 * S, fy(cy) - 70 * S, fx(cx) + 70 * S, fy(cy) + 70 * S), outline=(255, 140, 0), width=3)
            dr.text((fx(cx) + 72 * S, fy(cy) - 6), "schody", font=f, fill=(200, 100, 0))
    # entities
    for m in re.finditer(r'\{([^}]*)\}', d['ents']):
        kv = dict(re.findall(r'"([^"]*)"\s+"([^"]*)"', m.group(1)))
        cn = kv.get('classname', ''); o = list(map(float, kv.get('origin', '0 0 0').split()))
        if not (X0 < o[0] < X1 and Y0 < o[1] < Y1): continue
        x, y = fx(o[0]), fy(o[1])
        if cn.startswith('info_player'):
            a = math.radians(float(kv.get('angle', 0)))
            dr.polygon([(x + 9 * math.cos(a), y - 9 * math.sin(a)), (x + 7 * math.cos(a + 2.5), y - 7 * math.sin(a + 2.5)), (x + 7 * math.cos(a - 2.5), y - 7 * math.sin(a - 2.5))], fill=(0, 200, 0), outline=(0, 90, 0))
        elif cn.startswith('weapon_'):
            dr.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(230, 0, 0), outline=(90, 0, 0)); dr.text((x + 8, y - 7), cn[7:], font=f, fill=(170, 0, 0))
        elif cn.startswith(('ammo_', 'item_')):
            dr.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(255, 200, 0), outline=(120, 90, 0))
    # legend + title + north + scale
    dr.rectangle((0, 0, W, 36), fill=(255, 255, 255, 230)); dr.text((10, 8), title, font=ImageFont.truetype(FB, 18), fill=(0, 0, 0))
    lg = [((222, 204, 178), "budynek"), ((70, 50, 35), "ściany parteru / drzwi"), ((88, 88, 92), "jezdnia"), ((190, 188, 182), "chodnik"),
          ((255, 140, 0), "schody na dach"), ((230, 0, 0), "broń (na dachu)"), ((0, 200, 0), "start gracza"), ((255, 200, 0), "amunicja/apteczki"),
          ((125, 125, 125), "barykady/beton"), ((190, 50, 40), "kontenery")]
    lx = W - 205; ly = 44
    dr.rectangle((lx - 8, ly - 6, W - 6, ly + len(lg) * 18 + 4), fill=(255, 255, 255, 220), outline=(120, 120, 120))
    for i, (c, tx) in enumerate(lg):
        dr.rectangle((lx, ly + i * 18, lx + 12, ly + i * 18 + 12), fill=c); dr.text((lx + 18, ly + i * 18 - 2), tx, font=f, fill=(0, 0, 0))
    sx = ML + 10; sy = H - 14; dr.line((sx, sy, sx + 5 * U * S, sy), fill=(0, 0, 0), width=4); dr.text((sx + 5 * U * S + 6, sy - 9), "5 m", font=f, fill=(0, 0, 0))
    dr.polygon([(W - 230, 44), (W - 238, 64), (W - 222, 64)], fill=(0, 0, 0)); dr.text((W - 236, 66), "N", font=fb, fill=(0, 0, 0))
    im.save(out); print(out, im.size)

