"""Tutup kotak teks lama di tengah dengan pita keterangan kita. k-1.mp4 -> k-2.mp4 (kotak atas ditutup judul reel)"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "generator"))
from render import F_SEMI, font
im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((160, 1258, 920, 1340), 18, fill=(11, 31, 58, 255))
d.text((540, 1299), "Jumat, 25 Desember 2026, sekitar 16.00 WIB", font=font(F_SEMI, 33), fill="white", anchor="mm")
im.save(D / "k-pita.png")
subprocess.run(["ffmpeg","-v","error","-y","-i",D/"k-1.mp4","-i",D/"k-pita.png","-filter_complex",
  "[0:v]scale=1080:1920:flags=lanczos[a];[a][1:v]overlay","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p","-c:a","copy",D/"k-2.mp4"],check=True)
