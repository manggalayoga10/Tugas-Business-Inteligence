"""Lapisan analitik Dashboard Jambi Inklusif: data, proyeksi, indeks komposit, peringatan dini,
tipologi Klassen, indeks Williamson, dan narasi otomatis. Dipisah dari UI agar bisa diuji."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
PROV, NAS = "Provinsi Jambi", "Indonesia"

# Pengelompokan geografis barat (hulu) - tengah - timur (pesisir) Sungai Batanghari.
ZONA = {
    "Barat (hulu)": ["Kerinci", "Sungai Penuh", "Merangin", "Sarolangun", "Bungo", "Tebo"],
    "Tengah": ["Batang Hari", "Muaro Jambi", "Kota Jambi"],
    "Timur (pesisir)": ["Tanjab Barat", "Tanjab Timur"],
}
KABKOTA = [w for z in ZONA.values() for w in z]
ZONA_DARI = {w: z for z, ws in ZONA.items() for w in ws}
SINGKAT = {"Kerinci": "KRC", "Sungai Penuh": "SPN", "Merangin": "MRG", "Sarolangun": "SRL", "Bungo": "BGO",
           "Tebo": "TBO", "Batang Hari": "BTH", "Muaro Jambi": "MJB", "Kota Jambi": "KJB", "Tanjab Barat": "TJB",
           "Tanjab Timur": "TJT"}
STATUS = ["Kritis", "Waspada", "Perhatian", "Aman"]
TARGET_NASIONAL = 5.0  # batas atas sasaran kemiskinan 2029 RPJMN 2025-2029 (4,5-5,0%)


# ------------------------------------------------------------------ data
def muat() -> pd.DataFrame:
    df = pd.read_csv(DATA / "indikator_jambi.csv", dtype={"periode": str}, keep_default_na=False)
    df = df.merge(pd.read_csv(DATA / "sumber.csv"), left_on="sumber", right_on="kode_sumber", how="left")
    df = df.merge(pd.read_csv(DATA / "meta_indikator.csv"), on="kode", how="left")
    df["waktu"] = df.periode.map(periode_ke_waktu)
    return df


def geojson() -> dict:
    return json.loads((DATA / "geo" / "jambi_kabkota.geojson").read_text())


def periode_ke_waktu(p: str) -> float:
    """'2025-03' -> 2025.17, '2025-Q2' -> 2025.375, '2025' -> 2025.0 (posisi pada sumbu waktu)."""
    p = str(p)
    if "-Q" in p:
        y, q = p.split("-Q")
        return int(y) + (int(q) - 0.5) / 4
    if "-" in p:
        y, m = p.split("-")
        return int(y) + (int(m) - 1) / 12
    return float(p)


BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def label_periode(p: str) -> str:
    p = str(p)
    if "-Q" in p:
        y, q = p.split("-Q")
        return f"Tw{q} {y}"
    if "-" in p:
        y, m = p.split("-")
        return f"{BLN[int(m) - 1]} {y}"
    return p


def seri(df: pd.DataFrame, kode: str, wilayah: str | list[str] | None = None, rincian: str | None = None) -> pd.DataFrame:
    s = df[df.kode == kode]
    if wilayah is not None:
        s = s[s.wilayah.isin([wilayah] if isinstance(wilayah, str) else wilayah)]
    if rincian is not None:
        s = s[s.rincian == rincian]
    return s.sort_values("waktu", kind="stable")


def periode_lengkap(df: pd.DataFrame, kode: str) -> list[str]:
    """Periode yang datanya tersedia untuk ke-11 kabupaten/kota, terurut."""
    n = df[(df.kode == kode) & df.wilayah.isin(KABKOTA)].groupby("periode").wilayah.nunique()
    return sorted(n[n == len(KABKOTA)].index, key=periode_ke_waktu)


def periode_terbaru(df: pd.DataFrame, kode: str) -> str:
    return periode_lengkap(df, kode)[-1]


def nilai_kab(df: pd.DataFrame, kode: str, periode: str | None = None) -> pd.Series:
    periode = periode or periode_terbaru(df, kode)
    s = df[(df.kode == kode) & (df.periode == periode)]
    return s.set_index("wilayah").nilai.reindex(KABKOTA)


def nilai_prov(df: pd.DataFrame, kode: str, periode: str | None = None, wilayah: str = PROV) -> float | None:
    """Nilai provinsi pada periode yang sama dengan data kab/kota (default: periode kab/kota terbaru)."""
    periode = periode or periode_terbaru(df, kode)
    s = df[(df.kode == kode) & (df.wilayah == wilayah) & (df.periode == periode)]
    return None if s.empty else float(s.nilai.iloc[0])


# ------------------------------------------------------------- proyeksi
def proyeksi_linear(waktu, nilai, sampai: float, langkah: float = 0.5, z: float = 1.2816) -> pd.DataFrame:
    """Tren linear OLS + interval prediksi 80% (z=1,2816). Sederhana dan dapat dijelaskan."""
    x, y = np.asarray(waktu, float), np.asarray(nilai, float)
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    s = np.sqrt(((y - (a + b * x)) ** 2).sum() / max(n - 2, 1))
    xs = np.arange(x.max() + langkah, sampai + 1e-9, langkah)
    yhat = a + b * xs
    se = s * np.sqrt(1 + 1 / n + (xs - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    return pd.DataFrame({"waktu": xs, "prediksi": yhat, "bawah": yhat - z * se, "atas": yhat + z * se, "slope": b})


def tahun_capai(nilai_awal: float, laju: float, target: float, tahun_awal: float) -> float | None:
    """Waktu ketika nilai turun ke target bila laju (poin/tahun, negatif = turun) konstan."""
    if nilai_awal <= target:
        return tahun_awal
    return None if laju >= 0 else tahun_awal + (target - nilai_awal) / laju


def laju_kab(df: pd.DataFrame, kode: str = "p0", awal: str = "2021-03") -> pd.Series:
    akhir = periode_terbaru(df, kode)
    return (nilai_kab(df, kode, akhir) - nilai_kab(df, kode, awal)) / (periode_ke_waktu(akhir) - periode_ke_waktu(awal))


# --------------------------------------------------- tabel & indeks komposit
KOMPONEN_IKW = {
    "Kemiskinan (P0)": ("p0", +1),
    "Pengangguran (TPT)": ("tpt", +1),
    "Defisit IPM": ("ipm", -1),
    "Upah rendah": ("cakupan_upah", -1),
    "Penurunan lambat": ("laju_relatif", +1),
}


def tabel_kab(df: pd.DataFrame) -> pd.DataFrame:
    """Satu baris per kab/kota berisi indikator terkini yang dipakai indeks, peta, dan profil."""
    t = pd.DataFrame(index=pd.Index(KABKOTA, name="wilayah"))
    for k in ("p0", "p1", "jml_miskin", "gk", "gini", "ipm", "uhh", "hls", "rls", "pengeluaran_pk", "tpt", "tpak",
              "pertumbuhan", "pdrb_kapita", "penduduk"):
        t[k] = nilai_kab(df, k)
    t["umk"] = nilai_kab(df, "umk", "2026")  # tahun yang sama dengan garis kemiskinan Maret 2026
    t["umk_2027"] = nilai_kab(df, "umk", "2027")
    t["cakupan_upah"] = t.umk / (t.gk * 1000)
    t["laju_p0"] = laju_kab(df)
    t["laju_relatif"] = t.laju_p0 / nilai_kab(df, "p0", "2021-03") * 100  # % per tahun dari level 2021
    w = df[(df.kode == "wisnus") & df.wilayah.isin(KABKOTA) & df.periode.str.startswith("2024")]
    t["wisnus"] = w.groupby("wilayah").nilai.sum() / 1000
    return t


def indeks_kerentanan(t: pd.DataFrame, bobot: dict[str, float]) -> pd.DataFrame:
    """Skor 0-100 (100 = paling rentan) dari rata-rata tertimbang nilai min-max antar 11 wilayah."""
    m = pd.DataFrame(index=t.index)
    for nama, (kol, arah) in KOMPONEN_IKW.items():
        x = t[kol] * arah
        m[nama] = (x - x.min()) / (x.max() - x.min()) * 100
    w = pd.Series(bobot, dtype=float).reindex(m.columns).fillna(0)
    m["IKW"] = (m * w).sum(axis=1) / w.sum() if w.sum() > 0 else 0.0
    return m


# ------------------------------------------------ tipologi & ketimpangan antarwilayah
KUADRAN = {(True, True): "Maju & tumbuh cepat", (True, False): "Maju tapi tertekan",
           (False, True): "Berkembang cepat", (False, False): "Relatif tertinggal"}


def klassen(df: pd.DataFrame, n_tahun: int = 3) -> tuple[pd.DataFrame, float, float]:
    """Tipologi Klassen: PDRB per kapita & rata-rata pertumbuhan n tahun terakhir terhadap provinsi."""
    th = periode_lengkap(df, "pertumbuhan")[-n_tahun:]
    g = pd.concat([nilai_kab(df, "pertumbuhan", p) for p in th], axis=1).mean(axis=1)
    g_prov = float(np.mean([nilai_prov(df, "pertumbuhan", p) for p in th]))
    y, y_prov = nilai_kab(df, "pdrb_kapita"), nilai_prov(df, "pdrb_kapita")
    k = pd.DataFrame({"pdrb_kapita": y, "pertumbuhan": g})
    k["tipe"] = [KUADRAN[(a >= y_prov, b >= g_prov)] for a, b in zip(y, g)]
    return k, y_prov, g_prov


def williamson(df: pd.DataFrame) -> pd.Series:
    """Indeks Williamson (koefisien variasi tertimbang penduduk) PDRB per kapita harga konstan."""
    out = {}
    for p in periode_lengkap(df, "pdrb_adhk"):
        n = nilai_kab(df, "penduduk", p)
        y = nilai_kab(df, "pdrb_adhk", p) / n
        rata = (y * n).sum() / n.sum()
        out[int(p)] = float(np.sqrt((((y - rata) ** 2) * n / n.sum()).sum()) / rata)
    return pd.Series(out)


# ---------------------------------------------------- peringatan dini
def status_dari(nilai: float, ambang: list[tuple[float, str]]) -> str:
    return next((st for batas, st in ambang if nilai >= batas), "Aman")


def peringatan_dini(df: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    p0, tpt, gini = (nilai_prov(df, k) for k in ("p0", "tpt", "gini"))
    pp = periode_terbaru(df, "p0")
    laju = (p0 - nilai_prov(df, "p0", "2021-03")) / (periode_ke_waktu(pp) - periode_ke_waktu("2021-03"))
    out = []
    for w, r in t.iterrows():
        for ind, val, st, ket in (
            ("Kemiskinan", f"{fmt(r.p0)}%",
             status_dari(r.p0, [(p0 + 2, "Kritis"), (p0, "Waspada"), (TARGET_NASIONAL, "Perhatian")]),
             f"provinsi {fmt(p0)}%; kritis ≥ provinsi + 2 poin"),
            ("Pengangguran", f"{fmt(r.tpt)}%", status_dari(r.tpt, [(tpt * 1.5, "Waspada"), (tpt, "Perhatian")]),
             f"provinsi {fmt(tpt)}%; waspada ≥ 1,5× provinsi"),
            ("Ketimpangan (Gini)", fmt(r.gini, 3), status_dari(r.gini, [(0.35, "Waspada"), (gini, "Perhatian")]),
             f"provinsi {fmt(gini, 3)}; waspada ≥ 0,350"),
            ("Laju penurunan P0", f"{fmt(r.laju_p0)} poin/th",
             "Aman" if r.p0 < TARGET_NASIONAL else status_dari(r.laju_p0, [(laju / 2, "Waspada"), (laju, "Perhatian")]),
             f"provinsi {fmt(laju)} poin/th sejak 2021; waspada bila kurang dari separuhnya"),
            ("Daya tanggung UMK", f"{fmt(r.cakupan_upah)} jiwa",
             status_dari(-r.cakupan_upah, [(-4.0, "Waspada"), (-4.6, "Perhatian")]),
             "UMK ÷ garis kemiskinan; waspada ≤ 4,0, perhatian ≤ 4,6"),
        ):
            out.append(dict(Wilayah=w, Indikator=ind, Nilai=val, Status=st, Ambang=ket, _r=STATUS.index(st), _p=-r.p0))
    return pd.DataFrame(out).sort_values(["_r", "_p"], kind="stable").drop(columns=["_r", "_p"])


# ---------------------------------------------------- narasi otomatis
def fmt(x: float, d: int = 2) -> str:
    """Angka gaya Indonesia: 1234.5 -> 1.234,50 (minus tipografis)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def arah(d: float, desimal: int = 2) -> str:
    return "tidak berubah" if round(d, desimal) == 0 else f"{'naik' if d > 0 else 'turun'} {fmt(abs(d), desimal)} poin"


def narasi(df: pd.DataFrame, t: pd.DataFrame) -> list[tuple[str, str]]:
    """Daftar (judul, isi) temuan. Kalimat bersyarat: hanya muncul bila datanya memang begitu."""
    ins = []
    p, n = seri(df, "p0", PROV), seri(df, "p0", NAS)
    a, lalu = p.iloc[-1], p.iloc[-3]
    ins.append(("Kemiskinan", f"**{fmt(a.nilai)}%** penduduk Jambi miskin pada {label_periode(a.periode)}, "
                f"{arah(a.nilai - lalu.nilai)} dari {label_periode(lalu.periode)} dan "
                f"{fmt(abs(n.nilai.iloc[-1] - a.nilai))} poin di {'bawah' if a.nilai < n.nilai.iloc[-1] else 'atas'} "
                f"angka nasional ({fmt(n.nilai.iloc[-1])}%)."))
    ko, de = seri(df, "p0_kota", PROV).iloc[-1], seri(df, "p0_desa", PROV).iloc[-1]
    nko, nde = seri(df, "p0_kota", NAS).iloc[-1], seri(df, "p0_desa", NAS).iloc[-1]
    if ko.nilai > de.nilai and nko.nilai < nde.nilai:
        ins.append(("Kemiskinan perkotaan", f"Di Jambi kemiskinan **perkotaan ({fmt(ko.nilai)}%) lebih tinggi** daripada "
                    f"perdesaan ({fmt(de.nilai)}%), kebalikan dari pola nasional ({fmt(nko.nilai)}% vs {fmt(nde.nilai)}%). "
                    f"Program yang hanya menyasar desa akan melewatkan kantong ini."))
    dua = t.pdrb_kapita.nlargest(2).index
    if set(dua) == set(t.p0.nlargest(2).index):
        ins.append(("Paradoks sumber daya", f"{dua[0]} dan {dua[1]} punya PDRB per kapita **tertinggi** "
                    f"(Rp{fmt(t.pdrb_kapita[dua[0]], 0)} dan Rp{fmt(t.pdrb_kapita[dua[1]], 0)} juta) sekaligus kemiskinan "
                    f"**tertinggi** ({fmt(t.p0[dua[0]])}% dan {fmt(t.p0[dua[1]])}%). Indikasi nilai tambah besar di "
                    f"pesisir belum banyak dinikmati rumah tangganya."))
    top, low = t.p0.idxmax(), t.p0.idxmin()
    ins.append(("Kesenjangan wilayah", f"Kemiskinan {top} ({fmt(t.p0[top])}%) **{fmt(t.p0[top] / t.p0[low], 1)}× lipat** "
                f"{low} ({fmt(t.p0[low])}%)."))
    pk, tp = seri(df, "ntp", PROV, "Tanaman Perkebunan Rakyat").iloc[-1], seri(df, "ntp", PROV, "Tanaman Pangan").iloc[-1]
    ins.append(("Petani terbelah", f"Nilai tukar petani perkebunan **{fmt(pk.nilai, 1)}**, petani pangan hanya "
                f"**{fmt(tp.nilai, 1)}** ({label_periode(pk.periode)}). Kabar baik harga kebun tidak dirasakan "
                f"semua petani."))
    s = seri(df, "pdrb_sektor", PROV)
    s = s[s.periode == s.periode.iloc[-1]].set_index("rincian").nilai
    ab = s[[i for i in s.index if i[:2] in ("A.", "B.")]].sum()
    ins.append(("Ketergantungan komoditas", f"Pertanian dan pertambangan menyumbang **{fmt(ab, 1)}%** PDRB Jambi. "
                f"Uji dampak bila harganya jatuh di halaman Simulasi."))
    k = t.tpt.idxmax()
    if k == t.ipm.idxmax():
        ins.append(("Pengangguran terdidik", f"{k} punya IPM tertinggi ({fmt(t.ipm[k])}) sekaligus pengangguran tertinggi "
                    f"(**{fmt(t.tpt[k])}%**). Perlu jembatan dari sekolah ke dunia kerja."))
    pp = periode_ke_waktu(periode_terbaru(df, "p0"))
    th = {w: tahun_capai(t.p0[w], t.laju_p0[w], TARGET_NASIONAL, pp) for w in t.index if t.p0[w] > TARGET_NASIONAL}
    lama = max(th, key=lambda w: th[w] or 9999)
    ins.append(("Proyeksi", f"Dengan laju 2021–2026, {lama} ({fmt(t.p0[lama])}%, {fmt(t.laju_p0[lama])} poin/tahun) baru mencapai "
                f"5% sekitar **{int(th[lama]) if th[lama] else 'tidak tercapai'}**, padahal sasaran nasional RPJMN adalah 2029."))
    c = t.cakupan_upah
    if c.idxmin() == t.umk.idxmax():
        ins.append(("Upah vs biaya hidup", f"UMK {c.idxmin()} tertinggi, tetapi hanya **{fmt(c.min())}×** garis kemiskinannya "
                    f"sendiri, terendah di Jambi. {c.idxmax()} justru {fmt(c.max())}×."))
    return ins


def kekuatan_kelemahan(t: pd.DataFrame, w: str, baik_naik: dict[str, bool]) -> tuple[list[str], list[str]]:
    """Kode indikator dengan peringkat 1-3 dan 9-11 (1 = terbaik) untuk satu wilayah."""
    r = {k: int(t[k].rank(ascending=not naik, method="min")[w]) for k, naik in baik_naik.items()}
    n = len(t)
    return ([k for k in sorted(r, key=r.get) if r[k] <= 3], [k for k in sorted(r, key=r.get, reverse=True) if r[k] >= n - 2])
