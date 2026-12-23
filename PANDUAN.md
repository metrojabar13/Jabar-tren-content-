# Panduan konten harian @jabar_tren

> **Berlaku sejak 23/12/2026 (permintaan pengguna):** semua video **tanpa voice over**, kecuali pengguna
> memintanya secara eksplisit. Ini mengalahkan semua petunjuk voice over di bawah (cuaca, seri kab/kota,
> slot malam); bagian itu hanya dipakai kalau suara diminta. Reel berita memakai gaya baku
> `.claude/skills/jabar-tren-konten/scripts/reel_teks.py`.

Strategi lengkap: dokumen "Strategi Konten Instagram @jabar_tren"
(https://claude.ai/artifact/SLNSXvfiz6evUnXAY2sYbt). File ini adalah aturan kerja
harian yang dipakai tugas terjadwal. Semua jam dalam WIB.

## Jadwal 5 konten per hari

| Jam   | Slot              | Isi                                                         | Format                           | Persetujuan |
|-------|-------------------|-------------------------------------------------------------|----------------------------------|-------------|
| 06.00 | `pagi`            | Prakiraan cuaca 27 kab/kota Jabar dari BMKG + voice over Siti (Speko) | **Reel** (selalu)              | **Otomatis, tanpa persetujuan** |
| 11.30 | `siang`           | 5 rekomendasi belanja oleh-oleh di Bandung untuk wisatawan | Carousel                        | Draf dulu   |
| 15.30 | `sore`            | Rekomendasi tempat ngopi di Bandung ATAU peristiwa yang lagi hype di Jabar | Carousel/Reel | Draf dulu |
| 18.30 | `malam`           | Kalender mingguan (lihat bawah)                             | sesuai kalender                  | Draf dulu   |
| 20.00 | `kabkota`         | Fakta unik kabupaten/kota Jabar, seri 27 daerah             | Reel                             | Draf dulu   |

Cuaca: **selalu Reel dengan voice over suara Siti** (Speko, Cartesia sonic-3.5).
1. `python3 generator/bmkg.py > <folder>/bmkg.json` lalu `python3 generator/cuaca.py <folder>/bmkg.json reel`
   (post.json berisi `voiceover_text`).
2. Speko `audio_synthesize` dengan body:
   `{"text": <voiceover_text>, "intent": {"language": "id", "optimizeFor": "balanced"},
     "voice": "b441c4fd-4910-4c55-ae56-f0291057e2cc", "constraints": {"allowedProviders": {"tts": ["cartesia"]}}}`
   Panggil **sekali** saja. Hasilnya berisi `url` (berlaku 15 menit, host storage.googleapis.com) dan
   `audio_base64`; kalau output terlalu besar dan disimpan ke file, ambil `url`/`audio_base64` dari file itu.
   Simpan sebagai `<folder>/voiceover.wav`, lalu isi `"voiceover": "voiceover.wav"` dan
   `"voice": {"provider": "Speko/Cartesia", "name": "Siti - Ad Narrator"}` di post.json.
3. Render seperti biasa; durasi slide otomatis disesuaikan dengan panjang suara.
4. Biaya ±$0,03 per video dari saldo Speko. Kalau saldo habis atau sintesis gagal, tetap posting
   **tanpa voice over** dan beri tahu pengguna. (Cadangan: suara Mawar di ElevenLabs, voice_id
   4Yq4ejKhkWeLHtZevhaz, kuota gratis terbatas.)

### Kalender mingguan slot 18.30

| Hari   | Topik                                                         | Format   |
|--------|---------------------------------------------------------------|----------|
| Senin  | Asal-usul nama daerah (seri "Ci-": Cimahi, Cianjur, Ciwidey, …) | Reel     |
| Selasa | Kabar Jabar versi penjelas: "apa artinya buat kamu" (BUKAN harga cabai/harga pangan) | Carousel |
| Rabu   | Jalan/daerah rawan saat musim hujan (longsor, banjir)          | Reel     |
| Kamis  | KDM & kebijakan Jabar yang ngaruh ke warga                     | Reel     |
| Jumat  | Kuliner malam Bandung                                         | Carousel |
| Sabtu  | Fakta unik / tempat bersejarah Jabar                           | Reel     |
| Minggu | "Barudak, daerah mana yang paling…?" + rangkuman minggu ini   | Reel     |

## Alur kerja

1. Folder per konten: `posts/YYYY-MM-DD-<slot>/` berisi `post.json` + hasil render.
   `status`: `draft` → `approved` (setelah pengguna bilang setuju) → `posted`.
2. Draf dikirim ke pengguna ±2 jam sebelum tayang. Tanpa persetujuan: JANGAN posting,
   kirim pengingat saja. Pengecualian: slot `pagi` (cuaca) langsung diposting.
3. Render: `python3 generator/render.py posts/<folder>/post.json`.
   Cuaca: `python3 generator/bmkg.py > posts/<folder>/bmkg.json`, lalu
   `python3 generator/cuaca.py posts/<folder>/bmkg.json carousel|reel`, lalu render.
4. Commit & push ke `main`, lalu posting lewat Windsor.ai (connector `instagram`,
   akun `17841471676361224`) memakai URL dengan commit SHA:
   - Reel: `create_video_post`, `video_url` =
     `https://cdn.jsdelivr.net/gh/metrojabar13/Jabar-tren-content-@<sha>/posts/<folder>/reel.mp4`,
     `cover_url` = raw.githubusercontent `.../<sha>/posts/<folder>/cover.jpg`, `share_to_feed: true`.
   - Carousel: `create_carousel_post`, `image_urls` = raw.githubusercontent `.../<sha>/posts/<folder>/slide-XX.jpg`.
5. **Kalau posting timeout, JANGAN langsung ulangi.** Cek dulu daftar media lewat
   `get_data` (field `media_id`, `timestamp`, `media_permalink`, `media_caption`,
   `force_refresh: true`). Ulangi hanya kalau postingannya memang belum ada.
6. Setelah tayang: isi `status: posted`, `media_id`, `permalink`, `posted_at`, push, lapor ke pengguna.

## Aturan isi

- **Jangan mengarang.** Nama tempat, alamat, harga, jam buka, dan berita wajib dicek
  lewat web search terbaru, dan sumbernya dicatat di `post.json` (`sources`).
  Kalau tidak bisa dipastikan, jangan dicantumkan (misal tulis "harga mulai ±Rp…"
  hanya kalau ada sumbernya).
- Oleh-oleh (slot 11.30): tepat **5 rekomendasi** per posting, sudut pandang wisatawan
  ("pas pulang dari Bandung, bawa ini"). Ganti tema tiap hari supaya tidak berulang, misalnya:
  makanan khas (kue, keripik, peuyeum, batagor kering), sentra belanja (Cibaduyut, Cihampelas,
  Pasar Baru, factory outlet), kerajinan/suvenir (angklung, wayang golek), oleh-oleh dekat
  stasiun/tol, oleh-oleh di bawah Rp50 ribu, oleh-oleh tahan lama untuk dibawa jauh.
  Tiap rekomendasi: nama toko/produk, lokasi, kenapa layak dibeli, kisaran harga **hanya kalau
  ada sumbernya**. Jangan ulang toko yang pernah dibahas (cek `posts/*-siang/`).
- Bukan konten berbayar: jangan menulis seolah-olah endorse/iklan.
  Asia Afrika, dll.), budget karyawan, buka di jam makan siang. Variasikan area & jenis.
- Ngopi/hype: tempat ngopi Bandung yang benar-benar ada; atau peristiwa/tren Jabar yang
  sedang ramai (cek berita hari itu). Jangan ulang tempat yang sudah pernah dibahas
  (cek `posts/`).
- Seri kab/kota (Reel 20.00) **pakai voice over suara Vidi** (ElevenLabs "Vidi - Energetic Indonesian",
  voice_id `fbWrPiTR3TJJxRSdqryZ`, model `eleven_multilingual_v2`, **generations_count 1**, sekali saja tanpa retry).
  Naskah gaya bercerita & bersemangat (±550–650 karakter): buka dengan "Barudak!" + pertanyaan hook, pakai
  "Ternyata…", "Tapi tunggu dulu!", "Dan bukan cuma itu!", tutup dengan ajakan komen & follow. Angka/tahun ditulis
  dengan kata. Simpan naskah di `voiceover_text`, unduh audio ke `<folder>/voiceover.mp3`, isi `"voiceover"`.
  Buat voice over hanya SETELAH isi draf final (supaya tidak bayar dua kali). Cek `account_get_usage` dulu; kalau
  kredit kurang, pakai Speko Andi (voice `a053f6bc-7df4-40de-96d4-de026bc47ce8`, cartesia) atau tanpa suara, dan beri tahu pengguna.
- Slot malam 18.30 (yang formatnya Reel) **pakai voice over suara Arirang** (ElevenLabs "Arirang - Playful and Energetic",
  voice_id `GUayVlRERCW3lAyesWtW`, model `eleven_multilingual_v2`, **generations_count 1**, sekali saja tanpa retry).
  Naskah gaya bercerita & energik (±500–600 karakter), pola sama dengan seri kab/kota ("Barudak!", "Ternyata…",
  "Tapi tunggu dulu!", "Dan bukan cuma itu!", ajakan komen & follow). Simpan di `voiceover_text`, unduh ke
  `<folder>/voiceover.mp3`. Buat suaranya hanya setelah isi draf final. Kalau kredit kurang, pakai Speko Siti/Andi atau
  tanpa suara, dan beri tahu pengguna.
- Seri kab/kota: ikuti `series/kabkota.json` (urutan & yang sudah tayang). Satu daerah
  per hari; tandai `done` setelah tayang.
- Hook di slide/frame pertama, teks besar, maks 6 kata per baris, template navy + putih.
- Sapaan "Barudak". Hashtag: `#jabartren #lebihtahujabar` + 2–3 hashtag topik.
  **Jangan pakai #infojabar.**
- Jangan pakai foto/musik tanpa izin. Pakai aset di `aset/foto` & `aset/musik` kalau cocok.
- Emoji hanya di caption (font slide tidak mendukung emoji).
- **Pakai ilustrasi yang relevan di setiap slide** (field `"illustration"` di tiap slide,
  path ke PNG transparan). Ilustrasi flat dibuat sendiri lewat `aset/ilustrasi/build.js`
  (gaya: bentuk sederhana, warna brand navy/putih/kuning + warna makanan). Pakai yang sudah ada
  kalau cocok (hook, sunda, prasmanan, ayam, mie, kantor); kalau tidak ada yang cocok,
  tambahkan ilustrasi baru di build.js, jalankan `node aset/ilustrasi/build.js`, dan cek visual.
  Jangan pakai foto/gambar dari internet.

- Reel otomatis dirender BERGERAK (generator/motion.py): latar Ken Burns (zoom in/out, geser kiri/kanan bergantian), teks & ilustrasi masuk bertahap dari bawah, transisi antarslide bergantian (dorong kiri, dorong atas, zoom). Untuk versi lama (fade + zoom pelan) isi `"motion": false` di post.json.

## Reel berita (video warga + infografis): `generator/berita.py`

Format seperti berita singkat: klip video sebagai latar, teks muncul per kata mengikuti
narator, infografis kecil yang bergerak, stempel merah, transisi blur, penutup ponsel + logo.

1. Siapkan folder `posts/<folder>/`: klip video (file dari pengguna, catat akun untuk kredit,
   pastikan ada izin), `voiceover.mp3` (ElevenLabs), opsional `musik.mp3`.
2. Tulis `berita.json` (format lengkap ada di docstring `generator/berita.py`). Satu adegan = satu
   kalimat narasi. Teks adegan HARUS sama persis dengan naskah voice over, urutannya juga.
   Gaya kata: `**tebal**`, `_miring serif_`, `==kuning==`.
3. Cek dulu: `python3 generator/berita.py posts/<folder>/berita.json --sheet` (lembar kontak
   1 frame/detik) atau `--still 3.5 10` (frame tertentu).
4. Render: `python3 generator/berita.py posts/<folder>/berita.json` → `reel.mp4`
   (±1,5–2× durasi video).

Sinkron suara: tanpa transkrip, waktu kata diperkirakan dari panjang huruf dan awal tiap adegan
dikunci ke jeda napas narator (akurat ±0,2 dtk). Kalau ada transkrip ber-timestamp, simpan sebagai
`words.json` (`[{"text","start","end"}]`) dan isi `"words": "words.json"` → pakai waktu asli.

Widget (`"widget": {"type": ...}`), waktu `"at"` = detik dari awal adegan atau `"@kata"`:
- `gauge`: ketinggian air/kolam. `steps: [{at, value, fill 0-1, badge?}]`, `label`, `title?`
- `toggle`: jalur buka/tutup. `title, sub, off_at`
- `person`: siluet orang + genangan. `steps: [{at, cm, text?}]`
- `flow`: hujan di hulu → kapasitas saluran. `from, arrow_at, steps: [{at, pct, badge?}]`
- `namecard`: nama + jabatan tokoh. `name, role`
- `map`: skema kawasan (sungai, rel, batas wilayah, titik rawan bernomor).
  `title, left, right, rail, place, badge, badge_at, pins: [{at, x, y}]` (x/y 0-1, atau "river"/"rail")
- `alert`: peringatan dini BMKG. `header, title, sub, title_at, tag, tag_at`
- `checklist`: imbauan dicentang satu-satu. `items: [{title, sub, at}]`
- `route`: rute A → B + pin lokasi. `title, a, b, pin_at, pin_x`
- `chips`: dua/tiga label menyala bergantian. `label, items: [{text, at}]`
- `stat`: angka besar. `label, value, sub`
- `second`: widget kedua di adegan yang sama (mis. `namecard` di atas `map`). `y` menggeser posisi.
Lainnya per adegan: `title` (judul besar), `tag` ("VIDEO WARGA"), `stamp` (`text, at, dx, y`),
`credit`, `cap_y`. Adegan penutup: `{"type": "outro", "headline", "thumb", "dur"}`.
Adegan tanpa teks hanya boleh di akhir (setelah narasi), mis. outro.
