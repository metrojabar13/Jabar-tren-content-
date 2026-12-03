"""Musik latar orisinal @jabar_tren (dibuat sendiri, bebas hak cipta pihak lain).

Instrumental lo-fi ringan: piano elektrik lembut, bass, ketukan pelan, opsional suara hujan.
Dipakai sebagai latar di bawah voice over (volume kecil).

Pemakaian:
  python3 generator/musik.py aset/musik/lofi-hujan.mp3 --detik 60 --hujan --seed 3
  python3 generator/musik.py aset/musik/ceria.mp3 --detik 50 --bpm 100 --mood ceria
"""
import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 44100

# Progresi akor (nada MIDI). "hangat" = Fmaj7-Em7-Dm7-Cmaj7, "ceria" = C-G-Am-F (add9)
MOODS = {
    "hangat": [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]],
    "ceria": [[48, 52, 55, 62], [43, 50, 55, 59], [45, 52, 57, 60], [41, 48, 53, 57]],
    "misteri": [[45, 52, 55, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 56]],
}


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a=0.01, d=1.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / d)
    return e


def epiano(freq, dur, vel=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 3)
            + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 6))
    trem = 1 + 0.08 * np.sin(2 * np.pi * 4.5 * t)
    return vel * tone * trem * env(n, 0.008, 1.6)


def bass(freq, dur, vel=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * 2 * freq * t)
    return vel * tone * env(n, 0.02, 0.9)


def kick(vel=0.5):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat(rng, vel=0.08):
    n = int(0.06 * SR)
    noise = rng.standard_normal(n)
    noise = noise - np.concatenate([[0], noise[:-1]])  # highpass kasar
    return vel * noise * np.exp(-np.arange(n) / SR * 60)


def snare(rng, vel=0.12):
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n) * np.exp(-t * 18)
    return vel * (noise * 0.7 + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25))


def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


def rain(n, rng):
    """Desis hujan: noise yang diredam + tetesan acak."""
    base = rng.standard_normal(n).astype(np.float64)
    # redam frekuensi tinggi dengan rata-rata bergerak (cepat, tanpa loop)
    k = 6
    base = np.convolve(base, np.ones(k) / k, mode="same")
    base *= 0.05
    drops = np.zeros(n)
    for _ in range(int(n / SR * 25)):
        p = rng.integers(0, n - 2000)
        d = rng.standard_normal(1500) * np.exp(-np.arange(1500) / 120) * rng.uniform(0.02, 0.06)
        drops[p:p + 1500] += d
    return base + drops


def make(seconds=60, bpm=84, mood="hangat", with_rain=False, seed=1):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    n = int((seconds + 2) * SR)
    music = np.zeros(n)
    drums = np.zeros(n)
    prog = MOODS[mood]
    nbars = int(seconds / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        chord = prog[b % len(prog)]
        # piano: akor di ketukan 1, arpeggio lembut di sisanya
        for k, m in enumerate(chord):
            add(music, epiano(hz(m + 12), bar * 1.1, 0.10), t0 + k * 0.018)
        for k in range(4):
            m = chord[(k * 2 + b) % 4] + 24
            if rng.random() < 0.75:
                add(music, epiano(hz(m), beat * 1.5, 0.05), t0 + beat * (k + 0.5) + rng.uniform(0, 0.02))
        add(music, bass(hz(chord[0] - 12), beat * 2.2), t0)
        add(music, bass(hz(chord[0] - 12), beat * 1.5, 0.25), t0 + beat * 2.5)
        if b >= 1:  # drum masuk setelah bar pertama
            for k in range(4):
                if k in (0, 2):
                    add(drums, kick(0.45), t0 + beat * k)
                if k in (1, 3):
                    add(drums, snare(rng, 0.10), t0 + beat * k)
                for h in range(2):
                    sw = 0.06 * beat if h else 0  # swing
                    add(drums, hat(rng, 0.05 + 0.02 * h), t0 + beat * (k + h * 0.5) + sw)
    # redupkan piano sedikit supaya hangat
    music = np.convolve(music, np.ones(4) / 4, mode="same")
    out = music + drums
    if with_rain:
        out += rain(n, rng)
    out = out[: int(seconds * SR)]
    # fade in / out
    f_in, f_out = int(1.0 * SR), int(2.5 * SR)
    out[:f_in] *= np.linspace(0, 1, f_in)
    out[-f_out:] *= np.linspace(1, 0, f_out)
    out = np.tanh(out * 1.2)
    out /= np.max(np.abs(out)) + 1e-9
    stereo = np.stack([out, np.roll(out, 220)], axis=1) * 0.9
    return stereo


def save(stereo, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    data = (stereo * 32767).astype(np.int16)
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-b:a", "192k", str(path)],
                   check=True)
    Path(tmp).unlink()
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--detik", type=float, default=60)
    ap.add_argument("--bpm", type=float, default=84)
    ap.add_argument("--mood", default="hangat", choices=list(MOODS))
    ap.add_argument("--hujan", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    print(save(make(a.detik, a.bpm, a.mood, a.hujan, a.seed), a.out))
