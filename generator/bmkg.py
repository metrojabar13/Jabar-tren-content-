"""Ambil prakiraan cuaca BMKG untuk 27 kab/kota Jawa Barat.

Sumber: API publik BMKG (https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4=...).
Kode adm4 per kab/kota disimpan di generator/bmkg_lokasi.json; kalau belum ada,
skrip mencari satu desa/kelurahan yang valid di tiap kab/kota lalu menyimpannya.

Pemakaian: python3 generator/bmkg.py [YYYY-MM-DD] > data.json
"""
import json, sys, time, urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

API = "https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4="
LOK = Path(__file__).with_name("bmkg_lokasi.json")
KABKOTA = {
    "01": "Kab. Bogor", "02": "Kab. Sukabumi", "03": "Kab. Cianjur", "04": "Kab. Bandung",
    "05": "Kab. Garut", "06": "Kab. Tasikmalaya", "07": "Kab. Ciamis", "08": "Kab. Kuningan",
    "09": "Kab. Cirebon", "10": "Kab. Majalengka", "11": "Kab. Sumedang", "12": "Kab. Indramayu",
    "13": "Kab. Subang", "14": "Kab. Purwakarta", "15": "Kab. Karawang", "16": "Kab. Bekasi",
    "17": "Kab. Bandung Barat", "18": "Kab. Pangandaran",
    "71": "Kota Bogor", "72": "Kota Sukabumi", "73": "Kota Bandung", "74": "Kota Cirebon",
    "75": "Kota Bekasi", "76": "Kota Depok", "77": "Kota Cimahi", "78": "Kota Tasikmalaya",
    "79": "Kota Banjar",
}
WIB = timezone(timedelta(hours=7))


def get(code):
    req = urllib.request.Request(API + code, headers={"User-Agent": "jabar-tren-content/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def find_codes():
    found = json.loads(LOK.read_text()) if LOK.exists() else {}
    for kk in KABKOTA:
        if kk in found:
            continue
        for kec in ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10"]:
            ok = None
            for desa in ["1001", "2001", "1002", "2002", "1003", "2003"]:
                code = f"32.{kk}.{kec}.{desa}"
                try:
                    d = get(code)
                    if d.get("data") and d["data"][0].get("cuaca"):
                        ok = code
                        break
                except Exception:
                    pass
                time.sleep(0.3)
            if ok:
                found[kk] = ok
                break
        LOK.write_text(json.dumps(found, indent=1, ensure_ascii=False))
    return found


def summarize(day):
    codes = find_codes()
    out = []
    for kk, name in KABKOTA.items():
        if kk not in codes:
            continue
        d = get(codes[kk])["data"][0]
        rows = [x for blk in d["cuaca"] for x in blk if x["local_datetime"].startswith(day)]
        if not rows:
            continue
        def part(h0, h1):
            r = [x for x in rows if h0 <= int(x["local_datetime"][11:13]) < h1]
            return Counter(x["weather_desc"] for x in r).most_common(1)[0][0] if r else None
        out.append({
            "kode": kk, "nama": name,
            "lokasi": f'{d["lokasi"]["desa"]}, {d["lokasi"]["kecamatan"]}',
            "tmin": min(x["t"] for x in rows), "tmax": max(x["t"] for x in rows),
            "hu_max": max(x["hu"] for x in rows),
            "hujan_mm": round(sum(x.get("tp") or 0 for x in rows), 1),
            "pagi": part(6, 12), "siang": part(12, 18), "malam": part(18, 24),
            "analysis_date": rows[0].get("analysis_date"),
        })
        time.sleep(0.3)
    return out


if __name__ == "__main__":
    day = sys.argv[1] if len(sys.argv) > 1 else datetime.now(WIB).strftime("%Y-%m-%d")
    print(json.dumps({"tanggal": day, "sumber": "BMKG", "data": summarize(day)},
                     ensure_ascii=False, indent=1))
