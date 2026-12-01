"""Reel rekonstruksi bergaya neon wireframe (prototipe kasus Cicendo).

Pemakaian: python3 generator/rekonstruksi.py posts/proto-rekonstruksi-cicendo
Butuh: <folder>/voiceover.mp3 dan <folder>/words.json ([[kata, start_ms, end_ms], ...]).
Hasil: <folder>/reel.mp4 dan <folder>/cover.jpg
"""
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
HW, HH = W // 2, H // 2          # garis digambar di setengah resolusi lalu di-glow
FPS = 30
ROOT = Path(__file__).resolve().parent.parent
FD = Path("/usr/share/fonts/opentype/inter")
CYAN = (120, 225, 255)
WHITE = (235, 248, 255)
RED = (255, 77, 109)
YEL = (255, 199, 44)
BG = (6, 14, 28)


def font(name, size):
    return ImageFont.truetype(str(FD / name), size)


F_CAP = font("InterDisplay-Bold.otf", 62)
F_BIG = font("InterDisplay-Black.otf", 150)
F_MID = font("InterDisplay-Black.otf", 84)
F_LBL = font("InterDisplay-Bold.otf", 34)
F_SM = font("Inter-SemiBold.otf", 26)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------- Adegan (detik) ----------
S = [0.0, 4.4, 7.65, 11.65, 16.8, 20.95, 23.6, 27.55, 30.45, 34.1, 36.3, 43.0]
# Kamera per adegan: (cx, cy, zoom)
CAM = [(900, -60, 0.55), (900, -40, 0.95), (900, -20, 1.25), (900, -20, 1.35), (900, -10, 1.6),
       (1450, -40, 0.85), (1850, -30, 1.05), (1900, -30, 1.1), (1515, -20, 1.05), (1515, -20, 1.05),
       (1400, -60, 0.55)]

SPOT = (900, 0)
BENGKEL = (2050, -70)
DOOR = (2050, 0)
ANG = [i * 2 * math.pi / 8 + 0.4 for i in range(8)]
BASE = [(SPOT[0] + 85 * math.cos(a), SPOT[1] + 45 * math.sin(a)) for a in ANG]
VICTIM = 0
ARRESTED = [2, 4, 6]
FUGITIVE = [1, 3, 5, 7]  # + satu lagi digambar sebagai siluet "?"
CHASERS = [1, 2, 3, 4]


def scene_of(t):
    for i in range(len(S) - 1):
        if t < S[i + 1]:
            return i, (t - S[i]) / (S[i + 1] - S[i])
    return len(S) - 2, 1.0


def camera(t):
    i, p = scene_of(t)
    a = CAM[max(0, i - 1)] if i > 0 else CAM[0]
    b = CAM[i]
    k = ease(min(1.0, p * 2.2)) if i > 0 else 1.0
    cx, cy, z = (lerp(a[j], b[j], k) for j in range(3))
    if i == 0:  # dorong pelan di awal
        z = lerp(0.45, 0.6, ease(p))
    return cx, cy, z + 0.02 * math.sin(t * 0.7)


class Cam:
    def __init__(self, t):
        self.cx, self.cy, self.z = camera(t)

    def p(self, x, y, z=0.0):
        """Proyeksi 2.5D: x kanan, y kedalaman (negatif = jauh), z tinggi. Hasil dalam koordinat setengah resolusi."""
        sx = HW / 2 + (x - self.cx) * self.z * 0.7 + (y - self.cy) * self.z * 0.25
        sy = HH * 0.6 + (y - self.cy) * self.z * 0.39 - z * self.z * 0.7
        return sx, sy

    def full(self, x, y, z=0.0):
        a, b = self.p(x, y, z)
        return a * 2, b * 2


def line(d, cam, pts, col, w=2):
    xy = [cam.p(*q) for q in pts]
    d.line(xy, fill=col, width=max(1, int(w * cam.z)) if w > 1 else 1, joint="curve")


def house(d, cam, x, y, w, h, dep, col=CYAN, roof=True):
    b = [(x, y, 0), (x + w, y, 0), (x + w, y - dep, 0), (x, y - dep, 0)]
    tp = [(px, py, h) for px, py, _ in b]
    for i in range(4):
        line(d, cam, [b[i], b[(i + 1) % 4]], col)
        line(d, cam, [tp[i], tp[(i + 1) % 4]], col)
        line(d, cam, [b[i], tp[i]], col)
    if roof:
        r1, r2 = (x, y - dep / 2, h + h * 0.55), (x + w, y - dep / 2, h + h * 0.55)
        line(d, cam, [tp[0], r1, tp[3]], col)
        line(d, cam, [tp[1], r2, tp[2]], col)
        line(d, cam, [r1, r2], col)
    # pintu & jendela
    line(d, cam, [(x + w * .42, y, 0), (x + w * .42, y, h * .55), (x + w * .58, y, h * .55), (x + w * .58, y, 0)], col)
    line(d, cam, [(x + w * .12, y, h * .5), (x + w * .3, y, h * .5), (x + w * .3, y, h * .78), (x + w * .12, y, h * .78), (x + w * .12, y, h * .5)], col)


def person(d, cam, x, y, col=CYAN, lying=0.0, arms=0.0, alpha=1.0):
    if alpha <= 0.02:
        return
    c = tuple(int(v * alpha + BG[i] * (1 - alpha)) for i, v in enumerate(col))
    s = 1.5
    if lying > 0:  # rebah: tubuh ditarik ke horizontal
        ang = lying * math.pi / 2
        def pt(h_, off=0):
            return (x + math.sin(ang) * h_ * s + off, y, math.cos(ang) * h_ * s)
    else:
        def pt(h_, off=0):
            return (x + off, y, h_ * s)
    head = cam.p(*pt(72))
    r = 9 * cam.z * 1.5 * 1.4
    d.ellipse([head[0] - r, head[1] - r, head[0] + r, head[1] + r], outline=c, width=max(1, int(1.6 * cam.z)))
    line(d, cam, [pt(60), pt(30)], c)
    line(d, cam, [pt(30), pt(0, -10)], c)
    line(d, cam, [pt(30), pt(0, 10)], c)
    line(d, cam, [pt(52, -14 - arms * 10), pt(52), pt(52, 14 + arms * 14)], c)


def glow_dot(d, cam, x, y, rad, col, a):
    cx, cy = cam.p(x, y, 0)
    for k in range(5, 0, -1):
        rr = rad * cam.z * k / 5
        cc = tuple(int(BG[i] + (col[i] - BG[i]) * a * (1 - k / 6)) for i in range(3))
        d.ellipse([cx - rr, cy - rr * .5, cx + rr, cy + rr * .5], fill=cc)


def ecg(d, x0, y0, w, t, flat, col):
    pts = []
    for i in range(0, w, 3):
        ph = (i / w * 3 + t * 1.5) % 1
        v = 0
        if not flat and 0.45 < ph < 0.55:
            v = [0, -28, 34, -12, 0][int((ph - .45) / .1 * 4.99)]
        pts.append((x0 + i, y0 + v))
    d.line(pts, fill=col, width=2)


def path_pts(k):
    """Jalur lari korban dari titik kumpul ke bengkel, k = 0..1."""
    x0, y0 = BASE[VICTIM]
    pts = [(x0, y0), (1250, 40), (1600, 30), (1900, 20), DOOR]
    n = len(pts) - 1
    f = k * n
    i = min(int(f), n - 1)
    u = f - i
    return (lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)), pts[:i + 1] + [
        (lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u))]


def draw_world(t):
    cam = Cam(t)
    img = Image.new("RGB", (HW, HH), (0, 0, 0))
    d = ImageDraw.Draw(img)
    sc, p = scene_of(t)
    labels = []  # (teks, (x,y,z), warna, font)
    dim = 1.0 if sc < 10 else lerp(1, 0.35, ease(p * 2))
    col = tuple(int(v * dim) for v in CYAN)
    # jalan
    line(d, cam, [(200, 60, 0), (2700, 60, 0)], tuple(int(v * .5) for v in col))
    line(d, cam, [(200, -40, 0), (1880, -40, 0)], tuple(int(v * .35) for v in col))
    # rumah latar
    for i, x in enumerate(range(260, 2700, 270)):
        if 1880 < x < 2300:
            continue
        house(d, cam, x, -120 - (i % 2) * 40, 170 + (i % 3) * 20, 120 + (i % 2) * 30, 90, col)
    # bengkel
    house(d, cam, BENGKEL[0] - 110, BENGKEL[1] + 70, 230, 130, 110, col, roof=False)
    tc = cam.p(BENGKEL[0] + 150, 40, 30)
    r = 22 * cam.z
    d.ellipse([tc[0] - r, tc[1] - r, tc[0] + r, tc[1] + r], outline=col, width=2)
    d.ellipse([tc[0] - r * .4, tc[1] - r * .4, tc[0] + r * .4, tc[1] + r * .4], outline=col, width=1)
    labels.append(("BENGKEL TAMBAL BAN", (BENGKEL[0] - 120, 80, 0), CYAN, F_LBL))
    labels.append(("CICENDO", (SPOT[0] - 160, 110, 0), CYAN, F_LBL))

    if sc in (1, 2, 3, 4):
        glow_dot(d, cam, SPOT[0], SPOT[1], 120, CYAN, 0.18)
    # posisi orang
    pos = {i: BASE[i] for i in range(8)}
    state = {i: dict(col=CYAN, lying=0.0, arms=0.0, alpha=1.0) for i in range(8)}
    if sc == 0:
        for i in range(8):
            state[i]["alpha"] = 0.0
    if sc == 1:  # berdatangan satu per satu
        for i in range(8):
            a = ease((p * 1.6 - i * 0.12) * 3)
            state[i]["alpha"] = a
            bx, by = BASE[i]
            pos[i] = (bx + (1 - a) * (180 if i % 2 else -180), by)
    if sc >= 1:
        state[VICTIM]["col"] = WHITE
    if sc == 2:  # botol & asap
        for i in range(0, 8, 2):
            bx, by = BASE[i]
            line(d, cam, [(bx + 26, by, 45), (bx + 26, by, 80)], YEL, 3)
        for k in range(3):
            x0 = SPOT[0] - 40 + k * 40
            pts = [(x0 + 12 * math.sin(t * 3 + j * .8 + k), SPOT[1] + 40, 130 + j * 14) for j in range(8)]
            line(d, cam, pts, (150, 170, 190))
    if sc == 3:  # cekcok
        for i in range(8):
            state[i]["arms"] = 0.6 + 0.4 * math.sin(t * 8 + i)
        if int(t * 4) % 2 == 0:
            labels.append(("!", (SPOT[0] + 10, SPOT[1] + 40, 230), RED, F_MID))
        labels.append(("UTANG", (SPOT[0] - 50, SPOT[1] + 40, 175), RED, F_LBL))
    if sc == 4:  # dipukul
        state[VICTIM]["col"] = RED if int(t * 6) % 2 else WHITE
        vx, vy = BASE[VICTIM]
        for k in range(6):
            a = k * math.pi / 3 + t * 2
            line(d, cam, [(vx + 30 * math.cos(a), vy, 50 + 30 * math.sin(a)), (vx + 55 * math.cos(a), vy, 50 + 55 * math.sin(a))], RED)
        for i in (1, 2, 3, 4):
            state[i]["arms"] = 1.0
            pos[i] = (lerp(BASE[i][0], vx + 40 * math.cos(ANG[i]), 0.6), lerp(BASE[i][1], vy + 20 * math.sin(ANG[i]), 0.6))
    if sc >= 5:
        k = ease(p) if sc == 5 else (1.0 if sc > 5 else 0)
        if sc == 5:
            k = ease(p) * 0.92
        elif sc >= 6:
            k = lerp(0.92, 1.0, ease(p)) if sc == 6 else 1.0
        vp, trail = path_pts(k)
        if sc in (5, 6):
            line(d, cam, trail, WHITE, 3)
            glow_dot(d, cam, vp[0], vp[1], 46, CYAN, 0.9)
        pos[VICTIM] = vp
    if sc >= 6:  # dikejar
        for n, i in enumerate(CHASERS):
            lag = 0.18 + n * 0.05
            ck = ease(min(1, p * 1.4)) if sc == 6 else 1.0
            cp, _ = path_pts(max(0, lerp(0.5, 1.0, ck) - lag * (1 - ck * .6)))
            pos[i] = (cp[0] - 40 - n * 25, cp[1] + (n - 1.5) * 22)
            state[i]["arms"] = 0.8
        state[VICTIM]["col"] = RED
        state[VICTIM]["lying"] = ease((p - 0.55) * 3) if sc == 6 else 1.0
        if sc == 6:
            labels.append(("KORBAN, 17 TH", (DOOR[0] - 120, 0, 170), WHITE, F_LBL))
    if sc >= 7:  # setelah kejadian: pelaku menjauh
        for i in range(1, 8):
            if i not in CHASERS:
                pos[i] = BASE[i]
    if sc == 7:  # saling kenal
        vx, vy = pos[VICTIM]
        for i in range(1, 8):
            if (int(t * 10) + i) % 3:
                line(d, cam, [(vx, vy, 40), (pos[i][0], pos[i][1], 40)], (120, 140, 170))
        labels.append(("SALING KENAL", (1350, -10, 230), YEL, F_LBL))
    if sc >= 8:  # barisan di tengah: 3 ditangkap (kotak merah), 5 buron (siluet ?)
        lineup = [1515 + (k - 3.5) * 64 for k in range(8)]
        for n, i in enumerate(ARRESTED):
            pos[i] = (lineup[n] + 0, 0)
        others = [i for i in range(1, 8) if i not in ARRESTED]
        for n, i in enumerate(others):
            pos[i] = (lineup[3 + n], 0)
            state[i]["alpha"] = 0.0 if sc == 8 else 0.45 + 0.25 * math.sin(t * 5 + i)
            state[i]["col"] = YEL
        if sc >= 9:
            extra = (lineup[7], 0)
            person(d, cam, extra[0], extra[1], tuple(int(v * 0.6) for v in YEL))
            labels.append(("?", (extra[0] - 8, 0, 175), YEL, F_MID))
        state[VICTIM]["alpha"] = 0.0
        for i in ARRESTED:
            state[i]["col"] = RED
            x, y = pos[i]
            line(d, cam, [(x - 40, y, -5), (x + 40, y, -5), (x + 40, y, 140), (x - 40, y, 140), (x - 40, y, -5)], RED, 2)
        if sc == 8:
            labels.append(("DITANGKAP", (pos[ARRESTED[0]][0] - 60, pos[ARRESTED[0]][1], 200), RED, F_LBL))
    if sc >= 9:
        for i in range(1, 8):
            if i not in ARRESTED and sc == 9:
                labels.append(("?", (pos[i][0] - 8, pos[i][1], 175), YEL, F_MID))
    for i in range(8):
        st = state[i]
        c = tuple(int(v * dim) for v in st["col"])
        person(d, cam, pos[i][0], pos[i][1], c, st["lying"], st["arms"], st["alpha"])
    return img, cam, labels, sc, p


def vignette():
    v = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(v)
    for k in range(40):
        a = int(255 * (k / 40) ** 2)
        dv.ellipse([-W * .6 + k * 18, -H * .3 + k * 22, W * 1.6 - k * 18, H * 1.3 - k * 22], fill=a)
    bg = Image.new("RGB", (W, H), BG)
    hi = Image.new("RGB", (W, H), (14, 30, 52))
    return Image.composite(hi, bg, v.filter(ImageFilter.GaussianBlur(60)))


def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ".,?":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def main(folder):
    folder = Path(folder)
    words = [(w, s / 1000, e / 1000) for w, s, e in json.loads((folder / "words.json").read_text())]
    groups = chunks(words)
    logo = Image.open(ROOT / "aset/logo/b3-lencana-transparan.png").convert("RGBA")
    logo = logo.resize((int(logo.width * 110 / logo.height), 110))
    base = vignette()
    dur = S[-1]
    n = int(dur * FPS)
    out = folder / "reel_noaudio.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                           "-preset", "veryfast", str(out)], stdin=subprocess.PIPE)
    for fi in range(n):
        t = fi / FPS
        lines_img, cam, labels, sc, p = draw_world(t)
        glow = lines_img.filter(ImageFilter.GaussianBlur(5))
        lay = Image.blend(glow, lines_img, 0.5)
        from PIL import ImageChops
        lay = ImageChops.add(lay, glow).resize((W, H), Image.BILINEAR)
        frame = ImageChops.add(base, lay)
        d = ImageDraw.Draw(frame)
        for txt, (x, y, z), c, f in labels:
            sx, sy = cam.full(x, y, z)
            d.text((sx, sy), txt, font=f, fill=c)
        # teks besar atas (jam, tanggal)
        big = None
        if sc == 0:
            big = ("22.00", "SENIN, 23 NOV", WHITE)
        elif sc == 4:
            big = ("01.30", "SELASA, 24 NOV", RED)
        elif sc == 8:
            big = ("3 DITANGKAP", "SENIN, 30 NOV", RED)
        elif sc == 9:
            big = ("5 BURON", "MASIH DIBURU POLISI", YEL)
        if big:
            a = ease(p * 4)
            f = F_BIG if len(big[0]) <= 6 else F_MID
            tw = d.textlength(big[0], font=f)
            d.text(((W - tw) / 2, 260 + (1 - a) * 30), big[0], font=f, fill=big[2])
            sw = d.textlength(big[1], font=F_LBL)
            d.text(((W - sw) / 2, 260 + (190 if f == F_BIG else 120)), big[1], font=F_LBL, fill=WHITE)
        if sc in (6, 7):  # monitor jantung
            ecg(d, 140, 330, 800, t, flat=(sc == 7 or p > 0.7), col=RED)
        if sc == 10:  # penutup
            a = ease(p * 3)
            for k, (txt, c) in enumerate([("CEKCOK KECIL,", WHITE), ("BERAKHIR PETAKA.", RED)]):
                tw = d.textlength(txt, font=F_MID)
                d.text(((W - tw) / 2, 560 + k * 110 + (1 - a) * 40), txt, font=F_MID, fill=c)
            if t > 38.6:
                b = ease((t - 38.6) * 2)
                txt = "Menurut kamu, apa yang harus berubah?"
                tw = d.textlength(txt, font=F_LBL)
                d.rounded_rectangle([(W - tw) / 2 - 30, 860, (W + tw) / 2 + 30, 940], 40, fill=YEL)
                d.text(((W - tw) / 2, 878 - (1 - b) * 10), txt, font=F_LBL, fill=BG)
        # header
        d.rectangle([60, 150, 120, 158], fill=YEL)
        d.text((60, 176), "REKONSTRUKSI · KASUS CICENDO", font=F_SM, fill=(178, 193, 214))
        frame.paste(logo, (W - 60 - logo.width, 130), logo)
        # subtitle kata per kata
        g = next((g for g in groups if g[0][1] - 0.15 <= t <= g[-1][2] + 0.35), None)
        if g:
            parts = [w for w, _, _ in g]
            total = sum(d.textlength(x + " ", font=F_CAP) for x in parts)
            x = (W - total) / 2
            for w, s0, e0 in g:
                c = WHITE if s0 - 0.05 <= t else (110, 128, 150)
                if s0 - 0.05 <= t <= e0 + 0.05:
                    c = YEL
                d.text((x + 3, 1503), w, font=F_CAP, fill=(0, 0, 0))
                d.text((x, 1500), w, font=F_CAP, fill=c)
                x += d.textlength(w + " ", font=F_CAP)
        d.text((60, H - 120), "Ilustrasi rekonstruksi berdasarkan keterangan polisi", font=F_SM, fill=(120, 138, 160))
        d.text((60, H - 80), "@jabar_tren · #lebihtahujabar", font=F_SM, fill=(178, 193, 214))
        if fi == int(17.6 * FPS):
            frame.save(folder / "cover.jpg", quality=92)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-i", str(folder / "voiceover.mp3"),
                    "-filter_complex", "[1:a]adelay=0|0,apad,loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(folder / "reel.mp4")], check=True)
    out.unlink()
    print("OK", folder / "reel.mp4")


if __name__ == "__main__":
    main(sys.argv[1])
