// Sampul highlight Instagram Jabar Arena (1080x1920, ikon di tengah) + papan pratinjau.
// Jalankan dari folder ini: node build-highlight.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const OUT = path.join(__dirname, 'highlight');
fs.mkdirSync(OUT, { recursive: true });
const N = '#0B1F3A', N2 = '#142E54', Y = '#FFC72C', W = '#FFFFFF', RED = '#FF6B4A';
const node = (x, y, r = 9, f = W) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${f === W ? `stroke="${N}" stroke-width="4"` : ''}/>`;

// Ikon di kotak 220x220, gaya garis tebal + simpul (selaras logo radar).
const ICONS = {
  'mulai-sini': () => { // radar logo
    const cx = 110, cy = 112, R = 70, a = i => (-90 + i * 60) * Math.PI / 180;
    const P = v => v.map((k, i) => [cx + k * R * Math.cos(a(i)), cy + k * R * Math.sin(a(i))]);
    let g = '';
    [1, .66, .33].forEach(k => P([k, k, k, k, k, k]).forEach(([x, y]) => g += `<circle cx="${x}" cy="${y}" r="${k === 1 ? 4.5 : 3.5}" fill="${W}" fill-opacity=".4"/>`));
    const p = P([.92, .86, .6, .48, .58, .82]);
    g += `<polygon points="${p.map(q => q.join(',')).join(' ')}" fill="${W}" fill-opacity=".08" stroke="${Y}" stroke-width="9" stroke-linejoin="round"/>`;
    p.forEach(([x, y], i) => g += i === 0 ? node(x, y, 13, Y) : node(x, y, 8));
    return g;
  },
  'jadwal-wib': () => `
    <circle cx="110" cy="112" r="68" fill="none" stroke="${W}" stroke-width="11"/>
    <line x1="110" y1="112" x2="110" y2="70" stroke="${Y}" stroke-width="11" stroke-linecap="round"/>
    <line x1="110" y1="112" x2="142" y2="128" stroke="${Y}" stroke-width="11" stroke-linecap="round"/>
    ${node(110, 112, 11, Y)}
    <rect x="96" y="30" width="28" height="14" rx="5" fill="${W}"/>`,
  'rapor-prediksi': () => {
    const row = (y, ok) => `
      <circle cx="58" cy="${y}" r="17" fill="${ok ? Y : RED}"/>
      ${ok ? `<path d="M50 ${y} l6 7 l11 -13" fill="none" stroke="${N}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`
           : `<path d="M51 ${y - 7} l14 14 M65 ${y - 7} l-14 14" stroke="${N}" stroke-width="6" stroke-linecap="round"/>`}
      <rect x="88" y="${y - 7}" width="${ok ? 86 : 64}" height="14" rx="7" fill="${W}" ${ok ? '' : 'fill-opacity=".55"'}/>`;
    return row(64, true) + row(112, true) + row(160, false);
  },
  'analisis': () => `
    <rect x="46" y="120" width="26" height="54" rx="6" fill="${W}" fill-opacity=".3"/>
    <rect x="86" y="96" width="26" height="78" rx="6" fill="${W}" fill-opacity=".3"/>
    <rect x="126" y="108" width="26" height="66" rx="6" fill="${W}" fill-opacity=".3"/>
    <rect x="166" y="70" width="26" height="104" rx="6" fill="${W}" fill-opacity=".3"/>
    <polyline points="59,100 99,74 139,88 179,46" fill="none" stroke="${Y}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
    ${node(59, 100, 8)}${node(99, 74, 8)}${node(139, 88, 8)}${node(179, 46, 12, Y)}
    <line x1="36" y1="184" x2="200" y2="184" stroke="${W}" stroke-width="7" stroke-linecap="round"/>`,
  'uji-alat': () => `
    <path d="M38 138 L40 96 Q41 86 51 88 L84 96 Q100 72 124 84 L150 102 Q186 110 190 132 L190 138 Z"
          fill="${W}" fill-opacity=".1" stroke="${W}" stroke-width="10" stroke-linejoin="round"/>
    <rect x="30" y="138" width="168" height="24" rx="12" fill="${Y}"/>
    <line x1="98" y1="96" x2="110" y2="108" stroke="${Y}" stroke-width="7" stroke-linecap="round"/>
    <line x1="112" y1="88" x2="124" y2="100" stroke="${Y}" stroke-width="7" stroke-linecap="round"/>
    <circle cx="66" cy="70" r="0" fill="none"/>`,
  'koreksi': () => `
    <g transform="rotate(-45 110 110)">
      <rect x="62" y="90" width="104" height="40" rx="8" fill="${W}"/>
      <rect x="62" y="90" width="22" height="40" rx="6" fill="${W}" fill-opacity=".45"/>
      <path d="M166 90 L200 110 L166 130 Z" fill="${Y}" stroke="${Y}" stroke-width="6" stroke-linejoin="round"/>
    </g>
    <line x1="44" y1="186" x2="176" y2="186" stroke="${Y}" stroke-width="8" stroke-linecap="round" stroke-dasharray="1 20"/>`,
  'olahraga-jabar': () => `
    <path d="M110 192 C 82 156 56 128 56 94 A54 54 0 1 1 164 94 C164 128 138 156 110 192 Z"
          fill="${W}" fill-opacity=".08" stroke="${Y}" stroke-width="10" stroke-linejoin="round"/>
    <circle cx="110" cy="94" r="28" fill="${W}"/>
    <polygon points="110.0,82.0 121.4,90.3 117.1,103.7 102.9,103.7 98.6,90.3" fill="${N}"/>
    <path d="M110 66 V82 M137 85 L121 90 M127 117 L117 104 M93 117 L103 104 M83 85 L99 90" stroke="${N}" stroke-width="4" stroke-linecap="round"/>`,
};
const LABEL = {
  'mulai-sini': 'Mulai Sini', 'jadwal-wib': 'Jadwal WIB', 'rapor-prediksi': 'Rapor Prediksi',
  'analisis': 'Analisis', 'uji-alat': 'Uji Alat', 'koreksi': 'Koreksi', 'olahraga-jabar': 'Olahraga Jabar',
};

// Sampul story 1080x1920: latar navy, cincin halus, ikon besar di tengah (aman untuk potongan lingkaran IG).
const cover = k => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">
  <rect width="1080" height="1920" fill="${N}"/>
  <circle cx="540" cy="960" r="420" fill="${N2}"/>
  <g transform="translate(540 960) scale(2.7) translate(-110 -112)">${ICONS[k]()}</g></svg>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const k of Object.keys(ICONS)) {
    const svg = cover(k);
    fs.writeFileSync(path.join(OUT, `${k}.svg`), svg);
    await p.setContent(`<body style="margin:0">${svg}</body>`);
    await p.screenshot({ path: path.join(OUT, `${k}.png`) });
  }
  // Papan pratinjau: tampilan seperti di profil IG
  const items = Object.keys(ICONS).map(k => `<div style="text-align:center;width:180px">
    <div style="width:150px;height:150px;margin:0 auto;border-radius:50%;padding:6px;border:3px solid #3a4f6e">
      <svg viewBox="0 0 220 220" width="132" height="132" style="border-radius:50%;background:${N}">
        <circle cx="110" cy="110" r="110" fill="${N}"/><g transform="translate(110 112) scale(.78) translate(-110 -112)">${ICONS[k]()}</g></svg></div>
    <div style="font:500 22px Inter;color:#fff;margin-top:12px">${LABEL[k]}</div></div>`).join('');
  await p.setViewportSize({ width: 1440, height: 420 });
  await p.setContent(`<body style="margin:0;background:#000;padding:60px 40px;font-family:Inter">
    <div style="font:700 22px Inter;color:#8FA0B8;margin-bottom:28px">Pratinjau highlight di profil @jabar_arena</div>
    <div style="display:flex;gap:12px">${items}</div></body>`);
  await p.screenshot({ path: path.join(OUT, '_pratinjau.png') });
  await b.close();
  console.log('selesai', Object.keys(ICONS).length, 'sampul');
})();
