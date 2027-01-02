"""Buramkan pelat kendaraan pribadi, lalu susun dengan foto_judul.py."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter
D = Path(__file__).resolve().parent; R = D.parents[1]
PELAT = {"rambu": [(238, 692, 380, 752)],
         "dishub": [(132, 352, 184, 402), (334, 402, 368, 446), (494, 450, 544, 488), (868, 424, 920, 456), (1478, 380, 1518, 402)]}
for n, kotak in PELAT.items():
    im = Image.open(D / f"asli-{n}.jpg").convert("RGB")
    for k in kotak:
        im.paste(im.crop(k).filter(ImageFilter.GaussianBlur(11)), k)
    im.save(D / f"foto-{n}.jpg", quality=95)
subprocess.run([sys.executable, R / ".claude/skills/jabar-tren-konten/scripts/foto_judul.py", D / "foto.json"], check=True)
