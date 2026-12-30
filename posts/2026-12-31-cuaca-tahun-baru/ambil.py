"""Prakiraan BMKG malam tahun baru (31 Des 17.00 s.d. 1 Jan 02.00 WIB), 27 kab/kota."""
import sys,json;from concurrent.futures import ThreadPoolExecutor as P
sys.path.insert(0,"generator");import bmkg
K=json.load(open("generator/bmkg_lokasi.json"))
def g(k):
    for _ in range(3):
        try:
            d=bmkg.get(K[k])["data"][0];break
        except Exception as e: err=e
    else: return k,str(err)
    s={c["local_datetime"]:{"cuaca":c["weather_desc"],"t":c["t"],"hu":c["hu"],"analisis":c["analysis_date"]} for h in d["cuaca"] for c in h if "2026-12-31 16"<=c["local_datetime"]<="2027-01-01 03"}
    return k,{"nama":bmkg.KABKOTA[k],"kec":d["lokasi"]["kecamatan"],"jam":s}
R=dict(P(4).map(g,K));json.dump(R,open("posts/2026-12-31-cuaca-tahun-baru/bmkg.json","w"),ensure_ascii=False,indent=1)
for k,v in R.items():
    print(v if isinstance(v,str) else (v["nama"],v["kec"],[(j[5:13],x["cuaca"],x["t"]) for j,x in v["jam"].items()]))
print({x["analisis"] for v in R.values() if isinstance(v,dict) for x in v["jam"].values()})
