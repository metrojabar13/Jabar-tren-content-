#!/usr/bin/env python3
"""Reel gaya baku @jabar_tren: video penuh + kotak judul + teks bergantian + outro logo.

Pakai: python3 reel_teks.py posts/<folder>/teks.json [--musik FILE]
Hasil: reel.mp4 dan cover.jpg di folder yang sama dengan teks.json.

teks.json:
{"judul": ["Baris putih,", "Baris kuning!"],          # 1-3 baris, baris terakhir kuning
 "teks": ["Kalimat fakta 1.", "Kalimat fakta 2."],    # tiap kalimat tampil +-4 detik
 "kredit": "Video: Istimewa",
 "klip": [{"src": "k-1.mp4", "ss": 0, "dur": 6,       # ss/dur opsional
           "crop": "518:920:101:360",                 # w:h:x:y opsional, buang judul/watermark lama
           "delogo": "300:1090:122:38",               # x:y:w:h opsional, watermark kecil
           "pelan": 2}],                              # opsional, 2 = gerak lambat 2x
 "suasana": "tegang"}                                  # tegang | info | ceria | tenang | haru | semangat | satir | alam | sunda
Opsional "suara_asli": true = klip diputar urut sekali dengan suara aslinya (isi "dur" tiap klip); waktu
muncul tiap teks (detik) diisi di "teks_mulai": [28.8]. "teks_lama": [5] = lama tampil tiap teks (detik), untuk subtitle. Tambah "musik_latar": true untuk musik pelan
di bawah suara asli, otomatis mengecil saat ada yang bicara (lagu sesuai "suasana").
Kalau rekamannya bising tanpa ucapan jelas, tambah "musik_db": 0 (musik setara suara asli).
"judul_tetap": true = kotak judul tampil sepanjang video (mis. untuk menutup judul akun lain).
"judul_sampai": 12.9 = kotak judul tampil sampai detik itu; "judul_min": [980, 350] = ukuran minimalnya.
Opsional "gamma" di klip: 1.2-1.4 untuk mencerahkan video malam.
Opsional "cover_dtk": detik yang dipakai untuk cover (bawaan 1.5).
Opsional "judul_y": titik tengah kotak judul (bawaan 1190), geser kalau menutupi orangnya.
Musik dipilih otomatis dari aset/musik/<suasana>-*.mp3, yang paling lama tidak dipakai, lalu
dicatat di teks.json ("musik"). Isi "musik" sendiri untuk memaksa lagu tertentu.
Ganti musik saja tanpa render ulang: --ganti-musik [--musik aset/musik/info-1.mp3]
Klip tegak mengisi layar; klip mendatar ditaruh di tengah dengan latar blur.
Klip diputar bergantian dan diulang sampai semua teks selesai.
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "generator"))
from render import F_BLACK, F_BOLD, F_SEMI, font, logo  # noqa: E402

W, H, FPS = 1080, 1920, 30
NAVY, YEL, WHITE = (11, 31, 58), (255, 199, 44), (255, 255, 255)
T0, DUR, STEP, OUTRO = 4.2, 4.3, 4.6, 3.0  # judul; lama teks; jarak antarteks; penutup
UKUR = ImageDraw.Draw(Image.new("RGB", (9, 9)))


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s = d["streams"][0]
    w, h = s["width"], s["height"]
    if any(abs(int(x.get("rotation", 0))) % 180 == 90 for x in s.get("side_data_list", [])):
        w, h = h, w
    return w, h, float(d["format"]["duration"])


def kosong():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def bayang(tulis):
    s = kosong()
    tulis(ImageDraw.Draw(s), (0, 0, 0, 255))
    s = s.filter(ImageFilter.GaussianBlur(9))
    im = Image.alpha_composite(s, s)
    tulis(ImageDraw.Draw(im), WHITE + (255,))
    return im


def bungkus(t, f, lebar):
    L = [""]
    for k in t.split():
        c = (L[-1] + " " + k).strip()
        if L[-1] and UKUR.textlength(c, font=f) > lebar:
            L.append(k)
        else:
            L[-1] = c
    return L


def lapisan(c, tmp):
    kr = c.get("kredit", "Video: Istimewa")
    f = font(F_BOLD, 34)
    im = bayang(lambda d, col: d.text((80, 262), kr, font=f, fill=col))
    lg = logo(120)
    x = W - 80 - lg.width
    ImageDraw.Draw(im).rounded_rectangle([x, 220, x + lg.width - 1, 220 + lg.height - 1], 24, fill=NAVY + (255,))
    im.alpha_composite(lg, (x, 220))
    im.save(tmp / "tetap.png")

    J, sz = c["judul"], 60
    while max(UKUR.textlength(t, font=font(F_BLACK, sz)) for t in J) > 880 and sz > 40:
        sz -= 2
    f, lh = font(F_BLACK, sz), int(sz * 1.4)
    w, h = max(UKUR.textlength(t, font=f) for t in J) + 90, lh * len(J) + 32
    if c.get("judul_min"):  # ukuran minimal kotak, untuk menutup judul lama
        w, h = max(w, c["judul_min"][0]), max(h, c["judul_min"][1])
    im = kosong()
    d = ImageDraw.Draw(im)
    y = c.get("judul_y", 1190) - h / 2
    d.rounded_rectangle([(W - w) / 2, y, (W + w) / 2, y + h], 22, fill=NAVY + (255,))
    for i, t in enumerate(J):
        d.text((W / 2, y + h / 2 + lh * (i + .5 - len(J) / 2)), t, font=f, anchor="mm",
               fill=YEL if i == len(J) - 1 and i else WHITE)
    im.save(tmp / "judul.png")

    f = font(F_BOLD, 56)
    for n, t in enumerate(c["teks"]):
        L = bungkus(t, f, 820)
        if len(L) > 4:
            sys.exit(f"Teks {n + 1} jadi {len(L)} baris (maks 4), pendekkan: {t}")
        if len(L) > 1 and len(L[-1].split()) == 1:
            print(f"PERINGATAN teks {n + 1}: baris terakhir cuma satu kata ({L[-1]})")
        y0 = 1560 - len(L) * 72

        def tulis(d, col):
            for i, l in enumerate(L):
                d.text((110, y0 + i * 72), l, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0, 255))
        bayang(tulis).save(tmp / f"t{n}.png")

    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    lg = logo(300)
    im.paste(lg, ((W - lg.width) // 2, 740), lg)
    d.text((W / 2, 1130), "@jabar_tren", font=font(F_BOLD, 54), fill=WHITE, anchor="mm")
    d.text((W / 2, 1200), "Lebih tahu Jabar", font=font(F_SEMI, 38), fill=YEL, anchor="mm")
    im.save(tmp / "outro.png")


def latar(c, folder, tmp, butuh):
    """Siapkan klip 1080x1920, sambung, ulangi sampai >= butuh detik."""
    pr, panjang = [], 0
    for i, k in enumerate(c["klip"]):
        src = folder / k["src"]
        w, h, dur = probe(src)
        ss = float(k.get("ss", 0))
        d = min(float(k.get("dur", dur - ss)), dur - ss)
        v = []
        if k.get("delogo"):
            v.append("delogo=x={}:y={}:w={}:h={}".format(*k["delogo"].split(":")))
        if k.get("crop"):
            v.append("crop=" + k["crop"])
            w, h = map(int, k["crop"].split(":")[:2])
        if k.get("gamma"):
            v.append(f"eq=gamma={k['gamma']}")
        p = float(k.get("pelan", 1))
        if p > 1:
            v += [f"minterpolate=fps={int(FPS * p)}:mi_mode=mci:me_mode=bidir:vsbmc=0", f"setpts={p}*PTS"]
        v = ",".join(v + [f"fps={FPS}"])
        if w / h <= 0.8:
            fc = f"[0:v]{v},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        else:
            fc = (f"[0:v]{v},split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
                  f"gblur=12,eq=brightness=-0.12,scale={W}:{H}[bg];"
                  f"[b]scale={W}:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2")
        pr.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d), "-i", str(src),
                                    "-filter_complex", fc + ",setsar=1,format=yuv420p[v]", "-map", "[v]", "-an",
                                    "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", str(tmp / f"c{i}.mp4")]))
        panjang += d * p
    if any([p.wait() for p in pr]):
        sys.exit("Gagal menyiapkan klip")
    n = math.ceil((butuh + 1) / panjang)
    (tmp / "l").write_text("".join(f"file c{i}.mp4\n" for _ in range(n) for i in range(len(pr))))
    ff("-f", "concat", "-i", tmp / "l", "-c", "copy", tmp / "bg.mp4")


def pilih_musik(c, cf):
    """Lagu sesuai suasana yang paling lama tidak dipakai di posts/*/teks.json."""
    sua = c.get("suasana", "info")
    calon = sorted(p.name for p in (ROOT / "aset/musik").glob(f"{sua}-*.mp3"))
    if not calon:
        sys.exit(f"Tidak ada musik untuk suasana '{sua}' di aset/musik")
    pakai = {}
    for i, p in enumerate(sorted(ROOT.glob("posts/*/teks.json"), key=lambda p: p.stat().st_mtime)):
        if p.resolve() != cf:
            pakai[Path(json.loads(p.read_text()).get("musik", "")).name] = i
    lama = Path(c.get("musik", "")).name
    return "aset/musik/" + min(calon, key=lambda n: (n == lama, pakai.get(n, -1), n))


def af(T):
    return f"loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={T - 2:.2f}:d=2"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("config")
    a.add_argument("--musik")
    a.add_argument("--ganti-musik", action="store_true", help="ganti audio reel.mp4 yang sudah ada")
    a = a.parse_args()
    cf = Path(a.config).resolve()
    c, folder = json.loads(cf.read_text()), cf.parent
    asli = c.get("suara_asli")
    if not asli or c.get("musik_latar") or a.ganti_musik:
        c["musik"] = a.musik or (None if a.ganti_musik else c.get("musik")) or pilih_musik(c, cf)
        cf.write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n")
    musik = ROOT / c["musik"] if c.get("musik") else None
    print("suara asli;" if asli else "", "musik:", c.get("musik"))
    if a.ganti_musik:
        reel, baru = folder / "reel.mp4", folder / "k-baru.mp4"
        T = probe(reel)[2]
        ff("-i", reel, "-stream_loop", -1, "-i", musik, "-map", "0:v", "-map", "1:a", "-af", af(T), "-t", f"{T:.2f}",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ac", 2, "-movflags", "+faststart", baru)
        baru.replace(reel)
        return
    n = len(c["teks"])
    mulai = c["teks_mulai"] if asli else [T0 + k * STEP for k in range(n)]
    end = sum(float(k["dur"]) for k in c["klip"]) if asli else T0 + n * STEP
    T = end + OUTRO
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        lapisan(c, tmp)
        latar(c, folder, tmp, end - 1 if asli else end + .5)
        ins = ["-i", tmp / "bg.mp4", "-i", tmp / "tetap.png"]
        fc, cur = [f"[0:v]tpad=stop_mode=clone:stop_duration={OUTRO + 1}[b]", "[b][1:v]overlay[v0]"], "v0"
        for i, (nm, s, e) in enumerate([("judul", 0, end + 1.2 if c.get("judul_tetap") else c.get("judul_sampai", T0 - .3))] +
                                       [(f"t{k}", mulai[k], mulai[k] + (c["teks_lama"][k] if c.get("teks_lama") else DUR)) for k in range(n)]):
            j = i + 2
            ins += ["-loop", 1, "-framerate", FPS, "-t", f"{e - s:.2f}", "-i", tmp / f"{nm}.png"]
            masuk = "" if nm == "judul" else "fade=in:d=0.4:alpha=1,"
            fc.append(f"[{j}:v]format=rgba,{masuk}fade=out:st={e - s - .4:.2f}:d=0.4:alpha=1,"
                      f"setpts=PTS+{s:.2f}/TB[o{j}];[{cur}][o{j}]overlay=eof_action=pass[v{j}]")
            cur = f"v{j}"
        j = n + 3
        ins += ["-loop", 1, "-framerate", FPS, "-t", OUTRO, "-i", tmp / "outro.png", ]
        suara, latarm = None, None
        if asli:
            for i, k in enumerate(c["klip"]):  # suara tiap klip, disambung sama persis dengan gambarnya
                ff("-ss", k.get("ss", 0), "-t", k["dur"], "-i", folder / k["src"], "-vn", "-ar", 48000, "-ac", 2,
                   "-af", f"apad=whole_dur={k['dur']},afade=t=in:d=0.03,afade=t=out:st={k['dur'] - .03}:d=0.03",
                   "-t", k["dur"], tmp / f"a{i}.wav")
            (tmp / "la").write_text("".join(f"file a{i}.wav\n" for i in range(len(c["klip"]))))
            ff("-f", "concat", "-i", tmp / "la", "-af", f"apad=whole_dur={T}", tmp / "a.wav")
            suara = tmp / "a.wav"
            ins += ["-i", suara]
        if musik:
            ins += ["-stream_loop", -1, "-i", musik]
        fc.append(f"[{j}:v]format=rgba,fade=in:d=0.4:alpha=1,setpts=PTS+{end}/TB[z];[{cur}][z]overlay,format=yuv420p[v]")
        if suara and musik and "musik_db" in c:  # rekaman bising tanpa ucapan: musik tidak dikecilkan otomatis
            fc.append(f"[{j + 1}:a]loudnorm=I=-18:TP=-2,aresample=48000[s1];"
                      f"[{j + 2}:a]loudnorm=I=-16:TP=-2,aresample=48000,volume={c['musik_db']}dB,atrim=0:{T},"
                      f"afade=t=in:d=0.5[m];[s1][m]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=false,"
                      f"afade=t=out:st={T - 2:.2f}:d=2[a]")
        elif suara and musik:
            fc.append(f"[{j + 1}:a]loudnorm=I=-15:TP=-1.5,aresample=48000,asplit[s1][s2];"
                      f"[{j + 2}:a]aresample=48000,volume=-9dB,atrim=0:{T}[m];"
                      "[m][s2]sidechaincompress=threshold=0.05:ratio=4:attack=60:release=700[m2];"
                      f"[s1][m2]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=false,afade=t=out:st={T - 2:.2f}:d=2[a]")
        else:
            fc.append(f"[{j + 1}:a]{af(T)}[a]")
        vb = int(min(2800, 18.5 * 8000 / T - 150))  # video panjang: jaga berkas di bawah 20 MB
        ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{T:.2f}", "-r", FPS,
           "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
           # label warna wajib terisi: reel tanpa label pernah ditolak Instagram
           "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0", "-preset", "veryfast", "-b:v", f"{vb}k",
           "-maxrate", f"{int(vb * 1.28)}k", "-bufsize", f"{int(vb * 2.5)}k", "-g", 60, "-c:a", "aac", "-b:a", "128k", "-ac", 2,
           "-movflags", "+faststart", folder / "reel.mp4")
    ff("-ss", c.get("cover_dtk", 1.5), "-i", folder / "reel.mp4", "-frames:v", 1, "-q:v", 2, folder / "cover.jpg")
    mb = (folder / "reel.mp4").stat().st_size / 1e6
    print(f"reel.mp4 {T:.1f} dtk, {mb:.1f} MB" + ("  PERINGATAN: di atas 20 MB, jsDelivr menolak" if mb > 20 else ""))


if __name__ == "__main__":
    main()
