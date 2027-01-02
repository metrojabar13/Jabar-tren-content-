"""Susun 3 foto kiriman: papan proyek (atas), gapura jembatan + Gedung Sate (bawah), lalu foto_judul.py."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent; R = D.parents[1]
sys.path.insert(0, str(R / "generator"))
from render import font, F_SEMI, NAVY, ACCENT
# papan: garis kuning di baris nilai kontrak
s = 1080 / 648
p = Image.open(D / "asli-papan.webp").convert("RGB").resize((1080, 1440), Image.LANCZOS)
ImageDraw.Draw(p).rounded_rectangle((76 * s, 361 * s, 318 * s, 382 * s), 10, outline=(225, 40, 40), width=5)
p.save(D / "foto-1.jpg", quality=95)
def isi(f, w, h, fx, fy):
    im = Image.open(D / f).convert("RGB"); k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x = min(max(round(im.width * fx - w / 2), 0), im.width - w); y = min(max(round(im.height * fy - h / 2), 0), im.height - h)
    return im.crop((x, y, x + w, y + h))
b = Image.new("RGB", (1080, 675), "white")
b.paste(isi("asli-jembatan.jpg", 477, 675, .55, .5), (0, 0)); b.paste(isi("asli-gedungsate.jpg", 597, 675, .55, .5), (483, 0))
d = ImageDraw.Draw(b); f = font(F_SEMI, 25)
for x, t in ((24, "Gapura di jembatan"), (507, "Gedung Sate, di luar paket ini")):
    w = d.textlength(t, font=f); d.rectangle((x, 613, x + w + 28, 655), fill=NAVY); d.text((x + 14, 634), t, font=f, fill="white", anchor="lm")
b.save(D / "foto-2.jpg", quality=95)
subprocess.run([sys.executable, R / ".claude/skills/jabar-tren-konten/scripts/foto_judul.py", D / "foto.json"], check=True)
