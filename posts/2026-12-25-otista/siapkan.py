"""Siapkan foto: buramkan pelat nomor, buang bingkai hitam tangkapan layar. Pakai: siapkan.py <foto1> <foto2>"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
D = Path(__file__).parent
a = Image.open(sys.argv[1]).convert("RGB")
def buram(im, k, r):
    im.paste(im.crop(k).filter(ImageFilter.GaussianBlur(r)), k[:2])
s = a.width / 2000
buram(a, tuple(round(v * s) for v in (1446, 486, 1554, 528)), 16)
buram(a, tuple(round(v * s) for v in (1962, 492, 2000, 520)), 12)
a.save(D / "foto-1.jpg", quality=95)
b = Image.open(sys.argv[2]).convert("RGB").crop((0, 900, 1080, 1498))
b.save(D / "foto-2.jpg", quality=95)
