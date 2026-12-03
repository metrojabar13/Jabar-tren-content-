"""Mesin Reel berita @jabar_tren: video warga + infografis bergerak + teks per kata.

Membaca naskah adegan (berita.json) lalu merender MP4 1080x1920 30 fps.

Pemakaian:
  python3 generator/berita.py posts/<folder>/berita.json            # render penuh
  python3 generator/berita.py posts/<folder>/berita.json --still 2.5 7 12   # cek frame (PNG)
  python3 generator/berita.py posts/<folder>/berita.json --sheet     # lembar kontak 1 frame/detik

Format naskah (semua path relatif ke folder berita.json):
{
  "voiceover": "voiceover.mp3",          # opsional; kalau ada, waktu adegan ikut suara
  "words": "words.json",                 # opsional; [{"text","start","end"}] dari transkrip
  "music": "musik.mp3", "music_vol": 0.12,   # opsional
  "credit_default": "",                  # kredit bawaan tiap adegan
  "scenes": [
    {
      "bg": {"video": "klip1.mp4", "start": 0} | {"image": "foto.jpg"} | {"navy": true},
      "text": "Selasa sore, air di **Jalan Amir** naik _satu meter._",
      "dur": 3.5,                        # hanya dipakai tanpa voice over / adegan tanpa teks
      "title": "BANJIR",                 # judul besar (opsional)
      "tag": "VIDEO WARGA",              # label kecil merah (opsional)
      "credit": "Video: TikTok @akun",
      "widget": {...},                   # lihat WIDGETS di bawah
      "stamp": {"text": "TAK BISA LEWAT", "at": "@lewat"}
    },
    {"type": "outro", "headline": "Judul berita", "thumb": "foto.jpg", "dur": 4}
  ]
}

Gaya teks: **tebal**, _miring serif_, ==kuning tebal==.
Waktu ("at"): angka = detik dari awal adegan; "@kata" = saat kata itu diucapkan.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (F_BLACK, F_BOLD, F_MED, F_SEMI, FONT_DIR, font, logo)  # noqa: E402

W, H, FPS = 1080, 1920, 30
F_REG = FONT_DIR / "Inter-Regular.otf"
F_SERIF = Path("/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf")

NAVY = (11, 31, 58)
NAVY2 = (20, 46, 84)
CARD = (13, 27, 52)
YEL = (255, 199, 44)
WHITE = (255, 255, 255)
OFF = (232, 236, 243)
MUTED = (160, 176, 200)
BLUE = (58, 140, 255)
RED = (226, 52, 52)
GREEN = (46, 196, 98)
ORANGE = (242, 120, 30)

VO_DELAY = 0.3      # jeda sebelum voice over mulai
TR_IN = 0.35        # transisi blur masuk
TR_OUT = 0.18       # transisi blur keluar
WORD_IN = 0.22      # animasi muncul tiap kata
CAP_Y = 1300        # posisi atas teks
CAP_W = 940


# ---------------------------------------------------------------- utilitas
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_back(t):
    t = clamp(t)
    c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def norm(w):
    return re.sub(r"[^0-9a-z]", "", w.lower())


def fade_layer(layer, a):
    if a >= 0.999:
        return layer
    out = layer.copy()
    out.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    return out


def paste(base, layer, cx, cy, alpha=1.0, scale=1.0):
    """Tempel lapisan RGBA berpusat di (cx, cy) dengan alpha dan skala."""
    if alpha <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))),
                             Image.BILINEAR)
    layer = fade_layer(layer, alpha)
    x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    # potong bagian di luar kanvas
    sx, sy = max(0, -x), max(0, -y)
    if sx or sy or x + layer.width > W or y + layer.height > H:
        layer = layer.crop((sx, sy, min(layer.width, W - x), min(layer.height, H - y)))
        x, y = x + sx, y + sy
    if layer.width > 0 and layer.height > 0:
        base.alpha_composite(layer, (x, y))


def rr(d, box, r, **kw):
    d.rounded_rectangle([int(v) for v in box], int(r), **kw)


def text_c(d, cx, y, t, f, fill):
    d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=fill)


def shadow(layer, radius=18, off=8, op=110):
    """Bayangan lembut di bawah kartu."""
    pad = radius * 2
    sh = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), (0, 0, 0, 0))
    a = layer.getchannel("A").point(lambda v: op if v > 0 else 0)
    blk = Image.new("RGBA", layer.size, (0, 0, 0, 255))
    blk.putalpha(a)
    sh.alpha_composite(blk, (pad, pad + off))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    sh.alpha_composite(layer, (pad, pad))
    return sh


# ---------------------------------------------------------------- teks
STYLE_FONTS = {
    "n": (F_MED, 46, WHITE),
    "b": (F_BOLD, 64, WHITE),
    "i": (F_SERIF, 70, WHITE),
    "y": (F_BLACK, 64, YEL),
}


def parse_text(text):
    """'a **b c** _d_' -> [(kata, gaya)]."""
    out = []
    pat = re.compile(r"\*\*(.+?)\*\*|_(.+?)_|==(.+?)==|(\S+)")
    for m in pat.finditer(text):
        if m.group(1):
            seg, st = m.group(1), "b"
        elif m.group(2):
            seg, st = m.group(2), "i"
        elif m.group(3):
            seg, st = m.group(3), "y"
        else:
            seg, st = m.group(4), "n"
        for w in seg.split():
            out.append((w, st))
    return out


def layout_words(words):
    """Susun kata jadi baris terpusat. Hasil: [(kata, gaya, x, baseline)] dan tinggi total."""
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    sp = 14
    lines, cur, cw = [], [], 0
    for w, st in words:
        f = font(*STYLE_FONTS[st][:2])
        ww = dummy.textlength(w, font=f)
        if cur and cw + sp + ww > CAP_W:
            lines.append((cur, cw))
            cur, cw = [], 0
        cur.append((w, st, ww))
        cw += (sp if len(cur) > 1 else 0) + ww
    if cur:
        lines.append((cur, cw))
    placed, y = [], 0
    for ln, lw in lines:
        lh = max(STYLE_FONTS[st][1] for _, st, _ in ln)
        base = y + lh * 0.92
        x = (W - lw) / 2
        for w, st, ww in ln:
            placed.append((w, st, x, base))
            x += ww + sp
        y += lh * 1.16
    return placed, y


# ---------------------------------------------------------------- waktu
def silences(path, thr="-34dB", dmin=0.18):
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af", f"silencedetect=n={thr}:d={dmin}",
                        "-f", "null", "-"], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(st, en + [None] * (len(st) - len(en))))


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def _speech(total, sil):
    sp, t = [], 0.0
    for s0, e in sil:
        if s0 > t:
            sp.append((t, s0))
        t = max(t, e)
    if t < total:
        sp.append((t, total))
    return [(a, b) for a, b in sp if b - a > 0.05] or [(0, total)]


def _spread(tokens, speech):
    """Sebar kata pada potongan waktu bicara sesuai panjang hurufnya."""
    span = sum(b - a for a, b in speech)
    weights = [len(norm(w)) + 2 for w in tokens]
    tw = sum(weights) or 1
    out, acc = [], 0
    for wgt in weights:
        pos = acc / tw * span
        for a, b in speech:
            if pos <= b - a:
                out.append(a + pos)
                break
            pos -= b - a
        else:
            out.append(speech[-1][1])
        acc += wgt
    return out


def estimate_times(tokens, vo, bounds=()):
    """Perkirakan waktu tiap kata tanpa transkrip.

    1) sebar kata pada waktu bicara (jeda hening dilewati);
    2) kunci awal tiap adegan (indeks kata di `bounds`) ke awal bicara terdekat;
    3) sebar ulang kata di dalam tiap adegan di antara titik yang sudah dikunci.
    """
    total = duration(vo)
    sil = [(s, e if e is not None else total) for s, e in silences(vo)]
    speech = _speech(total, sil)
    rough = _spread(tokens, speech)
    starts = [a for a, _ in speech]
    cuts = [0.0]
    for bi in bounds:
        if bi <= 0 or bi >= len(tokens):
            continue
        est = rough[bi]
        near = min(starts, key=lambda x: abs(x - est))
        cuts.append(near if abs(near - est) < 1.3 and near > cuts[-1] + 0.3 else est)
    cuts.append(total)
    idx = [0] + [b for b in bounds if 0 < b < len(tokens)] + [len(tokens)]
    out = []
    for k in range(len(idx) - 1):
        seg = tokens[idx[k]:idx[k + 1]]
        a, b = cuts[k], cuts[k + 1]
        sp = [(max(x, a), min(y, b)) for x, y in speech if y > a and x < b]
        sp = [(x, y) for x, y in sp if y - x > 0.05] or [(a, b)]
        out += _spread(seg, sp)
    return out, total


def align_times(tokens, words_json):
    """Cocokkan kata naskah dengan transkrip ber-timestamp."""
    tr = [(norm(w["text"]), float(w["start"])) for w in words_json if norm(w.get("text", ""))]
    out, j = [], 0
    for tok in tokens:
        n = norm(tok)
        hit = None
        for k in range(j, min(j + 9, len(tr))):
            if tr[k][0] == n or (len(n) > 3 and (tr[k][0].startswith(n[:4]) or n.startswith(tr[k][0][:4]))):
                hit = k
                break
        if hit is None:
            # kata yang tak cocok (mis. angka "2024" vs "dua ribu ..."): pakai waktu kata
            # transkrip berikutnya yang belum terpakai, yaitu saat angka itu mulai diucapkan
            out.append(tr[j][1] if j < len(tr) else None)
        else:
            out.append(tr[hit][1])
            j = hit + 1
    # isi yang kosong dengan interpolasi
    known = [(i, t) for i, t in enumerate(out) if t is not None]
    if not known:
        return None
    for i, t in enumerate(out):
        if t is None:
            prev = max([k for k in known if k[0] < i], default=None, key=lambda k: k[0])
            nxt = min([k for k in known if k[0] > i], default=None, key=lambda k: k[0])
            if prev and nxt:
                out[i] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / (nxt[0] - prev[0])
            elif prev:
                out[i] = prev[1] + 0.3 * (i - prev[0])
            else:
                out[i] = max(0, nxt[1] - 0.3 * (nxt[0] - i))
    return out


# ---------------------------------------------------------------- latar
class Background:
    def __init__(self, spec, root, dur):
        self.kind = "navy"
        self.dur = dur
        if "video" in spec:
            self.kind = "video"
            self.src = root / spec["video"]
            if not self.src.exists():
                raise SystemExit(f"Video tidak ada: {self.src}")
            self.vstart = float(spec.get("start", 0))
            self.proc, self.idx, self.last = None, -1, None
        elif "image" in spec:
            self.kind = "image"
            im = Image.open(root / spec["image"]).convert("RGB")
            self.still = cover(im, int(W * 1.1), int(H * 1.1))
        else:
            self.still = navy_bg(spec.get("seed", 1))
        self.zoom = spec.get("zoom", 0.06)
        self.f = 1.08 if self.kind == "video" else 1.1

    SW, SH = int(W * 1.08) // 2 * 2, int(H * 1.08) // 2 * 2

    def _open(self):
        if self.proc:
            self.proc.kill()
        vf = (f"scale={self.SW}:{self.SH}:force_original_aspect_ratio=increase,"
              f"crop={self.SW}:{self.SH},fps={FPS}")
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", str(self.vstart), "-i", str(self.src), "-t",
             str(self.dur + 0.5), "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.idx = -1

    def _video_frame(self, t):
        i = int(t * FPS)
        if self.proc is None or i < self.idx:
            self._open()
        size = self.SW * self.SH * 3
        while self.idx < i:
            buf = self.proc.stdout.read(size)
            if len(buf) < size:   # klip habis: tahan frame terakhir
                break
            self.last = buf
            self.idx += 1
        if self.last is None:
            raise SystemExit(f"Video kosong / start terlalu jauh: {self.src}")
        return Image.frombytes("RGB", (self.SW, self.SH), self.last)

    def close(self):
        if self.kind == "video" and self.proc:
            self.proc.kill()

    def frame(self, t):
        p = clamp(t / max(self.dur, 0.1))
        if self.kind == "video":
            src = self._video_frame(t)
        else:
            src = self.still
        if self.kind == "navy":
            return src.copy()
        z = 1 + self.zoom * ease_io(p)
        cw, ch = src.width / self.f / z, src.height / self.f / z
        x0, y0 = (src.width - cw) / 2, (src.height - ch) / 2
        return src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


_navy_cache = {}


def navy_bg(seed=1):
    if seed in _navy_cache:
        return _navy_cache[seed]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.36) / H) ** 2 * 1.6)
    k = np.clip(1 - d * 1.5, 0, 1)[..., None]
    c1, c2 = np.array([8, 22, 46], np.float32), np.array([24, 62, 128], np.float32)
    img = (c1 + (c2 - c1) * k).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(70):
        x, y, r = rng.integers(0, W), rng.integers(0, H), rng.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 150, 210))
    _navy_cache[seed] = im
    return im


def blur(img, amount):
    """Blur cepat: perkecil, blur, perbesar."""
    if amount < 0.03:
        return img
    small = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(amount * 9))
    return small.resize((W, H), Image.BILINEAR)


def shade_layer():
    """Gradasi gelap atas & bawah supaya teks terbaca di atas video."""
    a = np.zeros((H, 1), np.float32)
    y = np.arange(H, dtype=np.float32)
    a[:, 0] = np.where(y < 300, 120 * (1 - y / 300), 0)
    a[:, 0] = np.maximum(a[:, 0], np.clip((y - 820) / 560, 0, 1) ** 1.3 * 225)
    al = np.repeat(a, W, axis=1).astype(np.uint8)
    lay = Image.new("RGBA", (W, H), (6, 14, 30, 0))
    lay.putalpha(Image.fromarray(al))
    return lay


# ---------------------------------------------------------------- widget
def card(w, h, fill=(10, 22, 44, 225), r=34, outline=None):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, [0, 0, w - 1, h - 1], r, fill=fill, outline=outline, width=2 if outline else 0)
    return lay, d


def step_value(steps, tl, key, default=0.0, dur=0.6):
    """Nilai yang beranimasi antar langkah (steps sudah punya 't')."""
    v_prev, v = default, default
    cur = None
    for s in steps:
        if tl >= s["t"]:
            v_prev = v
            v = s.get(key, v)
            cur = s
            p = ease_io((tl - s["t"]) / dur)
            val = v_prev + (v - v_prev) * p
        else:
            break
    if cur is None:
        return default, None
    return val, cur


def cloud(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s * 0.4, cx + s * 0.2, cy + s * 0.6], fill=fill)
    d.ellipse([cx - s * 0.5, cy - s * 0.9, cx + s * 0.6, cy + s * 0.3], fill=fill)
    d.ellipse([cx + 0.0 * s, cy - s * 0.5, cx + s, cy + s * 0.6], fill=fill)
    for k in range(3):
        x = cx - s * 0.5 + k * s * 0.5
        d.line([x, cy + s * 0.8, x - 6, cy + s * 1.15], fill=(120, 180, 255), width=4)


def w_gauge(sp, tl):
    """Kartu ketinggian air: tangki terisi + angka."""
    cw, ch = 820, 190
    lay, d = card(cw, ch)
    fill, cur = step_value(sp["steps"], tl, "fill")
    tx, ty, tw, th = 30, 30, 170, 130
    rr(d, [tx, ty, tx + tw, ty + th], 14, fill=(4, 12, 28), outline=(90, 110, 140), width=3)
    lvl = ty + th - 6 - (th - 12) * clamp(fill)
    if fill > 0.005:
        wave = [(tx + 6 + k, lvl + 5 * math.sin(k / 18 + tl * 4)) for k in range(0, tw - 11, 4)]
        d.polygon(wave + [(tx + tw - 6, ty + th - 6), (tx + 6, ty + th - 6)], fill=BLUE)
    for k in range(5):
        yy = ty + 12 + k * (th - 24) / 4
        d.line([tx - 14, yy, tx - 2, yy], fill=MUTED, width=2)
    d.text((240, 34), sp.get("label", "KETINGGIAN AIR").upper(), font=font(F_SEMI, 22), fill=MUTED)
    if sp.get("title"):
        d.text((240, 66), sp["title"], font=font(F_BOLD, 36), fill=WHITE)
    elif cur:
        d.text((240, 64), cur.get("value", ""), font=font(F_BLACK, 84), fill=WHITE)
    badge = cur.get("badge") if cur else None
    return lay, badge


def w_toggle(sp, tl):
    cw, ch = 820, 150
    lay, d = card(cw, ch, fill=(244, 246, 250, 245))
    d.ellipse([30, 40, 100, 110], fill=(40, 100, 220))
    d.polygon([(52, 75), (80, 56), (80, 94)], fill=WHITE)
    d.text((126, 34), sp.get("title", ""), font=font(F_BOLD, 38), fill=(20, 30, 50))
    d.text((126, 86), sp.get("sub", ""), font=font(F_MED, 26), fill=(120, 130, 150))
    off_t = sp.get("off_t")
    p = ease_io((tl - off_t) / 0.35) if off_t is not None else 0
    col = tuple(int(GREEN[i] + (RED[i] - GREEN[i]) * p) for i in range(3))
    rr(d, [cw - 170, 48, cw - 40, 104], 28, fill=col)
    kx = cw - 70 - p * 74
    d.ellipse([kx - 22, 54, kx + 22, 98], fill=WHITE)
    return lay, None


PERSON_CM = 175


def w_person(sp, tl):
    """Siluet orang + air naik sampai tinggi genangan."""
    cw, ch = 860, 700
    lay, d = card(cw, ch, fill=(18, 44, 96, 200), r=40, outline=(60, 100, 170))
    cm, cur = step_value(sp["steps"], tl, "cm", dur=0.9)
    d.text((40, 36), sp.get("label", "TINGGI GENANGAN").upper(), font=font(F_SEMI, 24), fill=MUTED)
    txt = (cur.get("text") if cur and tl - cur["t"] > 0.9 and cur.get("text") else f"{int(round(cm))} cm")
    d.text((40, 70), txt, font=font(F_BLACK, 86), fill=WHITE)
    floor, top = ch - 70, 220
    px = cw * 0.45
    scale = (floor - top) / PERSON_CM
    # orang
    head_r = 14 * scale
    hy = floor - PERSON_CM * scale + head_r
    d.ellipse([px - head_r, hy - head_r, px + head_r, hy + head_r], fill=OFF)
    rr(d, [px - 34 * scale, hy + head_r + 4, px + 34 * scale, floor - 82 * scale], 18, fill=OFF)
    rr(d, [px - 32 * scale, floor - 92 * scale, px - 3 * scale, floor], 10, fill=OFF)
    rr(d, [px + 3 * scale, floor - 92 * scale, px + 32 * scale, floor], 10, fill=OFF)
    rr(d, [px - 46 * scale, hy + head_r + 8, px - 36 * scale, floor - 75 * scale], 6, fill=OFF)
    rr(d, [px + 36 * scale, hy + head_r + 8, px + 46 * scale, floor - 75 * scale], 6, fill=OFF)
    # penggaris 0-100 cm
    rx = cw - 170
    d.line([rx, floor, rx, floor - 100 * scale], fill=MUTED, width=3)
    for c in range(0, 101, 10):
        ln = 26 if c % 50 == 0 else 14
        d.line([rx, floor - c * scale, rx + ln, floor - c * scale], fill=MUTED, width=3)
        if c in (50, 100):
            d.text((rx + 34, floor - c * scale - 14), f"{c} cm", font=font(F_MED, 22), fill=MUTED)
    # air
    if cm > 0.5:
        wy = floor - cm * scale
        water = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        wd = ImageDraw.Draw(water)
        pts = [(30 + k, wy + 6 * math.sin(k / 30 + tl * 3)) for k in range(0, cw - 59, 6)]
        wd.polygon(pts + [(cw - 30, floor + 8), (30, floor + 8)], fill=(70, 150, 255, 170))
        lay.alpha_composite(water)
        d = ImageDraw.Draw(lay)
        d.line([rx - 20, wy, rx + 30, wy], fill=YEL, width=4)
    d.line([30, floor + 8, cw - 30, floor + 8], fill=(120, 170, 255), width=4)
    return lay, None


def w_flow(sp, tl):
    """Hujan di hulu -> panah -> kapasitas saluran."""
    cw, ch = 860, 190
    lay, d = card(cw, ch)
    cloud(d, 80, 70, 42, OFF)
    d.text((40, 136), sp.get("from", ""), font=font(F_MED, 22), fill=MUTED)
    ap = ease_out((tl - sp.get("arrow_t", 0.3)) / 0.5)
    if ap > 0:
        x1 = 200 + 180 * ap
        d.line([200, 85, x1, 85], fill=WHITE, width=5)
        d.polygon([(x1 + 4, 85), (x1 - 14, 74), (x1 - 14, 96)], fill=WHITE)
    pct, cur = step_value(sp["steps"], tl, "pct", dur=0.8)
    if cur:
        bx, bw = 430, 390
        col = RED if pct >= 95 else BLUE
        rr(d, [bx, 40, bx + bw, 130], 18, outline=OFF, width=4)
        rr(d, [bx + 8, 48, bx + 8 + (bw - 16) * clamp(pct / 100), 122], 12, fill=col)
        text_c(d, bx + bw / 2, 56, f"{int(round(pct))}%", font(F_BLACK, 52), WHITE)
        text_c(d, bx + bw / 2, 142, sp.get("label", "Kapasitas saluran"), font(F_MED, 22), MUTED)
    return lay, (cur or {}).get("badge")


def w_namecard(sp, tl):
    cw, ch = 680, 120
    lay, d = card(cw, ch, fill=(244, 246, 250, 250), r=60)
    d.ellipse([14, 14, 106, 106], fill=(30, 70, 160))
    d.ellipse([46, 32, 74, 60], fill=WHITE)
    d.pieslice([34, 62, 86, 112], 180, 360, fill=WHITE)
    d.text((126, 22), sp.get("name", ""), font=font(F_BOLD, 38), fill=(20, 30, 50))
    d.text((126, 70), sp.get("role", ""), font=font(F_MED, 24), fill=(120, 130, 150))
    return lay, None


def w_map(sp, tl):
    """Skema kawasan: sungai, rel, batas wilayah, titik rawan bernomor."""
    cw, ch = 900, 620
    lay, d = card(cw, ch, fill=(18, 44, 96, 200), r=36, outline=(60, 100, 170))
    d.text((30, 26), sp.get("title", "").upper(), font=font(F_SEMI, 20), fill=MUTED)
    bx = int(cw * sp.get("border_x", 0.68))
    if sp.get("left") or sp.get("right"):
        for yy in range(70, ch - 20, 22):
            d.line([bx, yy, bx, yy + 11], fill=OFF, width=3)
        f = font(F_BLACK, 24)
        d.text((bx - 18 - d.textlength(sp.get("left", ""), font=f), 70), sp.get("left", ""), font=f, fill=OFF)
        d.text((bx + 18, 70), sp.get("right", ""), font=f, fill=OFF)
    ry = int(ch * sp.get("rail_y", 0.5))
    if sp.get("rail"):
        d.line([20, ry - 8, cw - 20, ry - 8], fill=OFF, width=3)
        d.line([20, ry + 8, cw - 20, ry + 8], fill=OFF, width=3)
        for x in range(26, cw - 20, 16):
            d.line([x, ry - 12, x, ry + 12], fill=OFF, width=2)
        d.text((30, ry + 26), sp["rail"], font=font(F_MED, 22), fill=MUTED)
    rx = cw * sp.get("river_x", 0.32)
    pts = [(rx + 46 * math.sin(y / 70), y) for y in range(60, ch - 10, 6)]
    d.line(pts, fill=(80, 150, 255), width=16, joint="curve")
    d.line(pts, fill=(150, 200, 255), width=5, joint="curve")
    if sp.get("place"):
        f = font(F_MED, 22)
        tw = d.textlength(sp["place"], font=f)
        rr(d, [cw - 60 - tw - 40, ch - 110, cw - 40, ch - 66], 22, fill=(70, 100, 160))
        d.text((cw - 60 - tw - 20, ch - 100), sp["place"], font=f, fill=OFF)
    for k, pin in enumerate(sp.get("pins", [])):
        p = ease_back((tl - pin["t"]) / 0.35)
        if p <= 0:
            continue
        x = cw * pin["x"] if pin["x"] != "river" else rx + 46 * math.sin(ry / 70)
        y = ch * pin["y"] if pin["y"] != "rail" else ry
        r = 26 * p
        pul = (tl - pin["t"]) % 1.2 / 1.2
        d.ellipse([x - r - 16 * pul, y - r - 16 * pul, x + r + 16 * pul, y + r + 16 * pul],
                  outline=(255, 90, 90, int(200 * (1 - pul))), width=3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=WHITE, width=3)
        if p > 0.6:
            text_c(d, x, y - 17, str(k + 1), font(F_BLACK, 28), WHITE)
    return lay, None


def w_alert(sp, tl):
    cw, ch = 860, 230
    lay, d = card(cw, ch, fill=(244, 246, 250, 250), r=26)
    d.rounded_rectangle([0, 0, cw - 1, 64], 26, fill=ORANGE)
    d.rectangle([0, 40, cw - 1, 64], fill=ORANGE)
    d.polygon([(30, 50), (46, 18), (62, 50)], fill=WHITE)
    d.text((42, 22), "!", font=font(F_BLACK, 24), fill=ORANGE)
    d.text((80, 16), sp.get("header", "PERINGATAN DINI BMKG"), font=font(F_BOLD, 28), fill=WHITE)
    tp = ease_out((tl - sp.get("title_t", 0.3)) / 0.4)
    cloud(d, 72, 130, 30, (110, 140, 200))
    col = tuple(int(200 + (20 - 200) * tp) for _ in range(3))
    d.text((130, 96), sp.get("title", ""), font=font(F_BOLD, 40), fill=col)
    d.text((130, 148), sp.get("sub", ""), font=font(F_MED, 24), fill=(120, 130, 150))
    if sp.get("tag") and tl >= sp.get("tag_t", 1e9):
        f = font(F_BOLD, 24)
        tw = d.textlength(sp["tag"], font=f)
        rr(d, [cw - 50 - tw, 160, cw - 26, 200], 20, fill=RED)
        d.text((cw - 38 - tw, 166), sp["tag"], font=f, fill=WHITE)
    return lay, None


def w_checklist(sp, tl):
    items = sp["items"]
    cw, ch = 880, 60 + 130 * len(items)
    lay, d = card(cw, ch, fill=(236, 240, 246, 250), r=30)
    for k, it in enumerate(items):
        y = 40 + 130 * k
        on = tl >= it["t"]
        p = ease_back((tl - it["t"]) / 0.3) if on else 0
        tc = (20, 30, 50) if tl >= it["t"] - 0.6 else (160, 170, 185)
        d.text((40, y + 8), it["title"], font=font(F_BOLD, 38), fill=tc)
        d.text((40, y + 58), it.get("sub", ""), font=font(F_MED, 26), fill=(130, 140, 160))
        cx, cy = cw - 80, y + 46
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=(200, 205, 215), width=3)
        if p > 0:
            r = 30 * p
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
            if p > 0.7:
                d.line([(cx - 14, cy), (cx - 4, cy + 11), (cx + 15, cy - 11)], fill=WHITE, width=7)
        if k < len(items) - 1:
            d.line([30, y + 112, cw - 30, y + 112], fill=(210, 215, 225), width=2)
    return lay, None


def w_route(sp, tl):
    cw, ch = 820, 190
    lay, d = card(cw, ch)
    text_c(d, cw / 2, 22, sp.get("title", "").upper(), font(F_SEMI, 22), MUTED)
    x0, x1, y = 90, cw - 90, 98
    lp = ease_out(tl / 0.7)
    d.line([x0, y, x0 + (x1 - x0) * lp, y], fill=OFF, width=6)
    for x in (x0, x1):
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=WHITE)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=BLUE)
    f = font(F_BLACK, 26)
    text_c(d, x0, 132, sp.get("a", ""), f, WHITE)
    text_c(d, x1, 132, sp.get("b", ""), f, WHITE)
    if sp.get("pin_t") is not None:
        p = ease_back((tl - sp["pin_t"]) / 0.4)
        if p > 0:
            px = x0 + (x1 - x0) * sp.get("pin_x", 0.5)
            py = y - 14 - 30 * p
            d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=RED)
            d.polygon([(px - 13, py + 10), (px + 13, py + 10), (px, y - 4)], fill=RED)
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=WHITE)
    return lay, None


def w_chips(sp, tl):
    items = sp["items"]
    f = font(F_BOLD, 32)
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    widths = [int(dummy.textlength(it["text"], font=f)) + 120 for it in items]
    cw, ch = sum(widths) + 24 * (len(items) - 1), 160
    lay = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if sp.get("label"):
        lf = font(F_BOLD, 22)
        lw = d.textlength(sp["label"], font=lf) + 40
        rr(d, [(cw - lw) / 2, 0, (cw + lw) / 2, 40], 20, fill=WHITE)
        text_c(d, cw / 2, 7, sp["label"], lf, NAVY)
    x = 0
    for it, wd in zip(items, widths):
        on = ease_out((tl - it["t"]) / 0.3)
        rr(d, [x, 62, x + wd, 150], 24, fill=(244, 246, 250, int(150 + 100 * on)))
        c = tuple(int(200 + (ORANGE[i] - 200) * on) for i in range(3))
        d.ellipse([x + 22, 84, x + 66, 128], fill=c)
        tc = tuple(int(150 + (20 - 150) * on) for _ in range(3))
        d.text((x + 82, 86), it["text"], font=f, fill=tc)
        x += wd + 24
    return lay, None


def w_stat(sp, tl):
    cw = 820
    ch = 250 if sp.get("sub") else 200
    lay, d = card(cw, ch)
    d.text((40, 30), sp.get("label", "").upper(), font=font(F_SEMI, 24), fill=MUTED)
    d.text((40, 66), sp.get("value", ""), font=font(F_BLACK, 86), fill=YEL)
    if sp.get("sub"):
        d.text((40, 180), sp["sub"], font=font(F_MED, 32), fill=OFF)
    return lay, None


def fmt_num(v, sep="."):
    v = int(round(v))
    return f"{v:,}".replace(",", sep) if sep else str(v)


def w_counter(sp, tl):
    """Angka besar yang menghitung naik."""
    cw, ch = 860, 250
    lay, d = card(cw, ch)
    d.text((40, 30), sp.get("label", "").upper(), font=font(F_SEMI, 24), fill=MUTED)
    t0 = sp.get("count_t", 0.3)
    p = ease_out((tl - t0) / sp.get("count_dur", 1.3))
    v = sp.get("from", 0) + (sp["to"] - sp.get("from", 0)) * p
    num = fmt_num(v, sp.get("sep", "."))
    fn = font(F_BLACK, 120)
    d.text((40, 62), num, font=fn, fill=YEL)
    if sp.get("unit"):
        x = 40 + d.textlength(fmt_num(sp["to"], sp.get("sep", ".")), font=fn) + 26
        d.text((x, 122), sp["unit"], font=font(F_BOLD, 52), fill=WHITE)
    if sp.get("sub"):
        f = font(F_MED, 26)
        d.text((cw - 40 - d.textlength(sp["sub"], font=f), ch - 52), sp["sub"], font=f, fill=OFF)
    if p > 0.98 and tl - t0 < sp.get("count_dur", 1.3) + 0.4:   # kilau saat angka selesai
        k = (tl - t0 - sp.get("count_dur", 1.3) * 0.98) / 0.4
        d.rounded_rectangle([2, 2, cw - 3, ch - 3], 34, outline=YEL + (int(255 * (1 - clamp(k))),), width=6)
    return lay, None


def w_bars(sp, tl):
    """Batang peringkat yang tumbuh, satu baris disorot."""
    items = sp["items"]
    cw, ch = 900, 100 + 150 * len(items)
    lay, d = card(cw, ch)
    d.text((40, 32), sp.get("label", "").upper(), font=font(F_SEMI, 24), fill=MUTED)
    mx = sp.get("max") or max(it["value"] for it in items) * 1.08
    for k, it in enumerate(items):
        y = 90 + 150 * k
        p = ease_out((tl - it["t"]) / 0.9)
        a = clamp((tl - it["t"]) / 0.2)
        if a <= 0:
            continue
        hl = it.get("hl")
        col = YEL if hl else (90, 130, 200)
        rc = RED if hl else (60, 90, 150)
        d.ellipse([40, y, 110, y + 70], fill=rc)
        text_c(d, 75, y + 16, it.get("rank", ""), font(F_BLACK, 30), WHITE)
        d.text((130, y + 2), it["name"], font=font(F_BOLD, 34), fill=WHITE)
        bw = (cw - 300) * it["value"] / mx * p
        rr(d, [130, y + 54, 130 + max(bw, 24), y + 96], 21, fill=col)
        d.text((150 + max(bw, 24), y + 54), fmt_num(it["value"] * p) + sp.get("unit", ""),
               font=font(F_BLACK, 36), fill=YEL if hl else OFF)
    return lay, None


WIDGETS = {
    "gauge": (w_gauge, 1080), "toggle": (w_toggle, 1090), "person": (w_person, 800),
    "flow": (w_flow, 1080), "namecard": (w_namecard, 330), "map": (w_map, 820),
    "alert": (w_alert, 1070), "checklist": (w_checklist, 820), "route": (w_route, 1060),
    "chips": (w_chips, 1090), "stat": (w_stat, 1070),
    "counter": (w_counter, 1060), "bars": (w_bars, 1000),
}


def stamp_layer(text):
    f = font(F_BLACK, 58)
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tw = int(dummy.textlength(text, font=f))
    lay = Image.new("RGBA", (tw + 60, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, [4, 4, tw + 56, 106], 12, outline=RED, width=7)
    d.text((30, 18), text, font=f, fill=RED)
    return lay.rotate(-7, expand=True, resample=Image.BICUBIC)


def badge_layer(text):
    f = font(F_BOLD, 24)
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tw = int(dummy.textlength(text, font=f))
    lay = Image.new("RGBA", (tw + 36, 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, [0, 0, tw + 35, 43], 22, fill=RED)
    d.text((18, 8), text, font=f, fill=WHITE)
    return lay


def tag_layer(text):
    f = font(F_BOLD, 24)
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tw = int(dummy.textlength(text, font=f))
    lay = Image.new("RGBA", (tw + 70, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, [0, 0, tw + 69, 49], 25, fill=(20, 24, 36, 200))
    d.ellipse([20, 17, 36, 33], fill=RED)
    d.text((48, 11), text, font=f, fill=WHITE)
    return lay


# ---------------------------------------------------------------- reel
_img_cache = {}


def load_png(path, width):
    key = (str(path), width)
    if key not in _img_cache:
        im = Image.open(path).convert("RGBA")
        im = im.crop(im.getbbox())
        _img_cache[key] = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return _img_cache[key]


_rain = np.random.default_rng(11).random((110, 4))


def rain_layer(tg, strength=1.0):
    """Garis hujan miring yang jatuh terus (waktu global, mulus antaradegan)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, sp, ln in _rain:
        speed = 1400 + 900 * sp
        L = 40 + 70 * ln
        y = (y0 * (H + 300) + tg * speed) % (H + 300) - 150
        x = (x0 * (W + 200) - (y * 0.18)) % (W + 200) - 100
        a = int((60 + 90 * ln) * strength)
        d.line([x, y, x - L * 0.18, y + L], fill=(150, 195, 255, a), width=3 if ln > 0.6 else 2)
    return lay


def kicker_layer(text):
    f = font(F_BLACK, 34)
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tw = int(dummy.textlength(text, font=f))
    lay = Image.new("RGBA", (tw + 64, 66), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, [0, 0, tw + 63, 65], 33, fill=YEL)
    d.text((32, 12), text, font=f, fill=NAVY)
    return lay


class Reel:
    def __init__(self, path):
        self.path = Path(path)
        self.root = self.path.parent
        self.spec = json.loads(self.path.read_text())
        self.shade = shade_layer()
        self._plan()

    # -- rencana waktu
    def _plan(self):
        sc = self.spec["scenes"]
        tokens, owner = [], []
        for i, s in enumerate(sc):
            s["_words"] = parse_text(s.get("text", ""))
            for w, _ in s["_words"]:
                tokens.append(w)
                owner.append(i)
        vo = self.spec.get("voiceover")
        times = None
        self.vo_dur = 0
        if vo:
            vo = self.root / vo
            self.vo_dur = duration(vo)
            if self.spec.get("words") and (self.root / self.spec["words"]).exists():
                times = align_times(tokens, json.loads((self.root / self.spec["words"]).read_text()))
            if times is None:
                bounds, k = [], 0
                for sc_ in sc:
                    if sc_["_words"]:
                        bounds.append(k)
                    k += len(sc_["_words"])
                times, _ = estimate_times(tokens, vo, bounds)
            times = [t + VO_DELAY for t in times]
        # waktu tiap adegan
        k = 0
        for s in sc:
            n = len(s["_words"])
            s["_wt"] = times[k:k + n] if (times and n) else None
            k += n
        if times:
            timed = [s for s in sc if s["_wt"]]
            for j, s in enumerate(timed):
                s["_start"] = 0.0 if j == 0 else s["_wt"][0] - 0.15
            for j, s in enumerate(timed):
                s["_end"] = timed[j + 1]["_start"] if j + 1 < len(timed) else \
                    max(s["_start"] + 1.5, VO_DELAY + self.vo_dur + 0.4)
        t = 0.0
        for s in sc:
            if s["_wt"]:
                t = s["_end"]
                continue
            n = len(s["_words"])
            dur = s.get("dur", max(2.6, 0.36 * n + 1.0) if n else 3.5)
            s["_start"], s["_end"] = t, t + dur
            s["_wt"] = [t + 0.25 + j * (dur * 0.7 / max(n, 1)) for j in range(n)]
            t += dur
        self.total = sc[-1]["_end"]
        for s in sc:
            s["_dur"] = s["_end"] - s["_start"]
            s["_layout"], s["_caph"] = layout_words(s["_words"]) if s["_words"] else ([], 0)
            self._resolve(s)

    def _when(self, s, key, default=0.0):
        """Ubah 'at' (detik / '@kata') jadi waktu lokal adegan."""
        if key is None:
            return default
        if isinstance(key, (int, float)):
            return float(key)
        if isinstance(key, str) and key.startswith("@"):
            target = norm(key[1:])
            for (w, _), t in zip(s["_words"], s["_wt"]):
                if norm(w).startswith(target):
                    return t - s["_start"]
            print(f"  ! kata '{key}' tidak ada di teks adegan: {s.get('text', '')[:40]}")
        return default

    def _resolve(self, s):
        wg = s.get("widget")
        if wg:
            for st in wg.get("steps", []):
                st["t"] = self._when(s, st.get("at"), 0.2)
            for it in wg.get("items", []):
                it["t"] = self._when(s, it.get("at"), 0.4)
            for pin in wg.get("pins", []):
                pin["t"] = self._when(s, pin.get("at"), 0.6)
            for key in ("off", "tag", "pin", "arrow", "title", "badge", "count"):
                if key + "_at" in wg:
                    wg[key + "_t"] = self._when(s, wg[key + "_at"], 0.5)
            wg["_in"] = self._when(s, wg.get("in"), 0.15)
        if s.get("illus"):
            s["illus"]["_t"] = self._when(s, s["illus"].get("at"), 0.1)
        if s.get("stamp"):
            s["stamp"]["_t"] = self._when(s, s["stamp"].get("at"), 0.8)
            s["stamp"]["_lay"] = stamp_layer(s["stamp"]["text"])
        if s.get("bg") is None and s.get("type") != "outro":
            s["bg"] = {"navy": True}

    # -- gambar satu adegan
    def draw_scene(self, s, bg, tl):
        if s.get("type") == "outro":
            return self.draw_outro(s, tl)
        dur = s["_dur"]
        base = bg.frame(tl)
        bl = 0.0
        if tl < TR_IN:
            bl = 1 - ease_out(tl / TR_IN)
        if tl > dur - TR_OUT:
            bl = max(bl, ease_io((tl - (dur - TR_OUT)) / TR_OUT))
        base = blur(base, bl * 1.6).convert("RGBA")
        if bg.kind != "navy":
            base.alpha_composite(self.shade)
        out_a = 1 - ease_io((tl - (dur - TR_OUT)) / TR_OUT)
        is_navy = bg.kind == "navy"
        tg = s["_start"] + tl

        # efek hujan
        if s.get("fx") == "rain":
            base.alpha_composite(rain_layer(tg, s.get("fx_strength", 1.0)))

        # label atas (kicker)
        if s.get("kicker"):
            p = ease_back(tl / 0.45)
            paste(base, kicker_layer(s["kicker"]), W / 2, s.get("kicker_y", 300) - 50 * (1 - clamp(p)),
                  alpha=clamp(tl / 0.25) * out_a, scale=max(0.5, p))

        # ilustrasi: muncul memantul lalu mengambang
        il = s.get("illus")
        if il:
            img = load_png(self.root / il["src"], il.get("w", 760))
            t_in = tl - il.get("_t", 0.1)
            if t_in > 0:
                p = ease_back(t_in / 0.55)
                bob = 10 * math.sin(2 * math.pi * tg / 3.2)
                breathe = 1 + 0.012 * math.sin(2 * math.pi * tg / 4.1)
                paste(base, img, W / 2, il.get("y", 660) + bob + 60 * (1 - clamp(p)),
                      alpha=clamp(t_in / 0.25) * out_a, scale=max(0.3, p) * breathe)

        # judul besar
        if s.get("title"):
            p = ease_out(tl / 0.5)
            size = 190
            d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
            while size > 80 and d.textlength(s["title"], font=font(F_BLACK, size)) > 920:
                size -= 6
            f = font(F_BLACK, size)
            lay = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            text_c(d, W / 2, 10, s["title"], f, WHITE)
            gone = 1 - ease_io((tl - s.get("title_out", 1.4)) / 0.4)
            paste(base, lay, W / 2, 1020, alpha=p * gone * out_a, scale=1.25 - 0.25 * p)

        # widget
        wg = s.get("widget")
        if wg:
            fn, cy = WIDGETS[wg["type"]]
            cy = wg.get("y", cy if not is_navy or wg["type"] in ("namecard",) else cy)
            ti = tl - wg["_in"]
            if ti > 0:
                lay, badge = fn(wg, tl)
                p = ease_out(ti / 0.4)
                paste(base, shadow(lay), W / 2, cy + 40 * (1 - p), alpha=p * out_a, scale=0.94 + 0.06 * p)
                if badge:
                    bl_ = badge_layer(badge)
                    paste(base, bl_, W / 2 + lay.width / 2 - bl_.width / 2 - 10, cy + lay.height / 2 - 6,
                          alpha=out_a)
                if wg.get("badge") and tl >= wg.get("badge_t", 1e9):
                    bl_ = badge_layer(wg["badge"])
                    bp = ease_back((tl - wg["badge_t"]) / 0.3)
                    paste(base, bl_, W / 2, cy - lay.height / 2, alpha=clamp(bp) * out_a, scale=max(0.3, bp))
            if wg.get("second"):
                sw = wg["second"]
                fn2, cy2 = WIDGETS[sw["type"]]
                lay2, _ = fn2(sw, tl)
                paste(base, shadow(lay2), W / 2, sw.get("y", cy2), alpha=ease_out(tl / 0.4) * out_a)

        # label video warga
        if s.get("tag"):
            paste(base, tag_layer(s["tag"]), W / 2, (wg.get("y", WIDGETS[wg["type"]][1]) - 150) if wg else 960,
                  alpha=ease_out(tl / 0.3) * out_a)

        # stempel
        st = s.get("stamp")
        if st and tl >= st["_t"]:
            p = clamp((tl - st["_t"]) / 0.18)
            cy = st.get("y", (WIDGETS[wg["type"]][1] + 120) if wg else 1150)
            paste(base, st["_lay"], W / 2 + st.get("dx", 160), cy, alpha=p * out_a, scale=1.8 - 0.8 * ease_out(p))

        # teks per kata
        self.draw_caption(base, s, tl, out_a)

        # kaki: kredit + merek
        d = ImageDraw.Draw(base)
        cred = s.get("credit", self.spec.get("credit_default", ""))
        if cred:
            text_c(d, W / 2, 1712, cred, font(F_MED, 22), (215, 222, 234))
        f = font(F_MED, 24)
        t1, t2 = "© 2026 ", "@jabar_tren"
        w1, w2 = d.textlength(t1, font=f), d.textlength(t2, font=font(F_BOLD, 24))
        x = (W - w1 - w2) / 2
        d.text((x, 1748), t1, font=f, fill=(215, 222, 234))
        d.text((x + w1, 1748), t2, font=font(F_BOLD, 24), fill=WHITE)
        lg = logo(86)
        base.alpha_composite(lg, (56, 70))
        d = ImageDraw.Draw(base)
        d.rectangle([0, 0, W, 9], fill=(255, 255, 255, 40))
        d.rectangle([0, 0, int(W * clamp(tg / self.total)), 9], fill=YEL)
        return base.convert("RGB")

    def draw_caption(self, base, s, tl, out_a):
        if not s["_layout"]:
            return
        tg = s["_start"] + tl
        lay = Image.new("RGBA", (W, int(s["_caph"]) + 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        wts = s["_wt"]
        karaoke = s.get("karaoke", self.spec.get("karaoke", True))
        for k, ((w, st, x, by), wt) in enumerate(zip(s["_layout"], wts)):
            p = (tg - wt) / WORD_IN
            if p <= 0:
                continue
            a = ease_out(p)
            fpath, size, col = STYLE_FONTS[st]
            f = font(fpath, size)
            dy = 22 * (1 - a)
            by2 = by + dy + 10
            nxt = wts[k + 1] if k + 1 < len(wts) else wt + 0.6
            active = karaoke and wt <= tg < max(nxt, wt + 0.18)
            if active:
                x0, y0, x1, y1 = f.getbbox(w, anchor="ls")
                pp = ease_back((tg - wt) / 0.16)
                pad = 8 * clamp(pp, 0, 1.3)
                rr(d, [x + x0 - pad, by2 + y0 - pad, x + x1 + pad, by2 + y1 + pad], 12,
                   fill=YEL + (int(255 * a),))
                d.text((x, by2), w, font=f, fill=NAVY + (255,), anchor="ls")
                continue
            d.text((x + 2, by2 + 3), w, font=f, fill=(0, 0, 0, int(120 * a)), anchor="ls")
            d.text((x, by2), w, font=f, fill=col + (int(255 * a),), anchor="ls")
        cy = s.get("cap_y", CAP_Y)
        paste(base, lay, W / 2, cy + lay.height / 2 - 10, alpha=out_a)

    def draw_outro(self, s, tl):
        dur = s["_dur"]
        base = navy_bg(7).convert("RGBA")
        d = ImageDraw.Draw(base)
        p = ease_out(tl / 0.6)
        logo_t = dur - 1.4
        ph_a = 1 - ease_io((tl - logo_t) / 0.35)
        # ponsel
        pw, phh = 540, 1000
        phone = Image.new("RGBA", (pw, phh), (0, 0, 0, 0))
        pd = ImageDraw.Draw(phone)
        rr(pd, [0, 0, pw - 1, phh - 1], 70, fill=(14, 16, 22))
        rr(pd, [14, 14, pw - 15, phh - 15], 58, fill=WHITE)
        rr(pd, [pw / 2 - 70, 28, pw / 2 + 70, 60], 16, fill=(14, 16, 22))
        pd.rectangle([14, 80, pw - 15, 170], fill=NAVY)
        lg = logo(70)
        phone.alpha_composite(lg, (40, 92))
        pd.text((130, 108), "@jabar_tren", font=font(F_BOLD, 34), fill=WHITE)
        th = s.get("_thumb")
        if th is None and s.get("thumb"):
            th = cover(Image.open(self.root / s["thumb"]).convert("RGB"), pw - 28, 300)
            s["_thumb"] = th
        if th is not None:
            phone.paste(th, (14, 170))
        else:
            pd.rectangle([14, 170, pw - 15, 470], fill=(200, 210, 225))
        rr(pd, [40, 492, 170, 530], 19, fill=RED)
        pd.text((58, 498), s.get("label", "JABAR"), font=font(F_BOLD, 22), fill=WHITE)
        hf = font(F_BOLD, 36)
        words, line, yy = s.get("headline", "").split(), "", 552
        for w in words:
            tst = (line + " " + w).strip()
            if pd.textlength(tst, font=hf) > pw - 90:
                pd.text((40, yy), line, font=hf, fill=(20, 30, 50))
                yy += 46
                line = w
            else:
                line = tst
        pd.text((40, yy), line, font=hf, fill=(20, 30, 50))
        yy += 70
        for k in range(6):
            pd.rounded_rectangle([40, yy + k * 34, pw - 40 - (k % 3) * 60, yy + k * 34 + 14], 7,
                                 fill=(222, 226, 234))
        paste(base, shadow(phone, 30, 14, 140), W / 2, 760 + 60 * (1 - p), alpha=p * ph_a)
        # bilah pencarian yang mengetik sendiri
        handle = s.get("handle", "@jabar_tren")
        n = int(clamp((tl - 0.6) / 1.2) * len(handle))
        bar = Image.new("RGBA", (860, 110), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bar)
        rr(bd, [0, 0, 859, 109], 55, fill=WHITE)
        bd.text((50, 26), handle[:n] + ("|" if int(tl * 2) % 2 == 0 else ""), font=font(F_BOLD, 48),
                fill=(20, 30, 50))
        bd.ellipse([760, 15, 840, 95], fill=YEL)
        bd.polygon([(788, 35), (818, 55), (788, 75)], fill=NAVY)
        paste(base, bar, W / 2, 1420, alpha=p * ph_a)
        # logo penutup
        lp = ease_out((tl - logo_t) / 0.5)
        if lp > 0:
            lg = logo(260)
            paste(base, lg, W / 2, 860, alpha=lp, scale=0.85 + 0.15 * lp)
            lay = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            text_c(ld, W / 2, 0, "Ikuti @jabar_tren", font(F_BOLD, 52), WHITE)
            text_c(ld, W / 2, 70, "#lebihtahujabar", font(F_SEMI, 34), YEL)
            paste(base, lay, W / 2, 1100, alpha=lp)
        fade_in = 1 - ease_out(tl / 0.3)
        out = base.convert("RGB")
        if fade_in > 0.02:
            out = Image.blend(out, blur(out, 1.5), fade_in)
        return out

    # -- render
    def scene_at(self, t):
        for i, s in enumerate(self.spec["scenes"]):
            if s["_start"] <= t < s["_end"]:
                return i, s
        return len(self.spec["scenes"]) - 1, self.spec["scenes"][-1]

    def stills(self, times, out_dir):
        cache = {}
        paths = []
        for t in times:
            i, s = self.scene_at(t)
            if i not in cache:
                cache[i] = Background(s.get("bg") or {"navy": True}, self.root, s["_dur"])
            img = self.draw_scene(s, cache[i], t - s["_start"])
            p = out_dir / f"still_{t:05.2f}.jpg"
            img.save(p)
            paths.append(p)
        for b in cache.values():
            b.close()
        return paths

    def sheet(self, out):
        ts = [x + 0.6 for x in range(int(self.total))]
        tmp = self.root / "_stills"
        tmp.mkdir(exist_ok=True)
        ps = self.stills(ts, tmp)
        cols = 6
        rows = math.ceil(len(ps) / cols)
        tw, th = 270, 480
        sheet = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
        for k, p in enumerate(ps):
            sheet.paste(Image.open(p).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
            p.unlink()
        tmp.rmdir()
        sheet.save(out, quality=85)
        return out

    def render(self, out):
        sc = self.spec["scenes"]
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
             "-crf", "20", "-pix_fmt", "yuv420p", str(self.root / "_video.mp4")],
            stdin=subprocess.PIPE)
        nframes = int(round(self.total * FPS))
        cur, bg = -1, None
        for fi in range(nframes):
            t = fi / FPS
            i, s = self.scene_at(t)
            if i != cur:
                if bg:
                    bg.close()
                bg = Background(s.get("bg") or {"navy": True}, self.root, s["_dur"]) \
                    if s.get("type") != "outro" else None
                cur = i
                print(f"  adegan {i + 1}/{len(sc)}  {s['_start']:.1f}-{s['_end']:.1f} dtk")
            enc.stdin.write(self.draw_scene(s, bg, t - s["_start"]).tobytes())
        enc.stdin.close()
        enc.wait()
        self.mux(out)

    def mux(self, out):
        vid = self.root / "_video.mp4"
        ins, filt, maps = ["-i", str(vid)], [], []
        k = 1
        vo, mu = self.spec.get("voiceover"), self.spec.get("music")
        if vo:
            ins += ["-i", str(self.root / vo)]
            filt.append(f"[{k}:a]adelay={int(VO_DELAY * 1000)}|{int(VO_DELAY * 1000)},apad[vo]")
            maps.append("[vo]")
            k += 1
        if mu:
            vol = self.spec.get("music_vol", 0.12 if vo else 0.8)
            ins += ["-stream_loop", "-1", "-i", str(self.root / mu)]
            filt.append(f"[{k}:a]volume={vol},afade=t=in:st=0:d=0.5,"
                        f"afade=t=out:st={self.total - 1.5:.2f}:d=1.5[mu]")
            maps.append("[mu]")
            k += 1
        if not maps:
            ins += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
            fc = ["-map", "0:v", "-map", "1:a"]
        else:
            mix = "".join(maps)
            filt.append(f"{mix}amix=inputs={len(maps)}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
            fc = ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, *fc, "-t", f"{self.total:.2f}",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                        "-movflags", "+faststart", str(out)], check=True)
        vid.unlink()


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    reel = Reel(args[0])
    print(f"Total {reel.total:.1f} dtk, {len(reel.spec['scenes'])} adegan")
    if "--still" in args:
        ts = [float(x) for x in args[args.index("--still") + 1:]]
        for p in reel.stills(ts, reel.root):
            print(p)
    elif "--sheet" in args:
        print(reel.sheet(reel.root / "sheet.jpg"))
    else:
        out = reel.root / "reel.mp4"
        reel.render(out)
        print(out, f"{duration(out):.1f} dtk")


if __name__ == "__main__":
    main()
