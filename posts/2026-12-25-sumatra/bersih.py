"""Hapus logo transparan di tengah (balik transparansinya), buang logo merah (crop atas). k-1.mp4 -> k-2.mp4. Pakai: bersih.py <mask.png>"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).parent
W, H = 720, 1280
y0, y1, x0, x1 = 595, 685, 280, 445
def buka(): return subprocess.Popen(["ffmpeg","-v","error","-i",D/"k-1.mp4","-r","30","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
def frames(p):
    while len(b := p.stdout.read(W*H*3)) == W*H*3: yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
c, terang = [], []
for i, f in enumerate(frames(buka())):
    terang.append(f[900:].mean())
    if i > 100:
        g = f[y0:y1, x0:x1].mean(2).astype(np.float32); c.append(g - cv2.GaussianBlur(g, (0, 0), 12))
print("terang mulai:", [f"{i/30:.2f}:{terang[i]:.0f}" for i in range(40, 90, 4)])
m = np.median(np.stack(c), 0)
print("tonjolan maks", m.max().round(1))
mk = (m > 6).astype(np.uint8) * 255
mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
mk = cv2.dilate(mk, np.ones((9, 9), np.uint8))
cv2.imwrite(sys.argv[1], mk)
# logo putih transparan: hasil = asli + a*(255-asli); a ditaksir dari median banyak frame
A = []
for i, f in enumerate(frames(buka())):
    if i > 66 and i % 2 == 0:
        g = f[y0:y1, x0:x1]; r = cv2.inpaint(g, mk, 3, cv2.INPAINT_TELEA).astype(np.float32)
        A.append(((g - r) / np.maximum(255 - r, 30)).mean(2))
a = np.median(np.stack(A), 0); a[mk == 0] = 0
print("transparansi maks", a.max().round(2), "median huruf", np.median(a[a > .03]).round(3))
a = a[..., None]
p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i",D/"k-1.mp4",
  "-map","0:v","-map","1:a","-vf","crop=634:1128:43:152,scale=1080:1920:flags=lanczos","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-c:a","copy",D/"k-2.mp4"],stdin=subprocess.PIPE)
for f in frames(buka()):
    f = f.copy(); f[y0:y1, x0:x1] = np.clip((f[y0:y1, x0:x1] - 255 * a) / (1 - a), 0, 255).round().astype(np.uint8); p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
