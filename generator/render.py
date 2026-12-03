"""Generator konten @jabar_tren.

Membaca satu file konten (JSON) lalu membuat:
  - carousel: slide JPEG 1080x1350 (4:5)
  - reel:     slide 1080x1920 (9:16) lalu digabung jadi MP4 dengan ffmpeg

Pemakaian:
  python3 generator/render.py posts/2026-11-28/post.json

Hasil disimpan di folder yang sama dengan post.json.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path("/usr/share/fonts/opentype/inter")
F_BLACK = FONT_DIR / "InterDisplay-Black.otf"
F_BOLD = FONT_DIR / "InterDisplay-Bold.otf"
F_MED = FONT_DIR / "Inter-Medium.otf"
F_SEMI = FONT_DIR / "Inter-SemiBold.otf"

# Identitas visual: navy + putih, aksen kuning tipis untuk penanda.
NAVY = (11, 31, 58)
NAVY_2 = (20, 46, 84)
WHITE = (255, 255, 255)
MUTED = (178, 193, 214)
ACCENT = (255, 199, 44)

COND_COLORS = {
    "Cerah": (255, 214, 102), "Cerah Berawan": (255, 226, 150), "Berawan": (178, 193, 214),
    "Berawan Tebal": (150, 165, 190), "Kabut": (178, 193, 214), "Udara Kabur": (178, 193, 214),
    "Hujan Ringan": (120, 190, 255), "Hujan Sedang": (60, 150, 255),
    "Hujan Lebat": (255, 120, 90), "Hujan Petir": (255, 95, 95), "Petir": (255, 95, 95),
}

HANDLE = "@jabar_tren"
TAGLINE = "#lebihtahujabar"


def font(path, size):
    return ImageFont.truetype(str(path), size)


def wrap(draw, text, fnt, max_w, max_words=6):
    """Pecah teks per baris: muat di lebar max_w dan maks. max_words kata."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), []
        for w in words:
            trial = " ".join(cur + [w])
            if cur and (draw.textlength(trial, font=fnt) > max_w or len(cur) >= max_words):
                lines.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        lines.append(" ".join(cur))
    return lines


def fit_text(draw, text, path, start, min_size, max_w, max_h, spacing=1.12, max_words=6):
    """Cari ukuran font terbesar yang muat di kotak."""
    size = start
    while size >= min_size:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_w, max_words)
        h = int(len(lines) * size * spacing)
        if h <= max_h and all(draw.textlength(l, font=fnt) <= max_w for l in lines):
            return fnt, lines, size
        size -= 4
    fnt = font(path, min_size)
    return fnt, wrap(draw, text, fnt, max_w, max_words), min_size


def draw_lines(draw, lines, fnt, size, x, y, fill, spacing=1.12, highlight=None):
    for line in lines:
        if highlight and any(h.lower() in line.lower() for h in highlight):
            draw.text((x, y), line, font=fnt, fill=ACCENT)
        else:
            draw.text((x, y), line, font=fnt, fill=fill)
        y += int(size * spacing)
    return y


def base(w, h, photo=None, layout="full", split_at=0.5):
    img = Image.new("RGB", (w, h), NAVY)
    if photo and layout == "split":
        # Foto terang di setengah bawah, menyatu ke navy lewat gradasi di atasnya.
        ph = Image.open(photo).convert("RGB")
        top = int(h * split_at)
        ph_h = h - top
        scale = max(w / ph.width, ph_h / ph.height)
        ph = ph.resize((int(ph.width * scale) + 1, int(ph.height * scale) + 1), Image.LANCZOS)
        left, ptop = (ph.width - w) // 2, (ph.height - ph_h) // 2
        img.paste(ph.crop((left, ptop, left + w, ptop + ph_h)), (0, top))
        overlay = Image.new("RGBA", (w, h))
        od = ImageDraw.Draw(overlay)
        fade = 200
        for y in range(top, top + fade):
            a = int(255 * (1 - (y - top) / fade) ** 1.6)
            od.line([(0, y), (w, y)], fill=NAVY + (a,))
        for y in range(h - 260, h):  # gelap di bawah supaya footer terbaca
            a = int(235 * ((y - (h - 260)) / 260) ** 1.2)
            od.line([(0, y), (w, y)], fill=NAVY + (a,))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    elif photo:
        # Foto dipotong pas ukuran, lalu ditutup lapisan navy bergradasi
        # supaya teks putih tetap terbaca dan warna khas akun tetap terjaga.
        ph = Image.open(photo).convert("RGB")
        scale = max(w / ph.width, h / ph.height)
        ph = ph.resize((int(ph.width * scale) + 1, int(ph.height * scale) + 1), Image.LANCZOS)
        left, top = (ph.width - w) // 2, (ph.height - h) // 2
        img.paste(ph.crop((left, top, left + w, top + h)))
        overlay = Image.new("RGBA", (w, h))
        od = ImageDraw.Draw(overlay)
        for y in range(h):
            # atas agak terang (foto kelihatan), bawah gelap (area teks)
            a = int(190 + 45 * (y / h))
            od.line([(0, y), (w, y)], fill=NAVY + (a,))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img)
    # pita dekoratif bawah
    d.rectangle([0, h - 14, w, h], fill=NAVY_2)
    return img, d


LOGO = Path(__file__).resolve().parent.parent / "aset" / "logo" / "b3-lencana-transparan.png"
_logo_cache = {}


def logo(height):
    if height not in _logo_cache:
        im = Image.open(LOGO).convert("RGBA")
        _logo_cache[height] = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    return _logo_cache[height]


def header(img, d, w, pad, label):
    d.rectangle([pad, pad, pad + 64, pad + 10], fill=ACCENT)
    if label:
        d.text((pad, pad + 30), label.upper(), font=font(F_SEMI, 30), fill=MUTED)
    lg = logo(118)
    img.paste(lg, (w - pad - lg.width + 8, pad - 14), lg)


def footer(d, w, h, pad, idx=None, total=None, swipe=False):
    ff = font(F_MED, 30)
    d.text((pad, h - pad - 40), HANDLE + "  ·  " + TAGLINE, font=ff, fill=MUTED)
    if swipe:
        t = "Geser →"
        d.text((w - pad - d.textlength(t, font=font(F_SEMI, 34)), h - pad - 44), t,
               font=font(F_SEMI, 34), fill=ACCENT)
    elif idx is not None and total and total > 1:
        t = f"{idx}/{total}"
        d.text((w - pad - d.textlength(t, font=ff), h - pad - 40), t, font=ff, fill=MUTED)


def render_slide(slide, w, h, label, idx, total, is_reel, root, transparent=False):
    photo = root / slide["photo"] if slide.get("photo") else None
    if transparent:  # lapisan depan saja (untuk Reel bergerak)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
    else:
        img, d = base(w, h, photo, slide.get("photo_layout", "full"),
                      0.5 if slide.get("kind") == "hook" else 0.58)
    pad = 90 if is_reel else 80
    # Zona aman Reels: hindari 250px atas & 420px bawah (UI Instagram).
    top = 260 if is_reel else pad + 120
    bottom = h - (440 if is_reel else pad + 110)
    header(img, d, w, pad if not is_reel else 160, label if idx == 1 else "")
    max_w = w - 2 * pad
    kind = slide.get("kind", "body")
    ill = root / slide["illustration"] if slide.get("illustration") else None
    y = top

    if kind == "hook":
        max_h = (bottom - top) // 2 - 20 if (ill or slide.get("photo_layout") == "split") else bottom - top - 160
        fnt, lines, size = fit_text(d, slide["title"], F_BLACK, 132 if is_reel else 112, 64,
                                    max_w, max_h)
        block_h = int(len(lines) * size * 1.12)
        y = top + 10 if (ill or slide.get("photo_layout") == "split") else top + (bottom - top - block_h) // 2 - 40
        y = draw_lines(d, lines, fnt, size, pad, y, WHITE, highlight=slide.get("highlight"))
        if slide.get("sub"):
            sf = font(F_SEMI, 44)
            for l in wrap(d, slide["sub"], sf, max_w, 9):
                d.text((pad, y + 30), l, font=sf, fill=ACCENT)
                y += 58
    elif kind == "cta":
        fnt, lines, size = fit_text(d, slide["title"], F_BLACK, 104, 56, max_w, 420)
        y = top + (20 if ill else 120)
        y = draw_lines(d, lines, fnt, size, pad, y, WHITE)
        if slide.get("body"):
            bf = font(F_MED, 48)
            y += 40
            for l in wrap(d, slide["body"], bf, max_w, 12):
                d.text((pad, y), l, font=bf, fill=MUTED)
                y += 66
        # tombol follow
        bw, bh = 520, 110
        by = min(y + 80, bottom - bh)
        d.rounded_rectangle([pad, by, pad + bw, by + bh], radius=55, fill=ACCENT)
        t = "Follow " + HANDLE
        tf = font(F_BOLD, 44)
        d.text((pad + (bw - d.textlength(t, font=tf)) / 2, by + 28), t, font=tf, fill=NAVY)
        y = by + bh
    elif kind == "table":
        # Tabel cuaca: nama daerah | suhu | kondisi (warna sesuai tingkat hujan)
        y = top + 10
        fnt, lines, size = fit_text(d, slide["title"], F_BOLD, 64, 40, max_w, 160)
        y = draw_lines(d, lines, fnt, size, pad, y, WHITE) + 10
        if slide.get("subtitle"):
            d.text((pad, y), slide["subtitle"], font=font(F_MED, 30), fill=MUTED)
            y += 56
        rows = slide["rows"]
        avail = bottom - y
        rh = min(96, avail // max(len(rows), 1))
        nf, tf, cf = font(F_SEMI, 38), font(F_BOLD, 38), font(F_SEMI, 34)
        for i, r in enumerate(rows):
            if i % 2 == 0:
                d.rounded_rectangle([pad - 16, y, w - pad + 16, y + rh - 8], radius=14, fill=NAVY_2)
            cy = y + (rh - 8) / 2
            d.text((pad, cy - 22), r["name"], font=nf, fill=WHITE)
            t = r["temp"]
            d.text((pad + 430, cy - 22), t, font=tf, fill=WHITE)
            col = COND_COLORS.get(r["cond"], MUTED)
            d.ellipse([pad + 600, cy - 11, pad + 622, cy + 11], fill=col)
            d.text((pad + 636, cy - 20), r["cond"], font=cf, fill=col)
            y += rh
    else:
        y = top + 40
        if slide.get("num"):
            nf = font(F_BLACK, 150)
            d.text((pad, y - 30), str(slide["num"]), font=nf, fill=ACCENT)
            y += 170
        fnt, lines, size = fit_text(d, slide["title"], F_BOLD, 88 if is_reel else 76, 48,
                                    max_w, 420)
        y = draw_lines(d, lines, fnt, size, pad, y, WHITE)
        if slide.get("body"):
            y += 36
            bfnt, blines, bsize = fit_text(d, slide["body"], F_MED, 52 if is_reel else 44, 32,
                                           max_w, (bottom - y) // (2 if ill else 1),
                                           spacing=1.38, max_words=14)
            y = draw_lines(d, blines, bfnt, bsize, pad, y, MUTED, spacing=1.38)
        if slide.get("source"):
            sf = font(F_MED, 28)
            d.text((pad, bottom - 10), "Sumber: " + slide["source"], font=sf, fill=MUTED)

    if ill:
        # Ilustrasi mengisi ruang di bawah teks, di tengah, tanpa melewati batas aman bawah.
        im = Image.open(ill).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if bb:
            im = im.crop((max(bb[0] - 10, 0), max(bb[1] - 10, 0),
                          min(bb[2] + 10, im.width), min(bb[3] + 10, im.height)))
        area_top, area_bot = y + 30, bottom + (40 if not is_reel else 0)
        scale = min((w - 2 * pad) * 0.92 / im.width, max(area_bot - area_top, 1) / im.height)
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        img.paste(im, ((w - im.width) // 2, area_top + (area_bot - area_top - im.height) // 2), im)
        d = ImageDraw.Draw(img)

    if slide.get("source") and kind in ("hook", "cta"):
        sf = font(F_MED, 26)
        fp = pad if not is_reel else 160
        d.text((fp, h - fp - 90), "Sumber: " + slide["source"], font=sf, fill=MUTED)

    if photo:
        note = slide.get("photo_note", "Foto ilustrasi")
        nf = font(F_MED, 24)
        fp = pad if not is_reel else 160
        d.text((w - fp - d.textlength(note, font=nf), h - fp - 90), note, font=nf, fill=MUTED)

    footer(d, w, h, pad if not is_reel else 160,
           idx, total, swipe=(not is_reel and idx == 1 and (total or 0) > 1))
    return img


def make_reel(frames, out_mp4, durations, music=None, music_start=0, voiceover=None):
    """Gabungkan frame jadi MP4 9:16 dengan transisi fade + zoom pelan."""
    fps = 30
    tmp = out_mp4.parent / "_clips"
    tmp.mkdir(exist_ok=True)
    clips = []
    for i, (f, dur) in enumerate(zip(frames, durations)):
        c = tmp / f"c{i}.mp4"
        frames_n = int(dur * fps)
        vf = (f"scale=1188:2112,zoompan=z='min(1+0.0006*on,1.06)':d={frames_n}"
              f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps={fps},"
              f"fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.25}:d=0.25,format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(f),
                        "-t", str(dur), "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                        "-crf", "20", "-r", str(fps), str(c)], check=True)
        clips.append(c)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    total = sum(durations)
    if voiceover:
        # Voice over jadi audio utama; jeda 0,3 dtk di awal, dinormalkan untuk Reels.
        audio_in = ["-i", str(voiceover)]
        af = ["-af", "adelay=300|300,apad,loudnorm=I=-14:TP=-1.5"]
    elif music:
        # Musik dipotong sesuai durasi video, fade-in 0,5 dtk dan fade-out 1,5 dtk.
        audio_in = ["-ss", str(music_start), "-i", str(music)]
        af = ["-af", f"afade=t=in:st=0:d=0.5,afade=t=out:st={total - 1.5}:d=1.5,"
                     "loudnorm=I=-14:TP=-1.5"]
    else:
        audio_in = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        af = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), *audio_in, "-map", "0:v", "-map", "1:a",
                    "-t", str(total), "-c:v", "copy", *af, "-c:a", "aac", "-b:a", "192k",
                    "-ar", "44100", "-shortest", "-movflags", "+faststart", str(out_mp4)],
                   check=True)
    shutil.rmtree(tmp)


def audio_args(voiceover, music, music_start, total, music_vol=0.14):
    """Argumen ffmpeg audio: voice over saja, musik saja, atau voice over + musik pelan di bawahnya."""
    if voiceover and music:
        fc = (f"[1:a]adelay=300|300,apad[vo];"
              f"[2:a]volume={music_vol},afade=t=in:st=0:d=0.8,"
              f"afade=t=out:st={total - 2:.2f}:d=2[mu];"
              f"[vo][mu]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        return (["-i", str(voiceover), "-ss", str(music_start), "-stream_loop", "-1", "-i", str(music)],
                ["-map", "[a]"], ["-filter_complex", fc])
    if voiceover:
        return ["-i", str(voiceover)], ["-map", "1:a"], ["-af", "adelay=300|300,apad,loudnorm=I=-14:TP=-1.5"]
    if music:
        return (["-ss", str(music_start), "-i", str(music)], ["-map", "1:a"],
                ["-af", f"afade=t=in:st=0:d=0.5,afade=t=out:st={total - 1.5}:d=1.5,loudnorm=I=-14:TP=-1.5"])
    return ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"], ["-map", "1:a"], []


def make_reel_motion(slides, out, durs, music, music_start, voiceover, w, h, label, root,
                     music_vol=0.14):
    """Reel dengan latar Ken Burns, teks masuk bertahap, dan transisi bervariasi."""
    import motion
    data = []
    for i, (s, dur) in enumerate(zip(slides, durs), 1):
        photo = root / s["photo"] if s.get("photo") else None
        bw, bh = int(w * motion.OVER), int(h * motion.OVER)
        if photo:
            bg, _ = base(bw, bh, photo)
        else:
            bg = motion.ornament_bg(bw, bh, NAVY, NAVY_2, ACCENT, i)
        fg = render_slide(s, w, h, label, i, len(slides), True, root, transparent=True)
        data.append(dict(bg=bg, blocks=motion.split_blocks(fg, w, h), dur=dur))
    silent = out / "_motion.mp4"
    total = motion.render_video(data, w, h, silent)
    audio_in, amap, af = audio_args(voiceover, music, music_start, total, music_vol)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), *audio_in,
                    "-map", "0:v", *amap, "-t", str(total), "-c:v", "copy", *af,
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest",
                    "-movflags", "+faststart", str(out / "reel.mp4")], check=True)
    silent.unlink()


def main(path):
    post_file = Path(path)
    post = json.loads(post_file.read_text())
    out = post_file.parent
    root = Path(__file__).resolve().parent.parent  # akar repo, untuk path foto/musik
    is_reel = post["format"] == "reel"
    w, h = (1080, 1920) if is_reel else (1080, 1350)
    slides = post["slides"]
    files = []
    for i, s in enumerate(slides, 1):
        img = render_slide(s, w, h, post.get("label", ""), i, len(slides), is_reel, root)
        f = out / f"slide-{i:02d}.jpg"
        img.save(f, "JPEG", quality=90)
        files.append(f)
    if is_reel:
        durs = [s.get("seconds", 3.5) for s in slides]
        music = root / post["music"] if post.get("music") else None
        vo = out / post["voiceover"] if post.get("voiceover") else None
        if vo and vo.exists():
            # Rentangkan durasi slide supaya video = panjang suara + 1,5 dtk.
            vo_len = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                 str(vo)]).decode().strip())
            # Jangan lebih pendek dari waktu baca slide; panjangkan kalau suaranya lebih lama.
            target = max(sum(durs), vo_len + 1.8)
            k = target / sum(durs)
            durs = [round(d * k, 2) for d in durs]
        else:
            vo = None
        if post.get("motion", True):
            make_reel_motion(slides, out, durs, music, post.get("music_start", 0), vo, w, h,
                             post.get("label", ""), root, post.get("music_vol", 0.14))
        else:
            make_reel(files, out / "reel.mp4", durs, music, post.get("music_start", 0), vo)
        # cover = slide hook
        shutil.copy(files[0], out / "cover.jpg")
    print("OK:", ", ".join(p.name for p in sorted(out.iterdir())))


if __name__ == "__main__":
    main(sys.argv[1])
