"""Gabungkan tabel resmi BPS WebAPI (data/raw/bps_<var>.csv, hasil fetch_bps.py)
ke data/indikator_diy.csv. Angka BPS API MENGGANTIKAN angka seed (sekunder)
untuk kombinasi kode-wilayah-periode yang sama.

Urutan:  python scripts/build_seed.py && python scripts/gabung_bps.py
"""
import base64
import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SNAP = ROOT / "data" / "bps_api"  # salinan tabel API yang ikut di-commit (tanpa key)

WIL = {"Kulonprogo": "Kulon Progo", "Kulon Progo": "Kulon Progo", "Bantul": "Bantul",
       "Gunungkidul": "Gunungkidul", "Sleman": "Sleman", "Kota Yogyakarta": "Kota Yogyakarta",
       "D.I. Yogyakarta": "DIY", "Jumlah": "DIY", "Perkotaan+Perdesaan": "DIY"}
SEM = {"Semester 1 (Maret)": "03", "Semester 2 (September)": "09"}

# var_id: (kode, bulan default, turvar yang dipakai, faktor, wilayah khusus)
PETA = {
    142: ("p0", "03", None, 1, None),
    134: ("jml_miskin", "03", None, 1, None),
    168: ("gk", "03", None, 0.001, None),          # Rp -> ribu Rp
    333: ("gini", "03", None, 1, None),
    291: ("tpt", "08", None, 1, None),
    524: ("ipm", "", None, 1, None),
    374: ("pdrb_kapita", "", "Harga Berlaku", 0.001, None),  # ribu -> juta Rp
    383: ("pertumbuhan", "", None, 1, None),
    695: ("upah_buruh", "08", None, 1, None),
    272: ("umk", "", None, 1, None),
    459: ("p0", None, None, 1, {"Perkotaan": "p0_kota", "Perdesaan": "p0_desa"}),
    458: ("gini", None, None, 1, {"Perkotaan": "gini_kota", "Perdesaan": "gini_desa"}),
    343: ("gk", None, None, 0.001, {"Perkotaan": "gk_kota", "Perdesaan": "gk_desa"}),
}


def main() -> None:
    SNAP.mkdir(exist_ok=True)
    baru = []
    for var, (kode, bln, turvar, f, khusus) in PETA.items():
        src = RAW / f"bps_{var}.csv"
        if not src.exists():
            src = SNAP / f"bps_{var}.csv"
        if not src.exists():
            print(f"lewati {var}: belum ditarik")
            continue
        d = pd.read_csv(src)
        if src.parent == RAW:
            d.to_csv(SNAP / src.name, index=False)
        if turvar:
            d = d[d.turvar == turvar]
        for r in d.itertuples():
            k, w = kode, WIL.get(r.wilayah)
            if khusus and r.wilayah in khusus:
                k, w = khusus[r.wilayah], "DIY"
            if w is None:
                continue
            if var == 272 and w == "DIY":
                k = "ump"
            b = SEM.get(r.subperiode, bln) if bln is None else bln
            per = f"{int(r.tahun)}-{b}" if b else str(int(r.tahun))
            if var == 374 and w == "Gunungkidul" and r.nilai < 5000:
                continue  # salah ketik di tabel sumber
            baru.append(dict(kode=k, wilayah=w, periode=per, nilai=round(r.nilai * f, 4),
                             sumber=f"BPSAPI_{var}", catatan=""))
    baru = pd.DataFrame(baru).drop_duplicates(["kode", "wilayah", "periode"])
    seed = pd.read_csv(ROOT / "data" / "indikator_diy.csv")
    kunci = ["kode", "wilayah", "periode"]
    seed = seed[~seed.set_index(kunci).index.isin(baru.set_index(kunci).index)]
    out = pd.concat([seed, baru], ignore_index=True)
    out.to_csv(ROOT / "data" / "indikator_diy.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    src = pd.read_csv(ROOT / "data" / "sumber.csv")
    src = src[~src.kode_sumber.str.startswith("BPSAPI_")]
    tambah = []
    for var in sorted(baru.sumber.str.replace("BPSAPI_", "").astype(int).unique()):
        judul = pd.read_csv(SNAP / f"bps_{var}.csv").judul.iloc[0]
        tambah.append(dict(kode_sumber=f"BPSAPI_{var}", nama_sumber=f"BPS DIY tabel dinamis: {judul}",
                           penerbit_asli="BPS Provinsi DIY",
                           url="https://yogyakarta.bps.go.id/id/statistics-table/2/" + base64.b64encode(f"{var}#2".encode()).decode() + "/",
                           jenis="bps_primer"))
    pd.concat([src, pd.DataFrame(tambah)]).to_csv(ROOT / "data" / "sumber.csv", index=False)
    print(f"{len(baru)} angka BPS API; {len(out)} baris total")


if __name__ == "__main__":
    main()
