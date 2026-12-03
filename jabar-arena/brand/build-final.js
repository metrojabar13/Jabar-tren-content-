// Bangun file logo final Jabar Arena: Radar "Simpul Data" + Barlow Condensed Black Italic.
// Jalankan: NODE_PATH=<folder node_modules berisi opentype.js> node build-final.js
const fs = require('fs');
const path = require('path');
const opentype = require('opentype.js');
const { chromium } = require('playwright');

const DIR = __dirname;
const OUT = path.join(DIR, 'final');
fs.mkdirSync(OUT, { recursive: true });

const NAVY = '#0B1F3A', YELLOW = '#FFC72C', WHITE = '#FFFFFF';
const buf = fs.readFileSync(path.join(DIR, 'fonts/barlow-condensed-latin-900-italic.woff'));
const font = opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));

// Teks -> path vektor. Kembalikan {d, w}.
function txt(s, x, y, size) {
  return { d: font.getPath(s, x, y, size).toPathData(2), w: font.getAdvanceWidth(s, size) };
}

// Ikon radar di kotak 220x220 (pusat 110,110).
function radar() {
  const cx = 110, cy = 110, R = 70, a = i => (-90 + i * 60) * Math.PI / 180;
  const P = v => v.map((k, i) => [cx + k * R * Math.cos(a(i)), cy + k * R * Math.sin(a(i))]);
  let g = '';
  [1, .66, .33].forEach(k => P([k, k, k, k, k, k]).forEach(([x, y]) =>
    g += `<circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="${k === 1 ? 4.5 : 3.5}" fill="${WHITE}" fill-opacity=".4"/>`));
  const p = P([.92, .86, .6, .48, .58, .82]);
  g += `<polygon points="${p.map(q => q.map(n => n.toFixed(2)).join(',')).join(' ')}" fill="${WHITE}" fill-opacity=".08" stroke="${YELLOW}" stroke-width="9" stroke-linejoin="round"/>`;
  p.forEach(([x, y], i) => g += i === 0
    ? `<circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="13" fill="${YELLOW}"/>`
    : `<circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="8" fill="${WHITE}" stroke="${NAVY}" stroke-width="4"/>`);
  return `<g transform="translate(0 9)">${g}</g>`;
}

// Wordmark bertumpuk "JABAR" / "ARENA." ; kembalikan {svg, w, h}
function stacked(x, y, size) {
  const lh = size * 0.86;
  const j = txt('JABAR', x, y + size * 0.72, size);
  const ar = txt('ARENA', x, y + size * 0.72 + lh, size);
  const dot = txt('.', x + ar.w, y + size * 0.72 + lh, size);
  return {
    svg: `<path d="${j.d}" fill="${WHITE}"/><path d="${ar.d}" fill="${YELLOW}"/><path d="${dot.d}" fill="${WHITE}"/>`,
    w: Math.max(j.w, ar.w + dot.w), h: size * 0.72 + lh + size * 0.05
  };
}

const svgDoc = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${body}</svg>\n`;
const files = {};

// 1. Foto profil: ikon saja (paling jelas di ukuran kecil)
files['foto-profil-ikon'] = svgDoc(1080, 1080,
  `<rect width="1080" height="1080" fill="${NAVY}"/><g transform="translate(540 540) scale(3.6) translate(-110 -110)">${radar()}</g>`);

// 2. Foto profil lengkap: ikon + wordmark bertumpuk
{
  const size = 210, st = stacked(0, 0, size);
  const iconS = 2.2, iconH = 220 * iconS, gap = 0;
  const total = iconH + gap + st.h, top = (1080 - total) / 2;
  files['foto-profil-lengkap'] = svgDoc(1080, 1080,
    `<rect width="1080" height="1080" fill="${NAVY}"/>
     <g transform="translate(${540 - 110 * iconS} ${top}) scale(${iconS})">${radar()}</g>
     <g transform="translate(${540 - st.w / 2} ${top + iconH + gap})">${st.svg}</g>`);
}

// 3. Logo horizontal (transparan): ikon kiri + wordmark bertumpuk kanan
{
  const size = 200, st = stacked(0, 0, size), iconS = 1.6, iconW = 220 * iconS;
  const W = Math.ceil(iconW + 30 + st.w + 20), H = Math.ceil(Math.max(iconW, st.h));
  files['logo-horizontal'] = svgDoc(W, H,
    `<circle cx="${iconW / 2}" cy="${H / 2}" r="${iconW / 2}" fill="${NAVY}"/>
     <g transform="translate(0 ${(H - iconW) / 2}) scale(${iconS})">${radar()}</g>
     <g transform="translate(${iconW + 30} ${(H - st.h) / 2})">${st.svg}</g>`);
}

// 4. Watermark (transparan, satu baris) untuk pojok slide; versi latar gelap & latar terang
for (const [name, cJabar] of [['watermark', WHITE], ['watermark-latar-terang', NAVY]]) {
  const size = 120, y = size * 0.8;
  const j = txt('JABAR ', 0, y, size), ar = txt('ARENA', j.w, y, size), dot = txt('.', j.w + ar.w, y, size);
  const iconS = 0.62, iconW = 220 * iconS, tw = j.w + ar.w + dot.w;
  const W = Math.ceil(iconW + 18 + tw + 12), H = Math.ceil(iconW);
  files[name] = svgDoc(W, H,
    `<circle cx="${iconW / 2}" cy="${iconW / 2}" r="${iconW / 2}" fill="${NAVY}"/>
     <g transform="scale(${iconS})">${radar()}</g>
     <g transform="translate(${iconW + 18} ${(H - size * 0.8) / 2})">
       <path d="${j.d}" fill="${cJabar}"/><path d="${ar.d}" fill="${cJabar === NAVY ? '#E0A800' : YELLOW}"/><path d="${dot.d}" fill="${cJabar}"/></g>`);
}

// 5. Ikon saja transparan (untuk highlight, stiker, animasi)
files['ikon-radar'] = svgDoc(220, 220, `<circle cx="110" cy="110" r="110" fill="${NAVY}"/>${radar()}`);

(async () => {
  for (const [name, svg] of Object.entries(files)) fs.writeFileSync(path.join(OUT, name + '.svg'), svg);
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [name, svg] of Object.entries(files)) {
    const m = svg.match(/viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"/);
    let w = +m[1], h = +m[2], scale = 1;
    if (name === 'ikon-radar') scale = 1080 / 220;
    if (name.startsWith('watermark')) scale = 2;
    await p.setViewportSize({ width: Math.ceil(w), height: Math.ceil(h) });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await p.screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true,
      clip: { x: 0, y: 0, width: Math.ceil(w), height: Math.ceil(h) }, scale: 'css' });
    if (scale !== 1) {
      const p2 = await b.newPage({ viewport: { width: Math.ceil(w), height: Math.ceil(h) }, deviceScaleFactor: scale });
      await p2.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
      await p2.screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true });
      await p2.close();
    }
  }
  await b.close();
  console.log('selesai:', Object.keys(files).join(', '));
})();
