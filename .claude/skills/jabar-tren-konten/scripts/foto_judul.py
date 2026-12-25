#!/usr/bin/env python3
"""Single post foto @jabar_tren: 1 foto penuh atau 2 foto bertumpuk + kotak judul di tengah.

Pakai: foto_judul.py posts/<folder>/foto.json   -> slide-01.jpg (1080x1350)
{
 "judul": "LIBUR NATAL DI BANDUNG",        # 2-4 kata, satu baris, huruf besar tebal
 "sub": "Antrean motor di TSM sampai macet di Dago Giri",   # maks 2 baris
 "foto": [{"src": "a.jpg", "fokus": [0.5, 0.4], "zoom": 1.0}, {"src": "b.jpg"}],
 "kredit": "Foto: Istimewa",
 "warna": "navy",                          # navy (baku) | kuning
 "judul_y": 675,                           # titik tengah kotak; baku 675 (2 foto) / 1110 (1 foto)
 "keluar": "slide-01.jpg"
}
fokus = titik foto yang harus tetap terlihat (0-1 dari kiri, 0-1 dari atas).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "generator"))
from render import ACCENT, F_BLACK, F_MED, F_SEMI, NAVY, font, logo  # noqa: E402

W, H, PAD, MX = 1080, 1350, 36, 56


def potong(p, w, h, root):
    im = ImageOps.exif_transpose(Image.open(root / p["src"])).convert("RGB")
    s = max(w / im.width, h / im.height) * p.get("zoom", 1.0)
    if s > 1.6:
        print(f"PERINGATAN {p['src']}: diperbesar {s:.1f}x, bisa terlihat buram")
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    fx, fy = p.get("fokus", [0.5, 0.5])
    x = min(max(round(im.width * fx - w / 2), 0), im.width - w)
    y = min(max(round(im.height * fy - h / 2), 0), im.height - h)
    return im.crop((x, y, x + w, y + h))


def baris(d, teks, f, maks):
    out, cur = [], ""
    for k in teks.split():
        t = f"{cur} {k}".strip()
        if cur and d.textlength(t, font=f) > maks:
            out.append(cur)
            cur = k
        else:
            cur = t
    return out + [cur]


def buat(c, root):
    im = Image.new("RGB", (W, H), NAVY)
    fs = c["foto"]
    if len(fs) == 1:
        im.paste(potong(fs[0], W, H, root), (0, 0))
    else:
        im.paste(potong(fs[0], W, H // 2, root), (0, 0))
        im.paste(potong(fs[1], W, H - H // 2, root), (0, H // 2))
    d = ImageDraw.Draw(im)
    kuning = c.get("warna") == "kuning"
    isi, bayang, cj, cs = (ACCENT, NAVY, NAVY, NAVY) if kuning else (NAVY, ACCENT, ACCENT, "white")
    lebar = W - 2 * MX - 2 * PAD
    uj = 96
    while d.textlength(c["judul"], font=font(F_BLACK, uj)) > lebar:
        uj -= 1
    if uj < 58:
        print(f"PERINGATAN judul terlalu panjang ({uj}px), idealnya 2-4 kata")
    us = 46
    while len(sub := baris(d, c["sub"], font(F_MED, us), lebar)) > 2 and us > 34:
        us -= 1
    if len(sub) > 2:
        print("PERINGATAN sub lebih dari 2 baris, ringkas")
    tj, ts = round(uj * .98), round(us * 1.24)
    t = 30 + tj + 10 + ts * len(sub) + 20
    y0 = round(c.get("judul_y", 675 if len(fs) > 1 else 1110) - t / 2)
    d.rectangle((MX + 14, y0 + 14, W - MX + 14, y0 + t + 14), fill=bayang)
    d.rectangle((MX, y0, W - MX, y0 + t), fill=isi)
    d.text((MX + PAD, y0 + 30 + tj / 2), c["judul"], font=font(F_BLACK, uj), fill=cj, anchor="lm")
    for i, b in enumerate(sub):
        d.text((MX + PAD, y0 + 30 + tj + 10 + ts * (i + .5)), b, font=font(F_MED, us), fill=cs, anchor="lm")
    lg = logo(112)
    lx, ly = W - MX - lg.width - 8, y0 + t + 34
    d.rounded_rectangle((lx + 1, ly + 1, lx + lg.width - 2, ly + lg.height - 2), 22, fill=NAVY)
    im.paste(lg, (lx, ly), lg)
    # kredit kiri atas, bayangan lembut supaya terbaca di foto terang
    f = font(F_SEMI, 25)
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).text((40, 36), c["kredit"], font=f, fill=255, stroke_width=3)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((40, 36), c["kredit"], font=f, fill="white")
    im.save(root / c.get("keluar", "slide-01.jpg"), quality=94, subsampling=0)


if __name__ == "__main__":
    p = Path(sys.argv[1]).resolve()
    buat(json.loads(p.read_text()), p.parent)
