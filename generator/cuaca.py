"""Susun post.json prakiraan cuaca Jabar dari hasil generator/bmkg.py.

Pemakaian: python3 generator/cuaca.py posts/<folder>/bmkg.json carousel|reel
Hasil: posts/<folder>/post.json (lalu render dengan generator/render.py)
"""
import json
import sys
from datetime import date
from pathlib import Path

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN_PANJANG = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
                 "Agustus", "September", "Oktober", "November", "Desember"]
BULAN = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
RANK = {"Cerah": 0, "Cerah Berawan": 1, "Berawan": 2, "Berawan Tebal": 3, "Kabut": 2,
        "Udara Kabur": 2, "Hujan Ringan": 4, "Hujan Sedang": 5, "Hujan Lebat": 6,
        "Petir": 7, "Hujan Petir": 7}


SATUAN = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan",
          "sepuluh", "sebelas"]


def terbilang(n):
    """Angka ke kata (0-99) supaya dibaca natural oleh voice over."""
    n = int(n)
    if n < 12:
        return SATUAN[n] or "nol"
    if n < 20:
        return SATUAN[n - 10] + " belas"
    p, s = divmod(n, 10)
    return SATUAN[p] + " puluh" + (" " + SATUAN[s] if s else "")


def lisan(nama):
    """Nama daerah untuk diucapkan: 'Kab.' dibaca 'Kabupaten'."""
    return nama.replace("Kab. ", "Kabupaten ")


def names_lisan(xs):
    kota = {"Bogor", "Sukabumi", "Bandung", "Cirebon", "Bekasi", "Tasikmalaya"}
    out = [lisan(x["nama"]) if x["nama"].replace("Kab. ", "") in kota else short(x["nama"]) for x in xs]
    if len(out) == 1:
        return out[0]
    return ", ".join(out[:-1]) + (" dan " if len(out) == 2 else ", dan ") + out[-1]


def short(name):
    """Nama pendek untuk tabel (judul slide sudah bilang Kabupaten/Kota)."""
    return name.replace("Kab. ", "")


def names(xs):
    """Nama untuk kalimat: pakai 'Kab.' kalau ada kota bernama sama."""
    kota = {"Bogor", "Sukabumi", "Bandung", "Cirebon", "Bekasi", "Tasikmalaya"}
    out = [x["nama"] if x["nama"].replace("Kab. ", "") in kota else short(x["nama"]) for x in xs]
    return ", ".join(out[:-1]) + " dan " + out[-1] if len(out) > 1 else out[0]


def worst(x):
    c = [v for v in (x["pagi"], x["siang"], x["malam"]) if v]
    return max(c, key=lambda v: RANK.get(v, 2)) if c else "Berawan"


def main(src, fmt):
    src = Path(src)
    data = json.loads(src.read_text())
    rows = data["data"]
    tgl = date.fromisoformat(data["tanggal"])
    label_tgl = f"{HARI[tgl.weekday()]}, {tgl.day} {BULAN[tgl.month]} {tgl.year}"

    for x in rows:
        x["utama"] = worst(x)
    hujan = [x for x in rows if RANK.get(x["utama"], 2) >= 4]
    petir = [x for x in rows if x["utama"] in ("Hujan Petir", "Petir", "Hujan Lebat")]
    sedang = [x for x in rows if x["utama"] == "Hujan Sedang"]
    cerah = [x for x in rows if RANK.get(x["utama"], 2) <= 1]
    hi = max(x["tmax"] for x in rows)
    lo = min(x["tmin"] for x in rows)
    panas = [x for x in rows if x["tmax"] == hi]
    sejuk = [x for x in rows if x["tmin"] == lo]

    if len(hujan) >= len(rows) / 2:
        hook = f"{len(hujan)} dari {len(rows)} daerah di Jabar bakal hujan hari ini"
        hl = [f"{len(hujan)} dari {len(rows)}"]
        sub = "Siapin payung sebelum berangkat!"
    else:
        hook = "Cuaca Jabar hari ini mayoritas berawan"
        hl = ["berawan"]
        sub = "Tapi beberapa daerah tetap waspada hujan"

    slides = [{"kind": "hook", "title": hook, "highlight": hl,
               "sub": f"{label_tgl} · Prakiraan BMKG", "seconds": 3.5}]

    waspada = []
    if petir:
        waspada.append("Hujan petir: " + names(petir) + ".")
    if sedang:
        waspada.append("Hujan sedang: " + names(sedang) + ".")
    if waspada:
        slides.append({"num": "!", "title": "Daerah yang perlu waspada",
                       "body": " ".join(waspada) + " Hindari berteduh di bawah pohon dan baliho.",
                       "seconds": 5})

    order = sorted(rows, key=lambda x: x["kode"])
    for i in range(0, len(order), 9):
        part = order[i:i + 9]
        slides.append({
            "kind": "table",
            "title": "Kabupaten" if part[0]["kode"] < "70" and part[-1]["kode"] < "70"
                     else ("Kota" if part[0]["kode"] >= "70" else "Kabupaten & Kota"),
            "subtitle": "Suhu (°C) · kondisi terberat hari ini",
            "rows": [{"name": short(x["nama"]), "temp": f'{x["tmin"]}–{x["tmax"]}',
                      "cond": x["utama"]} for x in part],
            "seconds": 5,
        })

    info = (f"Paling panas: {names(panas)}, sampai {hi}°C. "
            f"Paling sejuk: {names(sejuk)}, {lo}°C.")
    if cerah:
        info += " Paling cerah: " + names(cerah) + "."
    slides.append({"num": "i", "title": "Rangkuman hari ini", "body": info, "seconds": 4.5})
    slides.append({"kind": "cta", "title": "Di daerahmu udah hujan belum?",
                   "body": "Komen nama daerahmu. Follow buat update cuaca Jabar tiap pagi.",
                   "seconds": 3.5})

    cap = [f"☁️ Prakiraan cuaca Jawa Barat, {label_tgl}", ""]
    cap.append(f"{len(hujan)} dari {len(rows)} kabupaten/kota diprakirakan hujan hari ini, "
               "umumnya mulai siang sampai sore.")
    if petir:
        cap.append("⚡ Waspada hujan petir: " + names(petir))
    if sedang:
        cap.append("🌧️ Hujan sedang: " + names(sedang))
    if cerah:
        cap.append("☀️ Cenderung cerah: " + names(cerah))
    cap.append(f"🌡️ Suhu {lo}–{hi}°C")
    cap += ["", "Barudak, di daerahmu gimana? Komen di bawah 👇",
            "Share ke temen yang mau berangkat kerja/sekolah!", "",
            "Sumber: BMKG (prakiraan per titik pantau tiap kab/kota). Cuaca bisa berubah, "
            "pantau update di aplikasi Info BMKG.", "",
            "#jabartren #lebihtahujabar #cuacajabar #bmkg #infocuaca"]

    # Naskah voice over (dibacakan suara Mawar). Dibuat ringkas: hemat kredit ElevenLabs.
    vo = [f"Halo Barudak! Ini prakiraan cuaca Jawa Barat hari ini, {HARI[tgl.weekday()]} "
          f"{terbilang(tgl.day)} {BULAN_PANJANG[tgl.month]}, dari BMKG."]
    if len(hujan) >= len(rows) / 2:
        vo.append(f"{terbilang(len(hujan)).capitalize()} dari {terbilang(len(rows))} daerah diprakirakan hujan.")
    else:
        vo.append("Sebagian besar daerah diprakirakan berawan.")
    if petir:
        vo.append(f"Waspada hujan petir di {names_lisan(petir)}.")
    elif sedang:
        vo.append(f"Hujan sedang diprakirakan di {names_lisan(sedang[:3])}.")
    vo.append(f"Suhu antara {terbilang(lo)} sampai {terbilang(hi)} derajat.")
    if cerah:
        vo.append(f"Yang paling cerah, {names_lisan(cerah[:2])}.")
    vo.append("Cek daerahmu di video ini, dan follow Jabar Tren buat update cuaca tiap pagi!")
    voiceover_text = " ".join(vo)

    post = {"date": data["tanggal"], "slot": "06.00", "pillar": "Cuaca harian",
            "format": fmt, "label": "Cuaca Jabar", "slides": slides,
            "caption": "\n".join(cap), "voiceover_text": voiceover_text,
            "voice": {"provider": "ElevenLabs", "voice_id": "4Yq4ejKhkWeLHtZevhaz",
                      "name": "Mawar - Warm Educator & Storyteller",
                      "model_id": "eleven_multilingual_v2"}, "source": "BMKG api.bmkg.go.id", "status": "draft"}
    out = src.with_name("post.json")
    out.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "carousel")
