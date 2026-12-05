# Room names on the courtyard plan v13: field ("11B") -> name. Usage: python3 nazwy.py in.png out.png
import json, sys
from PIL import Image, ImageDraw, ImageFont
NAMES = json.load(open("nazwy.json"))
im = Image.open(sys.argv[1]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
for field, name in NAMES.items():
    row = int("".join(ch for ch in field if ch.isdigit())); col = ord("".join(ch for ch in field if ch.isalpha()).upper()) - 65
    X, Y = 60 + (col + 0.5) * 85, 70 + (row - 0.5) * 85
    bb = d.textbbox((0, 0), name, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle((X - w / 2 - 6, Y - h / 2 - 6, X + w / 2 + 6, Y + h / 2 + 8), fill=(255, 255, 255, 230), outline=(150, 0, 90), width=2)
    d.text((X - w / 2, Y - h / 2 - 2), name, font=f, fill=(150, 0, 90))
im.save(sys.argv[2])
