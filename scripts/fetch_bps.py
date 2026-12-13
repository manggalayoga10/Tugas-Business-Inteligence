"""ETL: tarik tabel dinamis resmi BPS Provinsi DIY lewat BPS WebAPI.

Cara pakai
----------
1. Daftar gratis di https://webapi.bps.go.id/developer/ lalu buat App ID (key).
2. Cari ID variabel yang diinginkan:
       python scripts/fetch_bps.py cari --key KEY --kata "kemiskinan"
3. Unduh data satu/lebih variabel (domain 3400 = Provinsi DIY):
       python scripts/fetch_bps.py tarik --key KEY --var 142 --kode p0
   Hasil disimpan ke data/raw/bps_<var>.csv (format panjang) dan bisa
   digabung ke data/indikator_diy.csv dengan opsi --gabung.

Key juga bisa diberikan via variabel lingkungan BPS_API_KEY.
Struktur respons mengikuti dokumentasi WebAPI BPS (model/data):
  datacontent dikunci dengan gabungan id vervar+var+turvar+tahun+turtahun.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://webapi.bps.go.id/v1/api"
DOMAIN_DIY = "3400"
ROOT = Path(__file__).resolve().parents[1]


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "tugas-bi-dashboard/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def cari(key: str, kata: str, domain: str) -> None:
    q = urllib.parse.quote(kata)
    page = 1
    while True:
        url = f"{BASE}/list/model/var/lang/ind/domain/{domain}/keyword/{q}/page/{page}/key/{key}/"
        js = _get(url)
        if js.get("data-availability") != "available":
            print("Tidak ada hasil.")
            return
        meta, items = js["data"][0], js["data"][1]
        for it in items:
            print(f'{it["var_id"]:>6}  {it["title"]}  [{it.get("unit", "")}]')
        if page >= meta.get("pages", 1):
            return
        page += 1


def tarik(key: str, var: str, domain: str, dari: int = 2018, sampai: int = 2026) -> list[dict]:
    """API membatasi parameter th maksimal 3 tahun per panggilan (id tahun = tahun - 1900)."""
    rows, seen = [], set()
    for a in range(dari, sampai + 1, 3):
        b = min(a + 2, sampai)
        url = f"{BASE}/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{a - 1900}:{b - 1900}/key/{key}/"
        try:
            js = _get(url)
        except urllib.error.HTTPError:
            continue
        if js.get("data-availability") != "available":
            continue
        for r in _parse(js, var):
            k = (r["wilayah"], r["turvar"], r["tahun"], r["subperiode"])
            if k not in seen:
                seen.add(k)
                rows.append(r)
    if not rows:
        raise SystemExit(f"Variabel {var}: tidak ada data {dari}-{sampai}")
    return rows


def _parse(js: dict, var: str) -> list[dict]:
    vervar = {str(v["val"]): v["label"] for v in js.get("vervar", [])}
    turvar = {str(v["val"]): v["label"] for v in js.get("turvar", [])} or {"0": ""}
    tahun = {str(v["val"]): v["label"] for v in js.get("tahun", [])}
    turtahun = {str(v["val"]): v["label"] for v in js.get("turtahun", [])} or {"0": ""}
    judul = js["var"][0]["label"] if js.get("var") else var
    satuan = js["var"][0].get("unit", "") if js.get("var") else ""
    data = js.get("datacontent", {})
    rows = []
    for vv, wil in vervar.items():
        for tv, tv_lab in turvar.items():
            for th, th_lab in tahun.items():
                for tt, tt_lab in turtahun.items():
                    k = f"{vv}{var}{tv}{th}{tt}"
                    if k in data:
                        rows.append(dict(wilayah=wil, turvar=tv_lab, tahun=th_lab,
                                         subperiode=tt_lab, nilai=data[k],
                                         judul=judul, satuan=satuan, var_id=var))
    return rows


def normalisasi_wilayah(nama: str) -> str:
    n = nama.lower().replace("kabupaten", "").replace("kab.", "").strip()
    peta = {"kulon progo": "Kulon Progo", "kulonprogo": "Kulon Progo", "bantul": "Bantul",
            "gunungkidul": "Gunungkidul", "gunung kidul": "Gunungkidul", "sleman": "Sleman",
            "kota yogyakarta": "Kota Yogyakarta", "yogyakarta": "Kota Yogyakarta",
            "d i yogyakarta": "DIY", "di yogyakarta": "DIY", "d.i. yogyakarta": "DIY",
            "daerah istimewa yogyakarta": "DIY", "provinsi di yogyakarta": "DIY"}
    return peta.get(n, nama)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("cari", "tarik"):
        p = sub.add_parser(name)
        p.add_argument("--key", default=os.environ.get("BPS_API_KEY"))
        p.add_argument("--domain", default=DOMAIN_DIY)
    sub.choices["cari"].add_argument("--kata", required=True)
    t = sub.choices["tarik"]
    t.add_argument("--var", required=True, nargs="+")
    t.add_argument("--kode", nargs="+", help="kode indikator dashboard untuk tiap --var (mis. p0 ipm tpt)")
    t.add_argument("--dari", type=int, default=2018)
    t.add_argument("--sampai", type=int, default=2026)
    t.add_argument("--gabung", action="store_true", help="tambahkan ke data/indikator_diy.csv")
    a = ap.parse_args()
    if not a.key:
        sys.exit("Butuh API key: --key atau env BPS_API_KEY")
    if a.cmd == "cari":
        cari(a.key, a.kata, a.domain)
        return
    kode = a.kode or [None] * len(a.var)
    (ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)
    gabung = []
    for v, k in zip(a.var, kode):
        rows = tarik(a.key, v, a.domain, a.dari, a.sampai)
        out = ROOT / "data" / "raw" / f"bps_{v}.csv"
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"var {v}: {len(rows)} baris -> {out}")
        if k:
            for r in rows:
                gabung.append(dict(kode=k, wilayah=normalisasi_wilayah(r["wilayah"]),
                                   periode=r["tahun"], nilai=r["nilai"], sumber=f"BPSAPI_{v}",
                                   catatan=" ".join(x for x in (r["turvar"], r["subperiode"]) if x)))
    if a.gabung and gabung:
        target = ROOT / "data" / "indikator_diy.csv"
        with target.open("a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=list(gabung[0])).writerows(gabung)
        with (ROOT / "data" / "sumber.csv").open("a", newline="", encoding="utf-8") as f:
            for v in a.var:
                f.write(f"BPSAPI_{v},BPS WebAPI variabel {v},BPS Provinsi DIY,"
                        f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{a.domain}/var/{v}/,bps_primer\n")
        print(f"{len(gabung)} baris digabung. Periksa duplikat periode sebelum dipakai.")


if __name__ == "__main__":
    main()
