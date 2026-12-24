"""Hapus tulisan akun di bawah (inpaint per frame), samarkan wajah anak dan pelat nomor. k-1.mp4 -> k-2.mp4"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).parent
W, H, N = 720, 1280, 720 * 1280 * 3
WAJAH = [  # tiap adegan: (detik, x, y)
 [(7.93,333,646),(8.57,351,718),(9.23,355,750),(9.9,338,714),(10.57,351,705),(12.05,365,700)],
 [(12.07,222,712),(12.34,228,690),(12.74,207,623),(13.14,178,560),(13.54,123,547),(13.94,182,617),(14.74,182,617),
  (15.14,175,620),(15.54,148,628),(15.9,135,615),(16.85,117,611)],
 [(21.3,275,655),(21.8,302,667),(22.05,320,686),(22.3,347,697),(22.55,370,713),(22.8,382,727),(23.3,384,743),
  (23.55,359,754),(24.05,347,777),(24.3,347,789),(24.55,360,782),(24.8,350,764),(25.05,325,746),(25.3,321,726),
  (25.55,329,718),(25.8,341,692),(26.2,343,685)]]
PELAT = [[(21.3,187,949),(21.8,224,971),(22.3,229,999),(22.8,233,1022),(23.3,229,1013),(24.05,229,1006),
  (24.55,233,994),(25.05,240,983),(25.3,251,971),(25.55,263,955),(25.8,274,949),(26.2,278,947)]]
def samar(f, daftar, t, rx, ry):
    for a in daftar:
        if a[0][0] - .02 <= t <= a[-1][0]:
            k = np.array(a); x, y = np.interp(t, k[:,0], k[:,1]), np.interp(t, k[:,0], k[:,2])
            m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(x), int(y)), (rx, ry), 0, 0, 360, 1, -1)
            m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
            f = (f * (1 - m) + cv2.GaussianBlur(f, (0, 0), 14) * m).astype(np.uint8)
    return f
raw = subprocess.run(["ffmpeg","-v","error","-i",D/"k-1.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
y0, y1, x0, x1 = 1015, 1070, 260, 460
kecil = np.percentile(fr[::6, y0:y1, x0:x1].min(3), 10, axis=0)
mk = cv2.dilate((kecil > 130).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
cv2.imwrite(sys.argv[1], mk)
p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i",D/"k-1.mp4",
  "-map","0:v","-map","1:a","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-c:a","copy",D/"k-2.mp4"],stdin=subprocess.PIPE)
for i, f in enumerate(fr):
    f = f.copy(); f[y0:y1, x0:x1] = cv2.inpaint(f[y0:y1, x0:x1], mk, 4, cv2.INPAINT_TELEA)
    f = samar(samar(f, WAJAH, i / 30, 52, 60), PELAT, i / 30, 50, 42)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
