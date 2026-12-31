---
name: jabar-tren-konten
description: Alur kerja lengkap konten Instagram @jabar_tren (media info Jawa Barat) di repo jabar-tren-content-: grafis single post berita, carousel infografis, beri judul/caption ke video kiriman, reel berita teks bergantian di atas video penuh (gaya baku), sampai posting lewat Windsor.ai dan verifikasi. Pakai skill ini setiap kali pengguna minta "buatkan grafis/single post/carousel/infografis/reel/judul video/caption" untuk @jabar_tren, mengirim foto atau video "sumber istimewa", menulis "gas tayangkan"/"setuju"/"tayangkan", atau minta riset data Jabar untuk konten, walaupun tidak menyebut nama skill ini.
---

# Konten @jabar_tren

Akun berita & info Jawa Barat dengan sapaan "Barudak". Pengguna mengirim bahan (foto, video,
narasi berita, atau sekadar topik), Claude meriset, membuat draf, minta persetujuan, lalu
menayangkan. Jadwal slot harian, seri kab/kota, dan format `berita.py` ada di `PANDUAN.md`
di root repo — baca bagian yang relevan kalau tugasnya menyangkut itu.

Saat ini **posting otomatis dijeda**: kerjakan hanya yang diminta pengguna.

## Aturan yang tidak boleh dilanggar (dan alasannya)

1. **Persetujuan dulu.** Semua konten (kecuali cuaca harian) baru diposting setelah pengguna
   menulis "setuju", "tayangkan", atau "gas tayangkan" — atau dari awal bilang "langsung tayang".
   Postingan di akun publik tidak bisa ditarik diam-diam. Kalau perintahnya ambigu
   (mis. "langsung ke TA"), buat drafnya dan minta konfirmasi, jangan menebak ke arah posting.
2. **Jangan memposting ulang setelah timeout.** Windsor sering timeout di reel padahal sukses.
   Set `status: sent_unconfirmed`, cek `get_data`, dan tanya pengguna. Posting ganda lebih
   memalukan daripada menunggu.
3. **Fakta harus terverifikasi.** Cek lewat WebSearch, catat sumber di slide/caption. Jangan
   mengarang harga, jam buka, angka, atau jabatan. Kalau narasi dari pengguna tidak bisa
   dicocokkan dengan berita mana pun, tetap boleh dibuat, tapi bilang terus terang ke pengguna.
   Bedakan yang sudah terjadi dan yang baru dijadwalkan (mis. "terpilih" vs "dilantik").
4. **Kritis tapi adil.** Pengguna ingin konten yang kritis pada kebijakan pemerintah. Kritik
   penyajian data dan kebijakannya dengan fakta; jangan menuduh manipulasi tanpa bukti.
   Jangan mengutip sumber di luar konteks hanya karena kalimatnya cocok dengan narasi.
5. **Hashtag:** `#jabartren #lebihtahujabar` + 2–3 tag topik. **Jangan pernah `#infojabar`.**
6. **Kasus pidana dengan anak:** tanpa nama/inisial, tanpa foto CCTV atau foto pelaku.
7. **Visual:** hanya foto/video kiriman pengguna (kredit "Foto/Video: Istimewa" atau sesuai
   permintaan) atau ilustrasi buatan sendiri. Jangan unduh gambar dari internet.
8. **Privasi:** jangan kirim nama, email, atau detail proyek pengguna ke layanan luar.
9. **Guyonan** (kalau diminta): arahkan ke situasinya, bukan ke fisik, pakaian, gender, atau
   kondisi ekonomi orangnya. Pernyataan pejabat tetap ditulis lurus.
10. **Tanpa voice over** di semua video, termasuk cuaca, kecuali pengguna memintanya secara
    eksplisit. Pakai teks di layar dan musik latar.

## Gaya visual

- Warna: navy `#0B1F3A`, putih, kuning `#FFC72C`; aksen hijau `(70,200,140)` untuk "baik",
  merah `(255,110,95)` untuk "buruk". Font Inter lewat `generator/render.py`:
  `from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo`.
- Feed: kanvas 1080×1350. Reel: 1080×1920. Logo kiri atas, pil kuning label topik kanan atas.
- Judul pendek, besar, kata kedua kuning. Hindari judul yang terdengar seperti AI (pola
  "Dua Wajah, Satu Kota", "Lebih dari Sekadar…"). Pilih bahasa sehari-hari:
  "Beda Kawasan Beda Nasib", "Tugu Sepatu Ganti 'Patung'".
- Emoji hanya di caption (font slide tidak mendukung emoji).
- Selalu render lalu **lihat hasilnya** (Read gambar / lembar kontak). Perbaiki teks yang
  keluar batas, tumpang tindih, atau ruang kosong besar sebelum dikirim.

- **Single post foto + kotak judul** (gaya yang diminta pengguna 25 Des 2026): `scripts/foto_judul.py
  posts/<folder>/foto.json`, 1 foto penuh atau 2 foto bertumpuk, kotak judul di tengah dengan bayangan
  geser, logo di bawah kotak, kredit kiri atas. Judul 2-4 kata huruf besar, sub maks 2 baris.
  **Selalu navy + bayangan kuning** (dipilih pengguna); kuning hanya kalau diminta. Contoh di `aset/contoh-foto-judul/`.

## Folder & file

`posts/YYYY-MM-DD-<topik>/` berisi `make.py` (skrip PIL), gambar `slide-0N.jpg` atau `reel.mp4`
+ `cover.jpg`, dan `post.json`:
```json
{"type": "image|carousel|reel", "status": "draft", "files": ["slide-01.jpg"], "caption": "..."}
```
Contoh `make.py` yang bisa ditiru: `posts/2026-12-11-wapres/` (single post foto + angka +
timeline + profil), `posts/2026-12-13-trotoar/` (carousel perbandingan foto + data anggaran),
`posts/2026-12-07-ekonomi/` (carousel kritik data). Video mentah dinamai `k-*.mp4` (di-gitignore).

## Jenis permintaan

**Single post dari foto + berita.** Riset faktanya (2–3 pencarian), lalu satu slide: foto di
atas dengan gradasi navy, judul, kotak angka kunci (mis. 715 dari 727 hadir), timeline atau poin,
profil singkat, baris sumber. Kalau pengguna minta "tambahkan data X", cari datanya dulu, jangan
mengisi dengan perkiraan.

**Carousel infografis.** 4–6 slide: cover dengan hook, isi, slide data dengan sumber per angka,
dan CTA. Pengguna lebih suka CTA digabung di slide terakhir yang berisi data, bukan slide
penutup terpisah. Kirim juga pratinjau tampilan di HP kalau diminta.

**Beri judul ke video kiriman.** Lihat isinya dulu (lembar kontak:
`ffmpeg -i V -vf "fps=8/DUR,scale=270:-1,tile=4x2" -frames:v 1 sheet.jpg`), lalu:
```bash
python3 .claude/skills/jabar-tren-konten/scripts/judul_video.py posts/<folder>/k-raw.mp4 posts/<folder> \
  --kicker "LALU LINTAS" --l1 "MACET" --l2 "MENGULAR" --sub "..." [--bawah "..."] [--credit "Video: Istimewa"]
```
Skrip otomatis memilih tata letak (video 9:16 → judul di atas video; selain itu → bar navy
atas/bawah), encode aman IG, dan membuat `cover.jpg`. Jangan menulis lokasi/waktu yang tidak
terlihat di video atau tidak disebut pengguna; tanyakan kalau perlu.

**Reel berita (gaya baku, disetujui pengguna 23/12/2026).** Default untuk semua reel berita dari
video kiriman: video satu layar penuh, kotak judul navy di 4 detik pertama, lalu kalimat pendek
bergantian di bawah (±4 detik, fade), kredit kiri atas, logo kanan atas, penutup logo. Musik
latar saja, **tanpa voice over** dan tanpa panel teks setengah layar. Tulis `teks.json` (format di
docstring skrip), lalu:
```bash
python3 .claude/skills/jabar-tren-konten/scripts/reel_teks.py posts/<folder>/teks.json
```
5–8 kalimat, satu fakta per kalimat, maksimal 4 baris; joks (kalau diminta) setelah fakta, ajakan
komentar di kalimat terakhir. Judul/watermark lama di video dibuang dengan `crop` (utama) atau
`delogo` (kecil), dan kredit pemiliknya tetap ditulis. Lihat lembar kontak sebelum dikirim.
**Musik harus bervariasi** (permintaan pengguna): isi `suasana` di `teks.json` sesuai isi berita:
`tegang` (bencana, penertiban, kriminal), `info` (kebijakan, layanan, ekonomi), `ceria` (guyonan,
wisata, kuliner), `tenang` (duka), `haru` (kisah menyentuh, kebaikan warga), `alam` (tumbuhan, satwa, pemandangan; takjub ala dokumenter), `semangat` (Persib, olahraga, prestasi), `satir` (sindiran jenaka), `sunda` (budaya dan acara khas Sunda; buatan `buat_sunda.py`). Skrip menggilir lagunya otomatis; `--ganti-musik`
mengganti lagu tanpa render ulang. Untuk suasana tegang, pakai `tegang-3` (investigasi) atau `tegang-4` (dramatis): pengguna menilai `tegang-2` kurang tegang.
Tambah lagu lewat `aset/musik/buat_musik.py`, jangan unduh.
Berita duka: tanpa joks, selalu `tenang`. Kalau suara di video itu isinya (orang bicara), pakai
`"suara_asli": true`: suara asli utuh, tanpa musik. Contoh jadi: `posts/2026-12-23-denda/`.

**Reel dengan voice over (hanya kalau diminta).** Pakai `generator/berita.py` (lihat PANDUAN.md). Voice over:
Speko Cartesia "Andi" (`a053f6bc-7df4-40de-96d4-de026bc47ce8`, constraints tts `["cartesia"]`,
language `id`); cuaca pakai Siti. Kredit ElevenLabs hampir habis — hindari. Panggil sintesis
sekali saja; kalau output terlalu besar, ambil `audio_base64` dari file tool-results dengan Python.
Lalu `audio_transcribe` (word_timestamps) → `words.json`.

## Caption

Buka dengan "Barudak, …" + hook satu kalimat. Isi fakta singkat, poin pakai 📌, pertanyaan
ajakan komentar, baris `Sumber: …`, kredit foto/video, lalu hashtag. Tulis dengan bahasa
manusia (tanpa em dash beruntun atau frasa AI klise).

## Commit, posting, verifikasi

1. Commit & push:
   ```bash
   git add <file> && git -c user.name="metrojabar13" -c user.email="metrojabar13@users.noreply.github.com" commit -qm "<pesan>" \
     && git pull -q --rebase && git -c push.negotiate=true push -q origin main
   ```
   Akhiri pesan commit dengan baris atribusi dari system reminder sesi.
2. Kirim draf ke pengguna (SendUserFile, `display: render`), tulis ringkasan isi + catatan
   verifikasi, dan akhiri dengan pertanyaan persetujuan.
3. Setelah disetujui, posting via Windsor (connector `instagram`, akun `17841471676361224`),
   URL memakai SHA commit (`git rev-parse HEAD`):
   - Single: `create_image_post` `{image_url, caption}` — raw.githubusercontent.com/metrojabar13/Jabar-tren-content-/<sha>/path
   - Carousel: `create_carousel_post` `{image_urls: [...], caption}`
   - Reel: `create_video_post` `{video_url: https://cdn.jsdelivr.net/gh/metrojabar13/Jabar-tren-content-@<sha>/posts/<dir>/reel.mp4, cover_url (raw), share_to_feed: true, caption}`
     (jsdelivr 403 dari sandbox itu normal; Instagram tetap bisa mengambilnya.)
4. Verifikasi: `get_data` fields `[media_id, media_type, timestamp, media_permalink]`,
   `date_preset: last_3dT`, `force_refresh: true`. Data bisa ter-cache ±1 jam; kalau belum
   muncul tapi respons posting berhasil, catat media_id dan bilang link menyusul.
   Setelah timeout, cek `get_action_history` (connector `instagram`): tidak ter-cache dan memuat
   `succeeded` per posting, biasanya muncul 1–2 menit kemudian.
5. Update `post.json` (`status: posted`, `media_id`, `permalink`, `posted_at`), commit, lapor
   link ke pengguna, dan ingatkan pekerjaan yang masih menunggu.
