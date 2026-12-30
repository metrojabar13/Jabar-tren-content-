#!/usr/bin/env python3
"""Backsound buatan sendiri (bebas hak cipta) per suasana. Pakai: python3 buat_musik.py [nama ...]"""
import subprocess
import sys
from pathlib import Path

import numpy as np

R = 44100
D = Path(__file__).parent
# nama: (suasana, bpm, nada dasar midi, progresi [(offset, minor?)], seed)
LAGU = {
    "tegang-1": ("tegang", 100, 45, [(0, 1), (0, 1), (-4, 0), (-2, 0)], 1),
    "tegang-2": ("tegang", 112, 50, [(0, 1), (3, 0), (-4, 0), (-5, 1)], 2),
    "tegang-3": ("kriminal", 96, 38, [(0, 1), (0, 1), (1, 0), (-1, 1)], 15),  # ala liputan investigasi
    "tegang-4": ("dramatis", 116, 36, [(0, 1), (-4, 0), (1, 0), (-1, 1)], 16),  # ala trailer film
    "alam-1": ("alam", 88, 50, [(0, 0), (2, 0), (-3, 1), (-5, 0)], 17),  # takjub, ala dokumenter alam
    "alam-2": ("alam", 98, 48, [(-3, 1), (5, 0), (0, 0), (7, 0)], 18),  # lebih cerah dan melaju
    "info-1": ("info", 108, 48, [(0, 0), (-3, 1), (5, 0), (7, 0)], 3),
    "info-2": ("info", 118, 45, [(0, 1), (-4, 0), (3, 0), (-2, 0)], 4),
    "ceria-1": ("ceria", 116, 48, [(0, 0), (5, 0), (7, 0), (0, 0)], 5),
    "ceria-2": ("ceria", 126, 43, [(0, 0), (-3, 1), (5, 0), (7, 0)], 6),
    "tenang-1": ("tenang", 66, 48, [(-3, 1), (5, 0), (0, 0), (7, 0)], 7),
    "tenang-2": ("tenang", 72, 50, [(0, 1), (-4, 0), (3, 0), (-2, 0)], 8),
    "haru-1": ("haru", 68, 48, [(0, 0), (7, 0), (-3, 1), (5, 0)], 9),
    "haru-2": ("haru", 74, 46, [(-3, 1), (5, 0), (0, 0), (7, 0)], 10),
    "semangat-1": ("semangat", 128, 48, [(0, 0), (7, 0), (-3, 1), (5, 0)], 11),
    "semangat-2": ("semangat", 132, 45, [(5, 0), (7, 0), (0, 0), (-3, 1)], 12),
    "satir-1": ("satir", 104, 48, [(0, 0), (0, 0), (7, 0), (0, 0)], 13),
    "satir-2": ("satir", 116, 46, [(0, 0), (5, 0), (7, 0), (0, 0)], 14),
}
# melodi satir: gaya sirkus/liburan yang jenaka, dengan nada kromatik "terpeleset"; (ketukan, jarak dari dasar)
SATIR = {13: [[(0, 19), (.5, 18), (1, 19), (2, 16), (3, 12)], [(0, 16), (.5, 15), (1, 16), (2, 12), (3, 7)],
              [(0, 14), (.5, 13), (1, 14), (1.5, 17), (2, 19), (3, 23)], []],
         14: [[(0, 12), (.5, 16), (1, 19), (1.5, 18), (2, 19), (3, 16)], [(0, 17), (.5, 21), (1, 24), (1.5, 23), (2, 24), (3, 21)],
              [(0, 23), (.5, 22), (1, 23), (2, 19), (3, 17)], []]}
# melodi semangat: (ketukan, jarak dari dasar), nadanya ada di akor tiap bar
SEMANGAT = {11: [[(0, 12), (.75, 16), (1.5, 19), (2.5, 16), (3, 19)], [(0, 19), (.75, 14), (1.5, 19), (2.5, 23), (3, 19)],
                 [(0, 21), (.75, 16), (1.5, 21), (2.5, 24), (3, 21)], [(0, 21), (.75, 17), (1.5, 21), (2, 24), (3, 21)]],
            12: [[(0, 17), (.5, 17), (1, 21), (2, 24), (3, 21)], [(0, 19), (.5, 19), (1, 23), (2, 26), (3, 23)],
                 [(0, 24), (.5, 24), (1, 19), (2, 16), (3, 19)], [(0, 21), (.5, 21), (1, 24), (2, 21), (3, 16)]]}
# melodi haru: (ketukan, jarak dari dasar, lama), nadanya ada di akor tiap bar
HARU = {9: [[(0, 16, 2), (2, 19, 2)], [(0, 14, 3), (3, 11, 1)], [(0, 12, 2), (2, 16, 2)], [(0, 17, 2), (2, 12, 2)]],
        10: [[(0, 12, 1.5), (1.5, 16, 2.5)], [(0, 17, 2), (2, 21, 2)], [(0, 19, 3), (3, 16, 1)], [(0, 14, 4)]]}

# melodi alam: tiup lembut bernada panjang; (ketukan, jarak dari dasar, lama), nadanya ada di akor tiap bar
ALAM = {17: [[(0, 7, 3), (3, 12, 1)], [(0, 14, 2.5), (2.5, 18, 1.5)], [(0, 16, 3), (3, 12, 1)], [(0, 14, 2), (2, 11, 2)]],
        18: [[(0, 16, 3), (3, 12, 1)], [(0, 17, 2.5), (2.5, 21, 1.5)], [(0, 19, 3), (3, 16, 1)], [(0, 14, 2), (2, 19, 2)]]}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def nada(m, d, jenis):
    t = np.arange(int(d * R)) / R
    f = hz(m)
    if jenis == "pad":
        x = sum(np.sin(2 * np.pi * f * dt * k * t + k) / k ** 1.7 for k in range(1, 7) for dt in (.997, 1, 1.004))
        e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .6)
        return x * e * .1
    if jenis == "piano":
        x = sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) / k ** 1.4 * np.exp(-t * (1.1 + .7 * k)) for k in range(1, 8))
    elif jenis == "petik":
        x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.1 * np.exp(-t * (5 + 2.2 * k)) for k in range(1, 9))
    elif jenis == "marimba":
        x = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)
    elif jenis == "gesek":  # gesekan pendek (staccato), agak kasar
        x = sum(np.sin(2 * np.pi * f * k * dt * t + k) / k for k in range(1, 13) for dt in (.996, 1.004)) * np.exp(-t * 9)
        return x * np.minimum(1, t / .008) * np.clip((d - t) / .03, 0, 1) * .3
    elif jenis == "dengung":  # nada rendah yang bergerak pelan
        x = sum(np.sin(2 * np.pi * f * k * dt * t) / k ** 1.1 * (.6 + .4 * np.sin(2 * np.pi * .4 * t + k)) for k in range(1, 9) for dt in (.995, 1.005))
        return x * np.minimum(1, t / .3) * np.clip((d - t) / .4, 0, 1) * .16
    elif jenis == "terompet":  # "braam": tiup rendah besar, membuka lalu mereda
        x = np.zeros(len(t))
        for dt in (.993, 1, 1.007):
            for k in range(1, 22):
                x += np.sin(2 * np.pi * f * k * dt * t + k * dt) / k ** .75 * np.exp(-k * (.05 + .16 * np.clip(t - .15, 0, None) / d * 2))
        x = np.tanh(x * .55)
        return x * np.minimum(1, t / .05) * np.clip((d - t) / d, 0, 1) ** 1.3 * .5
    elif jenis == "tremolo":  # senar tinggi bergetar
        x = sum(np.sin(2 * np.pi * f * k * dt * t + k) / k ** 1.2 for k in range(1, 7) for dt in (.997, 1.003))
        return x * (.55 + .45 * np.sin(2 * np.pi * 13 * t)) * np.minimum(1, t / (d * .8)) * np.clip((d - t) / .1, 0, 1) * .12
    elif jenis == "trombon":  # "wah-wah" melorot
        g = f * 2 ** (-(t / d) ** 2 * 1.2 / 12) * (1 + .006 * np.sin(2 * np.pi * 5.5 * t))
        p = 2 * np.pi * np.cumsum(g) / R
        buka = .35 + .65 * np.sin(np.pi * np.minimum(1, t / d)) ** 2
        x = sum(np.sin(k * p) / k * buka ** (k - 1) for k in range(1, 9))
        return x * np.minimum(1, t / .04) * np.clip((d - t) / .08, 0, 1) * .3
    else:  # bas
        x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 5)) * np.exp(-t * 2.5)
    return x * np.minimum(1, t / .004) * np.clip((d - t) / .03, 0, 1) * .5


def drum(jenis, rng):
    t = np.arange(int(.35 * R)) / R
    n = rng.standard_normal(len(t))
    if jenis == "kick":
        return np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13)
    if jenis == "dentum":  # hentakan besar ala trailer
        t = np.arange(int(1.8 * R)) / R
        n = np.convolve(rng.standard_normal(len(t)), np.ones(60) / 60, "same")
        return np.sin(2 * np.pi * (42 * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 3) + n * 3 * np.exp(-t * 7)
    if jenis == "taiko":
        t = np.arange(int(.7 * R)) / R
        n = np.convolve(rng.standard_normal(len(t)), np.ones(14) / 14, "same")
        return np.sin(2 * np.pi * (72 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 7) + n * 1.6 * np.exp(-t * 35)
    if jenis == "naik":  # desis yang makin keras menuju hentakan
        t = np.arange(int(2.4 * R)) / R
        return np.diff(rng.standard_normal(len(t)), prepend=0) * (t / 2.4) ** 3 * np.clip((2.4 - t) / .03, 0, 1) * .3
    if jenis == "hat":
        return np.diff(n, prepend=0) * np.exp(-t * 70) * .22
    if jenis == "tik":
        return np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 130) * .4
    e = sum(np.where(t >= o, np.exp(-np.clip(t - o, 0, None) * 38), 0) for o in (0, .012, .024))  # tepuk
    return np.diff(n, prepend=0) * e * .28


def buat(nama):
    sua, bpm, dasar, prog, seed = LAGU[nama]
    rng = np.random.default_rng(seed)
    b = 60 / bpm
    bar = 4 * b
    nbar = int(np.ceil(44 / bar / 4)) * 4
    N = int(nbar * bar * R)
    kiri, kanan = np.zeros(N), np.zeros(N)

    def taruh(x, t, g, pan=0.0):
        idx = (int(t * R) + np.arange(len(x))) % N  # melingkar, jadi sambungannya mulus
        kiri[idx] += x * g * (1 - pan) ** .5
        kanan[idx] += x * g * (1 + pan) ** .5

    K = {k: drum(k, rng) for k in ("kick", "hat", "tik", "tepuk") + (("dentum", "naik", "taiko") if sua in ("kriminal", "dramatis", "alam") else ())}
    for i in range(nbar):
        t0 = i * bar
        off, mn = prog[i % 4]
        ak = dasar + off
        ch = [0, 3 if mn else 4, 7]
        penuh = i >= 2 and i % 8 != 7
        if sua == "tegang":
            for c in ch:
                taruh(nada(ak + 12 + c, bar + .5, "pad"), t0, .55, (c - 3) / 8)
            for s in range(8):
                taruh(nada(ak - 5 if s == 7 and i % 2 else ak, b * .48, "bas"), t0 + s * b / 2, .5 if s % 4 else .75)
            for s in (0, .5, 2, 2.5) if penuh else (0, 2):
                taruh(K["kick"], t0 + s * b, .8)
            for s in range(16 if penuh else 0):
                taruh(K["tik"], t0 + s * b / 4, .1 + .1 * (s % 4 == 0), .5 * (-1) ** s)
            if i % 4 == 3:
                for s, c in enumerate((12, 15 if mn else 16, 19)):
                    taruh(nada(ak + 12 + c, 2, "piano"), t0 + (1 + s) * b, .3, .3)
        elif sua == "kriminal":
            kuat = min(1, .55 + i * .06)
            taruh(nada(dasar, bar + .4, "dengung"), t0, .9)
            taruh(nada(dasar + 12 + off, bar + .4, "dengung"), t0, .5, .2)
            for c in ch[:2]:
                taruh(nada(ak + 24 + c, bar + .4, "pad"), t0, .4, (c - 2) / 6)
            for s in range(16):  # ostinato gesek yang tidak berhenti
                c = (0, 0, 12, 0, ch[1], 0, 12, 0, 0, 0, 12, 0, 7, ch[1], 1, 0)[s]
                taruh(nada(ak + 24 + c, .28, "gesek"), t0 + s * b / 4, kuat * (.62 if s % 4 == 0 else .4), -.25 + .5 * (s % 2))
            for s in range(4):  # detak jam
                taruh(K["tik"], t0 + s * b, .4, .4 * (-1) ** s)
            for s in (0, .5) if i % 2 == 0 else (0, .5, 2.5, 3, 3.5):  # detak jantung
                taruh(K["kick"], t0 + s * b, .75)
            if i % 2 == 0:
                taruh(K["dentum"], t0, 1.0)
            if i % 4 == 2:  # sengatan sumbang
                for c in (12, 13, 18):
                    taruh(nada(dasar + 24 + c, 2.2, "piano"), t0, .38, .2)
            if i % 4 == 3:
                taruh(K["naik"], t0 + bar - 2.4, .8)
        elif sua == "dramatis":
            kuat = min(1, .7 + i * .05)
            # braam di tiap bar genap, dengan kuint dan nada sumbang
            if i % 2 == 0:
                for c, g in ((0, 1), (12, .8), (19, .45), (13, .25 if i % 4 == 2 else 0)):
                    taruh(nada(ak + c, bar * 1.7, "terompet"), t0, .62 * g, (c - 9) / 40)
                taruh(K["dentum"], t0, 1.1)
            for c in ch:
                taruh(nada(ak + 24 + c, bar + .3, "pad"), t0, .35, (c - 3) / 8)
            # senar 16-an, naik setengah nada di ujung
            for s in range(16):
                c = (0, 12, 0, 7, 0, 12, 0, ch[1], 0, 12, 0, 7, 12, ch[1] + 12, 13, 12)[s]
                taruh(nada(ak + 24 + c, .24, "gesek"), t0 + s * b / 4, kuat * (.6 if s % 4 == 0 else .36), -.3 + .6 * (s % 2))
            # taiko berpacu, isian rapat tiap akhir 4 bar
            pola = (0, .75, 1.5, 2, 2.75, 3.5) if i % 4 != 3 else (0, .5, 1, 1.5, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75)
            for j, s in enumerate(pola):
                taruh(K["taiko"], t0 + s * b, (.85 if s in (0, 2) else .5) * (1 if i % 4 != 3 else .55 + .04 * j), .25 * (-1) ** j)
            if i % 4 == 3:
                taruh(K["naik"], t0 + max(0, bar - 2.4), 1.0)
                for c in (24, 25):
                    taruh(nada(dasar + 24 + c, bar, "tremolo"), t0, .7, .2)
        elif sua == "alam":
            g = min(1, .5 + i * .12)  # mekar pelan-pelan, penuh di bar ke-5
            for c in ch + [12]:
                taruh(nada(ak + 12 + c, bar + .9, "pad"), t0, .6 * g, (c - 5) / 10)
            taruh(nada(ak - 12, bar + .5, "dengung"), t0, .55 * g)
            # harpa mengalir naik-turun dua oktaf
            naik = [0, ch[1], 7, 12, 12 + ch[1], 19, 24, 24 + ch[1]]
            for s, c in enumerate(naik + naik[-2:0:-1] + [ch[1], 7]):
                taruh(nada(ak + 12 + c, 1.3, "piano"), t0 + s * b / 4, .2 + .1 * (s % 4 == 0), -.45 + .9 * (s % 8) / 7)
            for s, c in ((.5, 24), (1.75, 31), (3, 24 + ch[1])):  # kilau embun
                taruh(nada(ak + 12 + c, .8, "marimba"), t0 + s * b, .16, .5)
            if i >= 2:
                for s, c, l in ALAM[seed][i % 4]:
                    for ok, v in ((12, .85), (0, .5)):
                        taruh(nada(dasar + ok + c, l * b + .7, "pad"), t0 + s * b, v * g, .1)
            if i % 4 == 0:
                taruh(K["dentum"], t0, .6 * g)
            for s, v in ((0, .5), (1.5, .28), (2, .4), (3.5, .28)) if i >= 2 else ():
                taruh(K["taiko"], t0 + s * b, v * g, .2 * (-1) ** int(s))
            if i % 4 == 3:
                taruh(K["naik"], t0 + bar - 2.4, .4)
        elif sua == "info":
            for c in ch:
                taruh(nada(ak + 12 + c, bar + .4, "pad"), t0, .3, (c - 3) / 8)
            pola = [0, 2, 1, 2, 0, 2, 1, 2] if seed % 2 else [0, 1, 2, 1, 2, 1, 0, 1]
            for s, k in enumerate(pola):
                taruh(nada(ak + 24 + ch[k] + (12 if s == 4 and i % 2 else 0), .6, "marimba"), t0 + s * b / 2, .42, .4 * (-1) ** s)
            for s in (0, 1.5, 2, 3.5):
                taruh(nada(ak, b * .8, "bas"), t0 + s * b, .6)
            if penuh:
                for s in (0, 2, 2.5):
                    taruh(K["kick"], t0 + s * b, .7)
                for s in (1, 3):
                    taruh(K["tepuk"], t0 + s * b, .5)
                for s in range(8):
                    taruh(K["hat"], t0 + s * b / 2, .5, .3)
        elif sua == "ceria":
            for s in (.5, 1.5, 2.5, 3.5):
                for j, c in enumerate(ch):
                    taruh(nada(ak + 12 + c, .4, "petik"), t0 + s * b + j * .012, .36, -.3)
            for s, c in ((0, 0), (1, 7), (2, 0), (3, 7)):
                taruh(nada(ak - (5 if c else 0), b * .6, "bas"), t0 + s * b, .65)
            mel = rng.choice([12, 14, 16, 19, 21], 6)
            for s, c in zip((0, .75, 1.5, 2, 2.75, 3.5), mel):
                if i % 4 != 3 or s < 2:
                    taruh(nada(dasar + 12 + int(c), .7, "marimba"), t0 + s * b, .5, .35)
            if penuh:
                for s in (0, 2):
                    taruh(K["kick"], t0 + s * b, .65)
                for s in (1, 3):
                    taruh(K["tepuk"], t0 + s * b, .6)
                for s in range(8):
                    taruh(K["hat"], t0 + s * b / 2, .4 if s % 2 else .2, .3)
        elif sua == "semangat":
            for c in ch:
                taruh(nada(ak + 12 + c, bar + .3, "pad"), t0, .35, (c - 3) / 8)
                for s in (0, .75, 1.5, 2.5, 3.25):
                    taruh(nada(ak + 12 + c, .5, "petik"), t0 + s * b, .3, -.35)
            for s in range(8):
                taruh(nada(ak + (12 if s % 2 else 0), b * .45, "bas"), t0 + s * b / 2, .6)
            for s, c in SEMANGAT[seed][i % 4]:
                taruh(nada(dasar + 12 + c, .8, "piano"), t0 + s * b, .5, .2)
                taruh(nada(dasar + 24 + c, .5, "marimba"), t0 + s * b, .35, .35)
            for s in range(4):
                taruh(K["kick"], t0 + s * b, .9)
                taruh(K["hat"], t0 + (s + .5) * b, .6, .3)
            # tepuk tangan ala tribun: dua-empat, lalu isian di akhir tiap 4 bar
            for s in (1, 3) if i % 4 != 3 else (1, 2, 2.5, 3, 3.25, 3.5, 3.75):
                taruh(K["tepuk"], t0 + s * b, .8, .1)
                taruh(K["tepuk"], t0 + s * b + .013, .5, -.4)
        elif sua == "satir":
            for s, c in ((0, 0), (2, -5)):  # um-pah tuba
                taruh(nada(ak + c - (0 if ak + c < 50 else 12), b * .8, "bas"), t0 + s * b, .9)
            for s in (1, 3):
                for c in ch:
                    taruh(nada(ak + 12 + c, .25, "petik"), t0 + s * b, .4, -.3)
                taruh(K["tepuk"], t0 + s * b, .22, .2)
            for s in range(4):
                taruh(K["tik"], t0 + (s + .5) * b, .22, .4)
            for s, c in SATIR[seed][i % 4]:
                taruh(nada(dasar + 12 + c, .4, "petik"), t0 + s * b, .62, .15)
                taruh(nada(dasar + 24 + c, .4, "marimba"), t0 + s * b, .45, .35)
            if i % 4 == 3:  # wah, wah, wah, waaah
                for s, c, l in ((0, 7, .8), (1, 6, .8), (2, 5, .8), (3, 4, 1.0)):
                    taruh(nada(dasar + 12 + c, l * b, "trombon"), t0 + s * b, .75, -.1)
        elif sua == "haru":
            g = .3 + .3 * min(1, i / 6)  # gesekan makin penuh
            for c in ch:
                taruh(nada(ak + 12 + c, bar + .9, "pad"), t0, g, (c - 3) / 8)
            taruh(nada(ak, 3.5, "piano"), t0, .6)
            for s, k in enumerate((0, 1, 2, 1, 0, 1, 2, 1)):
                taruh(nada(ak + 12 + ch[k], 1.8, "piano"), t0 + s * b / 2 + rng.uniform(0, .015), .2, -.25)
            for s, c, l in HARU[seed][i % 4]:
                taruh(nada(dasar + 12 + c, l * b + 1.5, "piano"), t0 + s * b, .62, .15)
                if i >= 4:
                    taruh(nada(dasar + c, l * b + .5, "pad"), t0 + s * b, .45, .3)
        else:
            for c in ch:
                taruh(nada(ak + 12 + c, bar + .8, "pad"), t0, .5, (c - 3) / 8)
            taruh(nada(ak, 3, "piano"), t0, .55)
            urut = [0, 7, 12, 12 + ch[1], 19, 12] if i % 2 else [0, 7, 12 + ch[1], 12, 7]
            for s, c in enumerate(urut):
                taruh(nada(ak + 12 + c, 2.6, "piano"), t0 + s * b * .66 + rng.uniform(0, .02), .36, .25)
    x = np.stack([kiri, kanan], 1)
    # gema ringan, melingkar
    y = x.copy()
    for dt, g in ((.041, .25), (.097, .2), (.173, .15), (.29, .1), (.47, .06)):
        y += g * np.roll(x[:, ::-1], int(dt * R), 0)
    # redam nada tinggi supaya teks/video tetap utama
    F = np.fft.rfft(y, axis=0)
    f = np.fft.rfftfreq(N, 1 / R)
    F *= (1 / (1 + (f / 7000) ** 4))[:, None] * (f > 32)[:, None]
    y = np.tanh(np.fft.irfft(F, N, axis=0) / 1.6)
    y *= .89 / np.abs(y).max()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(R), "-ac", "2", "-i", "-", "-af",
                    "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "160k", str(D / f"{nama}.mp3")],
                   input=(y * 32767).astype("<i2").tobytes(), check=True)
    print(f"{nama}: {N / R:.1f} dtk")


if __name__ == "__main__":
    for n in sys.argv[1:] or LAGU:
        buat(n)
