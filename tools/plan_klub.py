"""Planning drawing of the TCC computer club (game units: 25 = 1 m). Layout data is shared with the generator."""
import math, json, sys
from PIL import Image, ImageDraw, ImageFont
U = 25.0
# room interior (rectangle): v = west->east, u = north->south
V0, V1, U0, U1 = 10, 126, 13, 174
WALL = 10
DOOR = (122, 174)                       # door on the west wall (u range), at A7
LAYOUT = {
  # desk rectangle (u0, u1, v0, v1); wall = side where the monitor stands (N, E, or S = against the fence)
  "stations": [
    dict(desk=(U0, U0 + 24, 11, 41), wall="N"),                  # north wall, A/B1
    dict(desk=(U0, U0 + 24, 63, 93), wall="N"),                  # north wall, C/D1
    dict(desk=(U0, U0 + 24, 96, V1), wall="N"),                  # north wall, E1
    dict(desk=(56, 86, V1 - 24, V1), wall="E"),                  # east wall, E3
    dict(desk=(92, 120, V1 - 24, V1), wall="E"),                 # east wall, E4/5
    dict(desk=(74, 92, V0, 32), wall="S", small=True),           # against the fence, A4 (smaller)
    dict(desk=(74, 92, 33, 54), wall="S", small=True),           # against the fence, B/C4 (smaller)
  ],
  "fence": [(92, V0), (92, 55)],                       # raised: from the west wall to the pillar
  "pillar": (86, 98, 55, 67),                          # at the end of the fence
  "bar": dict(u0=134, v0=75, v1=V1, depth=10, r=14),   # lowered; arc in the D corner, way in at D7
}
def chair_of(st):
    """chair rectangle in front of the desk (opposite the monitor)"""
    u0, u1, v0, v1 = st["desk"]; c = 5 if st.get("small") else 6; gap = 6
    vc, uc = (v0 + v1) / 2, (u0 + u1) / 2
    if st["wall"] == "N": return (u1 + gap, u1 + gap + 2 * c, vc - c, vc + c)
    if st["wall"] == "S": return (u0 - gap - 2 * c, u0 - gap, vc - c, vc + c)
    return (uc - c, uc + c, v0 - gap - 2 * c, v0 - gap)

if __name__ == "__main__":
    out = sys.argv[1]
    S = 95 / U; ML, MT = 130, 120
    W = ML + int(5.6 * 95) + 330; H = MT + int(7.6 * 95) + 80
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    fb = ImageFont.truetype(FB, 20); fs = ImageFont.truetype(FR, 15); ft = ImageFont.truetype(FB, 22); fl = ImageFont.truetype(FB, 14)
    X = lambda v: ML + v * S; Y = lambda u: MT + u * S
    R = lambda u0, u1, v0, v1, c: d.rectangle((X(v0), Y(u0), X(v1), Y(u1)), fill=c)
    floor, wallc = (252, 243, 225), (90, 70, 50)
    R(U0 - WALL, U1 + WALL, V0 - WALL, V1 + WALL, wallc); R(U0, U1, V0, V1, floor)
    R(DOOR[0], DOOR[1], V0 - WALL - 1, V0, floor)
    for i in range(0, 7): d.line((X(i * U), MT - 8, X(i * U), Y(U1 + WALL) + 8), fill=(160, 160, 210), width=1)
    for j in range(0, 9): d.line((ML - 8, Y(j * U), X(V1 + WALL) + 8, Y(j * U)), fill=(160, 160, 210), width=1)
    for i, c in enumerate("ABCDEF"): d.text((X(i * U + U / 2) - 7, MT - 38), c, font=fb, fill=(40, 40, 150))
    for j in range(8): d.text((ML - 40, Y(j * U + U / 2) - 12), str(j + 1), font=fb, fill=(40, 40, 150))
    wood, top, dark, scr, chair = (150, 100, 50), (185, 135, 75), (50, 50, 50), (60, 140, 255), (50, 70, 170)
    for st in LAYOUT["stations"]:
        u0, u1, v0, v1 = st["desk"]; R(u0, u1, v0, v1, wood)
        R(*chair_of(st), chair)
        if st["wall"] == "N":   R(u0 + 2, u0 + 6, v0 + 5, v1 - 5, dark); R(u0 + 6, u0 + 8, v0 + 6, v1 - 6, scr); R(u0 + 12, u0 + 18, v0 + 8, v1 - 8, dark)
        elif st["wall"] == "S": R(u1 - 6, u1 - 2, v0 + 4, v1 - 4, dark); R(u1 - 8, u1 - 6, v0 + 5, v1 - 5, scr); R(u1 - 14, u1 - 10, v0 + 6, v1 - 6, dark)
        else:                   R(u0 + 5, u1 - 5, v1 - 6, v1 - 2, dark); R(u0 + 6, u1 - 6, v1 - 8, v1 - 6, scr); R(u0 + 8, u1 - 8, v1 - 18, v1 - 12, dark)
    (fu0, fv0), (fu1, fv1) = LAYOUT["fence"]
    d.line((X(fv0), Y(fu0), X(fv1), Y(fu1)), fill=(200, 30, 30), width=5)
    for k in range(int(fv0), int(fv1), 8): d.line((X(k), Y(fu0) - 6, X(k), Y(fu0) + 6), fill=(200, 30, 30), width=2)
    R(*LAYOUT["pillar"], (130, 130, 130))
    b = LAYOUT["bar"]; u0, v0, v1, dp, r = b["u0"], b["v0"], b["v1"], b["depth"], b["r"]
    R(u0, u0 + dp, v0 + r, v1, wood); R(u0 + 2, u0 + dp - 2, v0 + r, v1, top)
    cx, cy = X(v0 + r), Y(u0 + r)
    d.pieslice((cx - r * S, cy - r * S, cx + r * S, cy + r * S), 180, 270, fill=wood)
    d.pieslice((cx - (r - dp) * S, cy - (r - dp) * S, cx + (r - dp) * S, cy + (r - dp) * S), 180, 270, fill=floor)
    R(u0 + 3, u0 + dp - 3, v1 - 28, v1 - 16, dark)
    R(u0 + dp + 4, U1, v1 - 6, v1, wood)
    cols = [(205, 50, 50), (50, 160, 70), (150, 200, 220), (50, 70, 170)]
    for k, uu in enumerate(range(int(u0 + dp + 8), int(U1 - 6), 8)): R(uu, uu + 3, v1 - 5, v1 - 2, cols[k % 4])
    d.text((X(v0 + 22), Y(u0 + 22)), "BAR", font=fb, fill=(120, 70, 20))
    # way in for the barman: from the room (C6) diagonally into D7, between the arc and the south wall
    ax0, ay0, ax1, ay1 = X(v0 - 14), Y(u0 + 6), X(v0 + 8), Y(u0 + r + 14)
    d.line((ax0, ay0, ax1, ay1), fill=(0, 150, 0), width=4)
    ang = math.atan2(ay1 - ay0, ax1 - ax0)
    d.polygon([(ax1 + 6 * math.cos(ang), ay1 + 6 * math.sin(ang)), (ax1 - 10 * math.cos(ang) + 7 * math.sin(ang), ay1 - 10 * math.sin(ang) - 7 * math.cos(ang)),
               (ax1 - 10 * math.cos(ang) - 7 * math.sin(ang), ay1 - 10 * math.sin(ang) + 7 * math.cos(ang))], fill=(0, 150, 0))
    d.text((X(v0 - 30), Y(U1 - 12)), "wejście za bar (D7)", font=fl, fill=(0, 120, 0))
    px0, py0 = X(67), Y(98); px1, py1 = X(75), Y(134)
    d.line((px0, py0, px1, py1), fill=(0, 120, 255), width=3)
    d.text((X(26), Y(104)), "przejście\n~1,45 m", font=fl, fill=(0, 90, 200))
    du = (DOOR[0] + DOOR[1]) / 2
    d.line((X(-48), Y(du), X(-6), Y(du)), fill=(220, 0, 0), width=6); d.polygon([(X(-4), Y(du)), (X(-18), Y(du) - 11), (X(-18), Y(du) + 11)], fill=(220, 0, 0))
    d.text((X(-58), Y(du) + 16), "WEJŚCIE", font=fs, fill=(200, 0, 0))
    d.text((8, Y(du) - 110), "PODWÓRKO\n(od bramy\nnr 29)", font=fs, fill=(90, 90, 90))
    d.text((X(14), Y(95)), "płotek", font=fl, fill=(200, 30, 30))
    d.text((14, 14), "Klub Komputerowy TCC – plan v6 (do akceptacji)", font=ft, fill=(0, 0, 0))
    xl = X(V1 + WALL) + 40
    d.polygon([(xl + 20, MT - 30), (xl + 10, MT), (xl + 30, MT)], fill=(0, 0, 0)); d.text((xl + 14, MT + 2), "N", font=fb, fill=(0, 0, 0))
    lg = [(chair, "krzesło"), (wood, "biurko / lada baru"), (top, "blat lady"), (scr, "ekran monitora"), (dark, "monitor / klawiatura / kasa"), ((130, 130, 130), "słup"), ((200, 30, 30), "płotek"), (wallc, "ściana")]
    for n_, (c, tx) in enumerate(lg):
        y0 = MT + 50 + n_ * 28; d.rectangle((xl, y0, xl + 18, y0 + 18), fill=c); d.text((xl + 28, y0), tx, font=fs, fill=(0, 0, 0))
    d.line((xl, MT + 300, xl + 95, MT + 300), fill=(0, 0, 0), width=4); d.text((xl, MT + 306), "1 m (1 kratka)", font=fs, fill=(0, 0, 0))
    d.text((xl, MT + 345), "Zmiany w v6:\n• płotek i słup wyżej (linia 4/5,\n  ok. 0,7 m nad 5/6)\n• bar niżej (lada od połowy D6/E6)\n• przejście słup ↔ bar ok. 1,45 m\n  (niebieska linia)\n• półki z butelkami tylko na ścianie\n  wschodniej – więcej miejsca\n  dla barmana za ladą", font=fs, fill=(0, 0, 0))
    im.save(out)
