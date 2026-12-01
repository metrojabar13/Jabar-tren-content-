"""Reel bergerak: latar Ken Burns, elemen teks masuk bertahap, transisi bervariasi.

Dipakai oleh render.py untuk format reel. Tiap slide dipecah jadi:
- latar (foto + lapisan navy, atau navy + ornamen) yang dirender 12% lebih besar
  supaya bisa di-zoom/geser pelan;
- lapisan depan transparan (teks, ilustrasi, header, footer) yang dipotong jadi
  blok-blok horizontal; tiap blok muncul bergantian dari bawah.
"""
import math
import subprocess

from PIL import Image, ImageDraw

FPS = 30
TR = 0.4           # durasi transisi (detik)
INTRO = 0.5        # durasi animasi masuk tiap blok
STAGGER = 0.11     # jeda antar blok
RISE = 60          # jarak naik (px)
OVER = 1.12        # latar dirender lebih besar untuk ruang gerak
MOVES = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
TRANS = ["push_left", "push_up", "zoom", "push_left", "push_up"]


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ornament_bg(w, h, navy, navy2, accent, seed):
    """Latar navy dengan ornamen halus supaya gerak kamera terasa."""
    img = Image.new("RGB", (w, h), navy)
    d = ImageDraw.Draw(img)
    cx, cy = (0.85 if seed % 2 else 0.15) * w, (0.3 + 0.1 * (seed % 3)) * h
    for k, r in enumerate((0.55, 0.42, 0.3)):
        rr = r * w
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=navy2, width=6 - k)
    for i in range(0, w, 90):
        for j in range(int(h * 0.62), h, 90):
            d.ellipse([i + 40, j + 40, i + 46, j + 46], fill=navy2)
    d.rectangle([0, h - 18, w, h], fill=navy2)
    return img


def split_blocks(fg, w, h, top_static=250, bottom_static=300, gap=10):
    """Potong lapisan depan jadi blok berdasarkan baris kosong (alpha 0)."""
    a = fg.getchannel("A")
    rows = []
    data = a.resize((w // 4, h)).load()  # perkecil lebar biar cepat
    for y in range(h):
        rows.append(any(data[x, y] > 8 for x in range(w // 4)))
    blocks, y = [], 0
    while y < h:
        if not rows[y]:
            y += 1
            continue
        y0 = y
        empty = 0
        while y < h and empty < gap:
            empty = 0 if rows[y] else empty + 1
            y += 1
        y1 = y - empty
        static = y1 <= top_static or y0 >= h - bottom_static
        blocks.append((fg.crop((0, y0, w, y1)), y0, static))
    return blocks


def fade(img, f):
    if f >= 0.999:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * f)))
    return out


def bg_frame(bg, w, h, move, p):
    """Ambil potongan w x h dari latar besar sesuai gerak kamera (p = 0..1)."""
    bw, bh = bg.size
    if move == "zoom_in":
        z = 1 + 0.10 * p
    elif move == "zoom_out":
        z = 1.10 - 0.10 * p
    else:
        z = 1.06
    cw, ch = bw / z, bh / z
    cx = bw / 2
    if move == "pan_right":
        cx = lerp_clamp(cw / 2, bw - cw / 2, 0.15 + 0.7 * p)
    elif move == "pan_left":
        cx = lerp_clamp(cw / 2, bw - cw / 2, 0.85 - 0.7 * p)
    cy = bh / 2
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return bg.resize((w, h), Image.BILINEAR, box=box)


def lerp_clamp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def slide_frame(sl, lt, w, h, idx):
    """Gambar satu slide pada waktu lokal lt (detik sejak slide mulai)."""
    p = lt / max(sl["dur"], 0.1)
    frame = bg_frame(sl["bg"], w, h, MOVES[idx % len(MOVES)], max(0.0, min(1.0, p)))
    frame = frame.convert("RGBA")
    k = 0
    for blk, y0, static in sl["blocks"]:
        if static:
            frame.alpha_composite(blk, (0, y0))
            continue
        e = ease_out((lt - k * STAGGER) / INTRO)
        k += 1
        if e <= 0:
            continue
        dy = int(RISE * (1 - e))
        if blk.height > 300:  # ilustrasi/blok besar: goyang pelan
            dy += int(6 * math.sin(lt * 1.6))
        frame.alpha_composite(fade(blk, e), (0, y0 + dy))
    return frame


def transition(a, b, kind, e, w, h):
    out = Image.new("RGBA", (w, h))
    if kind == "push_left":
        dx = int(w * e)
        out.paste(a, (-dx, 0))
        out.paste(b, (w - dx, 0))
    elif kind == "push_up":
        dy = int(h * e)
        out.paste(a, (0, -dy))
        out.paste(b, (0, h - dy))
    else:  # zoom: A membesar & memudar, B mengecil masuk
        za = 1 + 0.18 * e
        aa = a.resize((int(w * za), int(h * za)), Image.BILINEAR)
        out.paste(aa, (-(aa.width - w) // 2, -(aa.height - h) // 2))
        zb = 0.88 + 0.12 * e
        bb = b.resize((int(w * zb), int(h * zb)), Image.BILINEAR)
        bb = fade(bb, e)
        out.alpha_composite(bb, ((w - bb.width) // 2, (h - bb.height) // 2))
    return out


def render_video(slides, w, h, out_mp4):
    """slides: list of dict(bg=Image besar, blocks=[...], dur=detik). Tulis video tanpa audio."""
    starts, t = [], 0.0
    for s in slides:
        starts.append(t)
        t += s["dur"]
    total = t
    n = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast",
                           str(out_mp4)], stdin=subprocess.PIPE)
    for fi in range(n):
        t = fi / FPS
        i = max(j for j in range(len(slides)) if starts[j] <= t)
        end = starts[i] + slides[i]["dur"]
        lt = t - starts[i] + (TR if i > 0 else 0)
        fa = slide_frame(slides[i], lt, w, h, i)
        if i + 1 < len(slides) and t > end - TR:
            e = ease_io((t - (end - TR)) / TR)
            fb = slide_frame(slides[i + 1], t - (end - TR), w, h, i + 1)
            fa = transition(fa, fb, TRANS[i % len(TRANS)], e, w, h)
        ff.stdin.write(fa.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return total
