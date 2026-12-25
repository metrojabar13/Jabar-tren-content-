"""Hapus tulisan akun (inpaint per frame). Teks lama di atas ditutup kotak judul reel. k-1.mp4 -> k-2.mp4"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).parent
W, H = 720, 1280
y0, y1, x0, x1 = 615, 665, 40, 250
def buka(): return subprocess.Popen(["ffmpeg","-v","error","-i",D/"k-1.mp4","-r","30","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
def frames(p):
    while len(b := p.stdout.read(W*H*3)) == W*H*3: yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
c = np.stack([f[y0:y1, x0:x1].min(2).copy() for i, f in enumerate(frames(buka())) if i % 8 == 0])
mk = (np.percentile(c, 5, axis=0) > 125).astype(np.uint8) * 255
mk = cv2.dilate(mk, np.ones((5, 5), np.uint8))
cv2.imwrite(sys.argv[1], mk)
p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i",D/"k-1.mp4",
  "-map","0:v","-map","1:a","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-c:a","copy",D/"k-2.mp4"],stdin=subprocess.PIPE)
for f in frames(buka()):
    f = f.copy(); f[y0:y1, x0:x1] = cv2.inpaint(f[y0:y1, x0:x1], mk, 4, cv2.INPAINT_TELEA); p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
