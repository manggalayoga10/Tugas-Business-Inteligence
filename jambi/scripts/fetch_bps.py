"""ETL langkah 1: tarik tabel dinamis resmi BPS lewat BPS WebAPI ke data/bps_api/.

    export BPS_API_KEY=xxxx                 # daftar gratis: https://webapi.bps.go.id/developer/
    python scripts/fetch_bps.py             # tarik ulang semua tabel yang dipakai dashboard
    python scripts/fetch_bps.py 943 2132    # hanya tabel tertentu (domain Provinsi Jambi)
    python scripts/fetch_bps.py --cari "penduduk miskin"

Catatan API: parameter th maksimal 3 tahun per panggilan (id tahun = tahun - 1900) dan
server membalas 429 bila dipanggil terlalu cepat, jadi setiap panggilan dicoba ulang.
Tabel yang gagal ditarik sebagian TIDAK disimpan supaya tidak ada celah data diam-diam.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://webapi.bps.go.id/v1/api"
JAMBI, NASIONAL = "1500", "0000"
SNAP = Path(__file__).resolve().parents[1] / "data" / "bps_api"

TABEL = {
    JAMBI: [943, 33, 946, 942, 945, 51, 2132, 2133, 543, 1937, 1936, 844, 402, 1964, 2190, 2108,
            2118, 37, 2182, 2183, 2184, 2185, 182, 465, 2166, 494],
    NASIONAL: [192, 98, 543, 793, 1840],
}
# Tabel nasional memuat semua provinsi; simpan yang dipakai untuk pembanding saja.
SUMATERA = ["ACEH", "SUMATERA UTARA", "SUMATERA BARAT", "RIAU", "JAMBI", "SUMATERA SELATAN", "BENGKULU",
            "LAMPUNG", "KEP. BANGKA BELITUNG", "KEP. RIAU", "INDONESIA"]


def ambil(url: str) -> dict:
    for i in range(7):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tugas-bi-dashboard/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            kode = getattr(e, "code", type(e).__name__)
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"gagal setelah 7 percobaan (terakhir: {kode})")


def urai(js: dict, var: int) -> list[dict]:
    """datacontent dikunci dengan gabungan id vervar+var+turvar+tahun+turtahun."""
    def peta(k):
        return {str(v["val"]): " ".join(str(v["label"]).split()) for v in js.get(k) or []} or {"0": ""}
    judul = " ".join(js["var"][0]["label"].split())
    satuan = js["var"][0].get("unit") or ""
    data = js.get("datacontent") or {}
    rows = []
    for vv, wil in peta("vervar").items():
        for tv, tl in peta("turvar").items():
            for th, thl in peta("tahun").items():
                for tt, ttl in peta("turtahun").items():
                    k = f"{vv}{var}{tv}{th}{tt}"
                    if k in data:
                        rows.append(dict(wilayah=wil, turvar=tl, tahun=thl, subperiode=ttl, nilai=data[k],
                                         judul=judul, satuan=satuan, var_id=var))
    return rows


def tarik(key: str, domain: str, var: int, dari: int, sampai: int) -> list[dict]:
    rows = []
    for a in range(dari, sampai + 1, 3):
        b = min(a + 2, sampai)
        js = ambil(f"{BASE}/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{a - 1900}:{b - 1900}/key/{key}/")
        if js.get("data-availability") == "available":
            rows += urai(js, var)
    if domain == NASIONAL:
        rows = [r for r in rows if r["wilayah"] in SUMATERA]
    return rows


def cari(key: str, domain: str, kata: str) -> None:
    page = pages = 1
    while page <= pages:
        js = ambil(f"{BASE}/list/model/var/lang/ind/domain/{domain}/keyword/{urllib.parse.quote(kata)}/page/{page}/key/{key}/")
        if js.get("data-availability") != "available":
            return print("Tidak ada hasil.")
        pages = js["data"][0].get("pages", 1)
        for it in js["data"][1]:
            print(f'{it["var_id"]:>6}  {" ".join(it["title"].split())}')
        page += 1


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("var", nargs="*", type=int)
    ap.add_argument("--domain", default=JAMBI)
    ap.add_argument("--cari")
    ap.add_argument("--dari", type=int, default=2015)
    ap.add_argument("--sampai", type=int, default=2026)
    a = ap.parse_args()
    key = os.environ.get("BPS_API_KEY")
    if not key:
        sys.exit("Butuh variabel lingkungan BPS_API_KEY")
    if a.cari:
        return cari(key, a.domain, a.cari)
    SNAP.mkdir(parents=True, exist_ok=True)
    gagal = []
    for dom, daftar in ({a.domain: a.var} if a.var else TABEL).items():
        for v in daftar:
            try:
                rows = tarik(key, dom, v, a.dari, a.sampai)
            except RuntimeError as e:
                gagal.append(v)
                print(f"var {v}: {e}")
                continue
            if not rows:
                gagal.append(v)
                print(f"var {v}: tidak ada data")
                continue
            out = SNAP / f"{dom}_{v}.csv"
            with out.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            print(f"var {v}: {len(rows)} baris -> {out.name}")
    if gagal:
        sys.exit(f"Tidak lengkap, periksa: {gagal}")


if __name__ == "__main__":
    main()
