"""Jadikan poster dan foto sebagai klip 1080x1920 tanpa suara. Pakai: kartu.py <foto> <poster> -> k-4.mp4 (poster), k-5.mp4 (foto)"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
D = Path(__file__).parent
foto, poster = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
def latar(im):
    b = im.resize((1920, 1920)).crop((420, 0, 1500, 1920)).filter(ImageFilter.GaussianBlur(45))
    return ImageEnhance.Brightness(b).enhance(.45)
p = latar(poster.crop((0, 530, 1080, 1800)))
a, b = poster.crop((0, 528, 1080, 985)), poster.crop((36, 1486, 1044, 1690))
y = 610
for im in (a, b):
    im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
    p.paste(im, (20, y)); y += im.height + 14
print("poster berakhir di y", y)
p.save(D / "k-4.png")
f = latar(foto); f.paste(foto, (0, 600)); f.save(D / "k-5.png")
for n in (4, 5):
    subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-framerate","30","-t","7","-i",D/f"k-{n}.png","-f","lavfi","-t","7","-i","anullsrc=r=48000:cl=stereo",
      "-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-shortest",D/f"k-{n}.mp4"],check=True)
    (D / f"k-{n}.png").unlink()
