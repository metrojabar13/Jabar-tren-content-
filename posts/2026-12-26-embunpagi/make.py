"""Slide 2: data acara. Slide 1 dibuat foto_judul.py dari foto.json."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
D = Path(__file__).resolve().parent
R = D.parents[1]
sys.path[:0] = [str(R / "generator"), str(R / ".claude/skills/jabar-tren-konten/scripts")]
from render import ACCENT, F_BLACK, F_BOLD, F_MED, F_SEMI, NAVY, font, logo
from foto_judul import potong
W, H, X = 1080, 1350, 56
im = Image.new("RGB", (W, H), NAVY)
im.paste(potong({"src": "foto-2.jpg", "fokus": [0.5, 0.42]}, W, 400, D), (0, 0))
sh = Image.new("L", (W, H), 0)
ImageDraw.Draw(sh).text((40, 36), "Foto: Istimewa", font=font(F_SEMI, 25), fill=255, stroke_width=3)
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
d = ImageDraw.Draw(im)
d.text((40, 36), "Foto: Istimewa", font=font(F_SEMI, 25), fill="white")
lg = logo(104)
d.rounded_rectangle((W - 39 - lg.width, 33, W - 42, 30 + lg.height), 20, fill=NAVY)
im.paste(lg, (W - 40 - lg.width, 32), lg)
d.rectangle((X + 12, 346, W - X + 12, 452), fill=ACCENT)
d.rectangle((X, 334, W - X, 440), fill=NAVY)
d.text((X + 32, 387), "Embun Pagi dalam angka", font=font(F_BLACK, 58), fill=ACCENT, anchor="lm")
DATA = [
 ("5 km", "Dari Bukit Rindu Ciater ke Asstro Berteduh,", "di kaki Gunung Tangkuban Parahu"),
 ("3.000", "Target peserta: 2.700 umum dan komunitas lari,", "300 tamu VIP, influencer, dan media"),
 ("Rp217 jt", "Rp82 juta untuk juara di tiga kategori, Rp135 juta", "doorprize untuk 45 orang"),
 ("Rp9 jt", "Juara 1 kategori Umum. Juara 1 Master 45+", "dan Pelajar masing-masing Rp5 juta"),
]
y = 484
for a, b, c in DATA:
    d.text((X, y + 62), a, font=font(F_BLACK, 56), fill="white", anchor="lm")
    d.text((350, y + 42), b, font=font(F_MED, 29), fill="white", anchor="lm")
    d.text((350, y + 82), c, font=font(F_MED, 29), fill="white", anchor="lm")
    assert max(d.textlength(t, font=font(F_MED, 29)) for t in (b, c)) <= W - 350 - 24, b
    y += 132
    d.line((X, y - 4, W - X, y - 4), fill=(52, 74, 112), width=2)
d.rectangle((X, 1046, W - X, 1212), fill=ACCENT)
d.text((X + 32, 1100), "Barudak, ada yang ikut lari?", font=font(F_BLACK, 48), fill=NAVY, anchor="lm")
d.text((X + 32, 1160), "Tulis catatan waktu kamu di komentar!", font=font(F_BOLD, 34), fill=NAVY, anchor="lm")
d.text((X, 1254), "Angka rencana sebelum acara, 26 Desember 2026.", font=font(F_MED, 25), fill=(200, 210, 226), anchor="lm")
d.text((X, 1290), "Sumber: Pemprov Jabar, Bisnis.com, Inilah Koran, Lampusatu", font=font(F_MED, 25), fill=(200, 210, 226), anchor="lm")
im.save(D / "slide-02.jpg", quality=94, subsampling=0)
