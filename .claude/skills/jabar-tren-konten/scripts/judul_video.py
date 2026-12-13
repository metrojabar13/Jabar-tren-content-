#!/usr/bin/env python3
"""Tempel judul gaya @jabar_tren ke video kiriman pengguna -> reel 1080x1920 siap IG.

Pakai (dari root repo):
  python3 .claude/skills/jabar-tren-konten/scripts/judul_video.py VIDEO OUTDIR \
      --kicker "LALU LINTAS" --l1 "MACET" --l2 "MENGULAR" \
      [--sub "Kendaraan cuma bisa merayap"] [--credit "Video: Istimewa"] [--bawah "teks kuning di bar bawah"]

Video vertikal 9:16 -> judul di atas video dengan gradasi navy.
Video lain (mis. 4:5, 16:9) -> video ditaruh di tengah, judul di bar navy atas, kredit di bar bawah.
Hasil: OUTDIR/judul.png, OUTDIR/reel.mp4 (encode aman IG), OUTDIR/cover.jpg.
"""
import argparse, json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
sys.path.insert(0, os.path.join(ROOT, 'generator'))
from render import font, F_BLACK, F_BOLD, F_SEMI, logo
from PIL import Image, ImageDraw

W, H = 1080, 1920; NAVY = (11, 31, 58); Y = (255, 199, 44)
ENC = ['-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'slow', '-b:v', '3000k',
       '-maxrate', '3500k', '-bufsize', '7000k', '-g', '60', '-keyint_min', '60', '-sc_threshold', '0',
       '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2',
       '-movflags', '+faststart']

def probe(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height:format=duration', '-of', 'json', v], capture_output=True, text=True).stdout
    j = json.loads(o); s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])

def fit(d, text, start, minsize, maxw):
    s = start
    while s > minsize and d.textlength(text, font=font(F_BLACK, s)) > maxw: s -= 4
    return font(F_BLACK, s)

def main():
    a = argparse.ArgumentParser()
    a.add_argument('video'); a.add_argument('outdir')
    a.add_argument('--kicker', required=True); a.add_argument('--l1', required=True); a.add_argument('--l2', default='')
    a.add_argument('--sub', default=''); a.add_argument('--credit', default='Video: Istimewa'); a.add_argument('--bawah', default='')
    a.add_argument('--cover-at', type=float, default=None)
    o = a.parse_args(); os.makedirs(o.outdir, exist_ok=True)
    vw, vh, dur = probe(o.video)
    vertical = vh / vw > 1.6
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if vertical:
        g = Image.new('L', (1, 720))
        for y in range(720): g.putpixel((0, y), int(200 * (1 - y / 720) ** 1.2))
        im.paste(Image.new('RGBA', (W, 720), NAVY + (255,)), (0, 0), g.resize((W, 720)))
        top, lgy = 290, 150
    else:
        sh = round(vh * W / vw / 2) * 2; vy = max(0, min(H - sh, 452))
        d.rectangle([0, 0, W, vy], fill=NAVY + (255,)); d.rectangle([0, vy + sh, W, H], fill=NAVY + (255,))
        top, lgy = 150, 70
    lg = logo(88); im.paste(lg, (60, lgy), lg)
    f = font(F_BLACK, 27); tw = d.textlength(o.kicker, font=f)
    if vertical:
        d.rounded_rectangle([60, top, 60 + tw + 44, top + 52], 26, fill=Y); d.text((82, top + 10), o.kicker, font=f, fill=NAVY); y = top + 72
    else:
        d.rounded_rectangle([W - 60 - tw - 44, lgy + 14, W - 60, lgy + 66], 26, fill=Y); d.text((W - 82 - tw, lgy + 24), o.kicker, font=f, fill=NAVY); y = top + 30
    for i, line in enumerate([l for l in (o.l1, o.l2) if l]):
        fl = fit(d, line, 100 if vertical else 92, 56, W - 120)
        if vertical: d.text((64, y + 5), line, font=fl, fill=(0, 0, 0, 140))
        d.text((60, y), line, font=fl, fill=(255, 255, 255, 255) if i == 0 else Y + (255,)); y += int(fl.size * 1.1)
    if o.sub:
        fs = font(F_BOLD, 34); sw = d.textlength(o.sub, font=fs)
        d.rounded_rectangle([60, y + 14, 60 + sw + 48, y + 82], 14, fill=NAVY + (235,)); d.text((84, y + 26), o.sub, font=fs, fill=(255, 255, 255, 255))
    fc = font(F_SEMI, 26)
    if vertical:
        d.text((W - 60 - d.textlength(o.credit, font=fc), H - 330), o.credit, font=fc, fill=(255, 255, 255, 220))
        if o.bawah: fb = font(F_BOLD, 30); d.text((60, H - 290), o.bawah, font=fb, fill=Y)
    else:
        d.text((60, H - 92), o.credit, font=fc, fill=(200, 210, 225, 255))
        if o.bawah: fb = font(F_BOLD, 30); d.text((W - 60 - d.textlength(o.bawah, font=fb), H - 94), o.bawah, font=fb, fill=Y)
    png = os.path.join(o.outdir, 'judul.png'); im.save(png)
    if vertical: vf = f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v]'
    else: vf = f'[0:v]scale={W}:{sh},setsar=1,pad={W}:{H}:0:{vy}:color=0x0B1F3A[v]'
    out = os.path.join(o.outdir, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o.video, '-loop', '1', '-framerate', '30', '-i', png,
                    '-filter_complex', vf + ';[v][1:v]overlay=0:0:shortest=1', *ENC, out], check=True)
    t = o.cover_at if o.cover_at is not None else min(3, dur / 3)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(o.outdir, 'cover.jpg')], check=True)
    print(json.dumps({'reel': out, 'size_mb': round(os.path.getsize(out) / 1e6, 1), 'duration': round(dur, 1), 'vertical': vertical}))

if __name__ == '__main__': main()
