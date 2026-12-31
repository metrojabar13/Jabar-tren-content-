#!/usr/bin/env python3
"""Instrumen bernuansa Sunda buatan sendiri (bebas hak cipta): kacapi, suling, bonang, kendang, goong.
Tangga nada pelog degung (da mi na ti la). Pakai: python3 buat_sunda.py"""
import subprocess
from pathlib import Path

import numpy as np

R, BPM, BAR = 44100, 98, 16
B = 60 / BPM
N = int(BAR * 4 * B * R)
rng = np.random.default_rng(21)
L, K = np.zeros(N), np.zeros(N)
SK = [0, 4.1, 5.1, 7, 11.1]  # pelog degung, sedikit digeser dari nada piano


def hz(i, dasar=60):
    return 440 * 2 ** ((dasar + 12 * (i // 5) + SK[i % 5] - 69) / 12)


def taruh(x, beat, g, pan=0.0):
    ix = (int(beat * B * R) + np.arange(len(x))) % N  # melingkar supaya mulus saat diulang
    np.add.at(L, ix, x * g * np.sqrt((1 - pan) / 2))
    np.add.at(K, ix, x * g * np.sqrt((1 + pan) / 2))


def w(d):
    return np.arange(int(d * R)) / R


def kacapi(f, d=2.2):
    t = w(d)
    x = sum(np.sin(np.pi * k * .13) / k * np.sin(2 * np.pi * f * k * np.sqrt(1 + 2e-4 * k * k) * t)
            * np.exp(-t * (1.3 + .55 * k)) for k in range(1, 16) if f * k < 12000)
    x[:300] += rng.normal(0, .12, 300) * np.linspace(1, 0, 300)
    return x * np.clip((d - t) / .1, 0, 1)


def logam(f, d, turun):  # bonang / goong
    t = w(d)
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * turun * q)
            for r, a, q in ((1, 1, 1), (1.006, .5, 1), (2.01, .35, 1.8), (2.76, .22, 3), (4.1, .1, 5)))
    return x * np.minimum(1, t / .003) * np.clip((d - t) / .1, 0, 1)


def kendang(j):
    t = w(.5)
    if j == "d":  # dung: nada rendah melengkung naik
        return np.sin(2 * np.pi * (78 * t + 34 * t * t)) * np.exp(-t * 8) * np.minimum(1, t / .002)
    if j == "t":  # tung: kulanter
        return np.sin(2 * np.pi * 235 * t) * np.exp(-t * 17) + .3 * np.sin(2 * np.pi * 390 * t) * np.exp(-t * 28)
    n = rng.normal(0, 1, len(t))  # pak: tepukan kering
    n -= np.convolve(n, np.ones(12) / 12, "same")
    return .55 * n * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 45)


def suling(nada, mulai):
    """Satu frasa disuarakan menyambung: nada meluncur halus, vibrato muncul di nada panjang."""
    total = max(s + l for s, _, l in nada) * B + .4
    t = w(total)
    m, e, v = np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t))
    m[:] = np.log2(hz(nada[0][1], 72))
    for s, i, l in nada:
        a, b = int(s * B * R), int((s + l) * B * R)
        m[a:] = np.log2(hz(i, 72))
        if l >= 1:  # hiasan khas: menyentuh nada di atasnya sebentar
            m[a:a + int(.07 * R)] = np.log2(hz(i + 1, 72))
        e[a:b - int(.035 * R)] = 1
        if l >= 1:
            v[a:b] = np.clip((np.arange(b - a) / R - .3) / .4, 0, 1)

    def halus(x, d):
        k = np.hanning(int(d * R)); k /= k.sum()
        n = len(x) + len(k)
        y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k, n), n)
        return y[len(k) // 2:len(k) // 2 + len(x)]
    m = halus(np.r_[np.full(R, m[0]), m], .035)[R:]
    e = halus(e, .05)
    f = 2 ** (m + v * .28 / 12 * np.sin(2 * np.pi * 5.4 * t))
    p = 2 * np.pi * np.cumsum(f) / R
    x = np.sin(p) + .22 * np.sin(2 * p) + .1 * np.sin(3 * p)
    h = rng.normal(0, 1, len(t)); h = h - np.convolve(h, np.ones(8) / 8, "same")
    return (x * (1 + .12 * v * np.sin(2 * np.pi * 5.4 * t)) + .05 * h) * e


A = [(0, 5, 1.5), (1.5, 4, .5), (2, 3, 2), (4.5, 4, .5), (5, 3, .5), (5.5, 2, .5), (6, 1, 2), (8, 2, .5), (8.5, 3, 1),
     (9.5, 4, .5), (10, 3, 1.5), (11.5, 2, .5), (12, 1, .5), (12.5, 0, 2.8)]
C = [(0, 3, 1), (1, 4, .5), (1.5, 5, 2), (4, 6, 1), (5, 5, .5), (5.5, 4, .5), (6, 3, 2), (8, 4, 1), (9, 3, .5),
     (9.5, 2, .5), (10, 1, 1.5), (11.5, 2, .5), (12, 3, 3.2)]
Z = [(4, 3, .5), (4.5, 4, .5), (5, 5, 2.5), (8, 4, .5), (8.5, 3, .5), (9, 2, 1), (10, 1, 1), (11, 2, .5), (11.5, 1, .5),
     (12, 0, 3)]
for i, f in enumerate((A, C, A, Z)):
    taruh(suling(f, i), i * 16, .30, .12)

BAS = [0, 3, 2, 0, 3, 0, 1, 3, 0, 3, 2, 0, 0, 3, 2, 0]  # nada pancer tiap bar
for b in range(BAR):
    r, q = BAS[b], b * 4
    taruh(kacapi(hz(r, 36), 3), q, .8, -.1)
    taruh(kacapi(hz(r, 48), 2.4), q + 2, .5, -.1)
    for s, d in enumerate((0, 2, 5, 2, 3, 5, 7, 5) if b % 2 else (0, 5, 3, 5, 2, 5, 3, 7)):
        taruh(kacapi(hz(r + d, 48)), q + s / 2 + rng.uniform(0, .015), .42 + .1 * (s % 2 == 0), -.35)
    for s, d in ((.5, 5), (1.5, 7), (2.5, 6), (3.5, 5)):
        taruh(logam(hz(r + d, 60), 1.1, 5), q + s, .13, .45)
    for s, j, g in ((0, "d", .9), (.75, "t", .3), (1, "p", .35), (1.5, "d", .5), (2, "d", .75), (2.5, "t", .32),
                    (2.75, "t", .25), (3, "p", .42), (3.5, "t", .3)):
        taruh(kendang(j), q + s, g, .1)
    if b % 4 == 3:
        for s, j in ((3.25, "p"), (3.5, "d"), (3.75, "p")):
            taruh(kendang(j), q + s, .38, .1)
    if b % 4 == 0:
        taruh(logam(65.4, 6, .7), q, .75)
    elif b % 2 == 0:
        taruh(logam(98, 3, 1.4), q, .32)

x = np.stack([L, K], 1)
y = x.copy()
for dt, g in ((.037, .24), (.083, .2), (.151, .16), (.26, .11), (.43, .07)):
    y += g * np.roll(x[:, ::-1], int(dt * R), 0)
F = np.fft.rfft(y, axis=0)
f = np.fft.rfftfreq(N, 1 / R)
y = np.fft.irfft(F * ((1 / (1 + (f / 8500) ** 4)) * (f > 35))[:, None], N, axis=0)
y = np.tanh(y / np.abs(y).max() * 1.5)
y *= .89 / np.abs(y).max()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(R), "-ac", "2", "-i", "-", "-af",
                "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "160k", str(Path(__file__).parent / "sunda-1.mp3")],
               input=(y * 32767).astype("<i2").tobytes(), check=True)
print(f"sunda-1: {N / R:.1f} dtk")
