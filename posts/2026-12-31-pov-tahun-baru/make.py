"""Reel POV dua bagian: Braga dan Asia Afrika (suara asli) lalu Dago Cikapayang (suara jangkrik)."""
import subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
ROOT = D.parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/jabar-tren-konten/scripts"))
import reel_teks as R

SR, A, B, OUT = 48000, 10.0, 13.0, 2.5   # detik Asia Afrika, Dago, penutup
T = A + B + OUT
# (berkas, mulai, lama, posisi mendatar potongan 9:16 awal -> akhir)
KLIP = [("k-n1.mp4", 0, 5.5, "crop=688:1223:16:0,"), ("k-n2.mp4", 0, 4.5, ""),
        ("k-7.mp4", 0, 5.5, (0, 1)), ("k-5.mp4", 6.2, 3.5, (.55, .45)), ("k-6.mp4", 5.5, 4.0, (.35, .45))]


def jangkrik(lama):
    r = np.random.default_rng(7)
    x = np.zeros(int(lama * SR))
    def krik(t0, f, g):
        for k in range(4):  # satu "krik" = 4 denyut rapat
            n = int(.017 * SR); t = np.arange(n) / SR
            p = np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)
            i = int((t0 + k * .024) * SR)
            if i + n < len(x):
                x[i:i + n] += g * p * np.hanning(n)
    t = .35
    while t < lama:          # krik krik krik ... jeda
        for k in range(3):
            krik(t + k * .27, 4300, .8)
        t += 1.75
    for t in np.arange(.9, lama, 2.3):  # jangkrik jauh
        for k in range(2):
            krik(t + k * .3 + r.uniform(0, .1), 3700, .12)
    s = np.convolve(r.normal(0, 1, len(x)), np.ones(60) / 60, "same") * .02  # malam sepi
    return x + s


def main():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        dasar = {"judul_y": 590, "judul_min": [800, 250]}
        for n, tempat, teks in (("a", "Braga dan Asia Afrika", ["Rame pisan!"]),
                                ("d", "Dago Cikapayang", ["Krik... krik... krik...", "Barudak, tim yang mana?"])):
            q = tmp / n; q.mkdir()
            R.lapisan({**dasar, "kredit": "Video: @sekitarbandungcom, @sahabat_henhen" if n == "a" else "Video: Istimewa", "judul": ["POV: Malam Tahun Baru", f"di {tempat}"], "teks": teks}, q)
        pr = []
        for i, (s, ss, d, g) in enumerate(KLIP):
            v = (f"{g}scale=1080:1920:flags=lanczos" if isinstance(g, str) else
                 f"scale=-2:1920:flags=lanczos,crop=1080:1920:x='(iw-1080)*({g[0]}+({g[1]}-{g[0]})*t/{d})':y=0")
            pr.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d), "-i", str(D / s),
                      "-vf", f"fps=30,{v},setsar=1,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", str(tmp / f"c{i}.mp4")]))
        assert not any([p.wait() for p in pr])
        (tmp / "l").write_text("".join(f"file c{i}.mp4\n" for i in range(len(KLIP))))
        R.ff("-f", "concat", "-i", tmp / "l", "-c", "copy", tmp / "bg.mp4")
        # suara asli tiap video, berhenti mendadak tepat saat pindah ke Dago
        m = []
        for i, (src, ss, d, _) in enumerate(KLIP[:2]):
            R.ff("-ss", ss, "-t", d, "-i", D / src, "-vn", "-af", f"loudnorm=I=-15:TP=-2,aresample={SR},apad=whole_dur={d}",
                 "-t", d, "-ac", 1, "-ar", SR, "-f", "f32le", tmp / f"m{i}.raw")
            y = np.fromfile(tmp / f"m{i}.raw", "f4")[:int(d * SR)].copy()
            y[:1440] *= np.linspace(0, 1, 1440); y[-1440:] *= np.linspace(1, 0, 1440)
            m.append(np.pad(y, (0, int(d * SR) - len(y))))
        m = np.concatenate(m)
        c = jangkrik(B + OUT); c *= .62 / np.abs(c).max(); c[-SR:] *= np.linspace(1, 0, SR)
        x = np.concatenate([m, c])
        print("puncak", np.abs(x).max())
        with wave.open(str(tmp / "a.wav"), "wb") as w:
            w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(x, -.89, .89) * 32767).astype("<i2").tobytes())
        lap = [("a/tetap", 0, A), ("d/tetap", A, A + B), ("a/judul", 0, A), ("d/judul", A, A + B), ("a/t0", 4.6, A - .2),
               ("d/t0", A + 1.6, A + 6.6), ("d/t1", A + 7.6, A + B), ("a/outro", A + B, T)]
        ins, fc, cur = ["-i", tmp / "bg.mp4"], [f"[0:v]tpad=stop_mode=clone:stop_duration={OUT + 1}[v0]"], "v0"
        for i, (nm, s, e) in enumerate(lap, 1):
            ins += ["-loop", 1, "-framerate", 30, "-i", tmp / f"{nm}.png"]
            fc.append(f"[{cur}][{i}:v]overlay=enable='gte(t,{s})*lt(t,{e})':shortest=0[v{i}]"); cur = f"v{i}"
        ins += ["-i", tmp / "a.wav"]
        R.ff(*ins, "-filter_complex", ";".join(fc) + f";[{cur}]format=yuv420p[v]", "-map", "[v]", "-map", f"{len(lap) + 1}:a",
             "-t", T, "-r", 30, "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-bsf:v",
             "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
             "-preset", "veryfast", "-b:v", "3200k", "-maxrate", "4100k", "-bufsize", "8000k", "-g", 60, "-c:a", "aac", "-b:a", "160k", "-ac", 2,
             "-movflags", "+faststart", D / "reel.mp4")
    R.ff("-ss", 2, "-i", D / "reel.mp4", "-frames:v", 1, "-q:v", 2, D / "cover.jpg")


main()
