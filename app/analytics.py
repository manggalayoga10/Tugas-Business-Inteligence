"""Lapisan analitik dashboard: pemuatan data, proyeksi, indeks komposit,
sistem peringatan dini, dan narasi otomatis. Dipisah dari UI agar bisa diuji."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

KABKOTA = ["Kulon Progo", "Bantul", "Gunungkidul", "Sleman", "Kota Yogyakarta"]
# Warna mengikuti entitas (bukan peringkat) dan tidak berubah di semua grafik.
WARNA = {
    "Kulon Progo": "#257de0",
    "Bantul": "#f47230",
    "Gunungkidul": "#00b894",
    "Sleman": "#f2a600",
    "Kota Yogyakarta": "#ee7fac",
    "DIY": "#191919",
    "Indonesia": "#9c9c9c",
}
STATUS = {"Kritis": "#dc3c3d", "Waspada": "#f18a59", "Perhatian": "#fbb315", "Aman": "#0aac23"}
IKON = {"Kritis": "🔴", "Waspada": "🟠", "Perhatian": "🟡", "Aman": "🟢"}


# ------------------------------------------------------------------ data
def muat() -> pd.DataFrame:
    df = pd.read_csv(DATA / "indikator_diy.csv")
    src = pd.read_csv(DATA / "sumber.csv")
    meta = pd.read_csv(DATA / "meta_indikator.csv")
    df = df.merge(src, left_on="sumber", right_on="kode_sumber", how="left")
    df = df.merge(meta, on="kode", how="left")
    df["waktu"] = df["periode"].map(periode_ke_waktu)
    return df


def geojson() -> dict:
    return json.loads((DATA / "geo" / "diy_kabkota.geojson").read_text())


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


def label_periode(p: str) -> str:
    bulan = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr", "05": "Mei", "06": "Jun",
             "07": "Jul", "08": "Agu", "09": "Sep", "10": "Okt", "11": "Nov", "12": "Des"}
    p = str(p)
    if "-Q" in p:
        y, q = p.split("-Q")
        return f"Tw{q} {y}"
    if "-" in p:
        y, m = p.split("-")
        return f"{bulan.get(m, m)} {y}"
    return p


def seri(df: pd.DataFrame, kode: str, wilayah: str | list[str] | None = None) -> pd.DataFrame:
    s = df[df.kode == kode]
    if wilayah is not None:
        s = s[s.wilayah.isin([wilayah] if isinstance(wilayah, str) else wilayah)]
    return s.sort_values("waktu")


def terakhir(df: pd.DataFrame, kode: str, wilayah: str) -> pd.Series | None:
    s = seri(df, kode, wilayah)
    return None if s.empty else s.iloc[-1]


def sebelumnya(df: pd.DataFrame, kode: str, wilayah: str) -> pd.Series | None:
    s = seri(df, kode, wilayah)
    return None if len(s) < 2 else s.iloc[-2]


def nilai_kab(df: pd.DataFrame, kode: str, periode: str | None = None) -> pd.Series:
    """Nilai per kab/kota pada periode tertentu (default: periode terbaru yang lengkap)."""
    s = df[(df.kode == kode) & df.wilayah.isin(KABKOTA)]
    if periode is None:
        lengkap = s.groupby("periode").wilayah.nunique()
        lengkap = lengkap[lengkap == len(KABKOTA)]
        periode = max(lengkap.index, key=periode_ke_waktu)
    return s[s.periode == periode].set_index("wilayah").nilai.reindex(KABKOTA)


# ------------------------------------------------------------- proyeksi
def proyeksi_linear(waktu: np.ndarray, nilai: np.ndarray, sampai: float, langkah: float = 0.5,
                    z: float = 1.2816) -> pd.DataFrame:
    """Tren linear OLS + interval prediksi 80% (z=1.2816). Sederhana & dapat dijelaskan."""
    x, y = np.asarray(waktu, float), np.asarray(nilai, float)
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    resid = y - (a + b * x)
    s = np.sqrt((resid ** 2).sum() / max(n - 2, 1))
    xbar, sxx = x.mean(), ((x - x.mean()) ** 2).sum()
    xs = np.arange(x.max() + langkah, sampai + 1e-9, langkah)
    yhat = a + b * xs
    se = s * np.sqrt(1 + 1 / n + (xs - xbar) ** 2 / sxx)
    return pd.DataFrame({"waktu": xs, "prediksi": yhat, "bawah": yhat - z * se, "atas": yhat + z * se,
                         "slope": b})


def tahun_capai(nilai_awal: float, laju_per_tahun: float, target: float, tahun_awal: float) -> float | None:
    """Tahun ketika nilai turun ke target bila laju penurunan konstan (pp/tahun, negatif = turun)."""
    if nilai_awal <= target:
        return tahun_awal
    if laju_per_tahun >= 0:
        return None
    return tahun_awal + (target - nilai_awal) / laju_per_tahun


def laju_kab(df: pd.DataFrame, kode: str = "p0", awal: str = "2021-03", akhir: str = "2025-03") -> pd.Series:
    a, b = nilai_kab(df, kode, awal), nilai_kab(df, kode, akhir)
    th = periode_ke_waktu(akhir) - periode_ke_waktu(awal)
    return (b - a) / th


# -------------------------------------------------------- indeks komposit
KOMPONEN_IKW = {
    "Kemiskinan (P0)": ("p0", +1),
    "Pengangguran (TPT)": ("tpt", +1),
    "Defisit IPM": ("ipm", -1),
    "Daya tanggung upah rendah": ("cakupan_upah", -1),
    "Penurunan kemiskinan lambat": ("laju_p0", +1),
}


def tabel_kab(df: pd.DataFrame) -> pd.DataFrame:
    """Satu baris per kab/kota berisi indikator terkini yang dipakai indeks & peta."""
    gk = terakhir(df, "gk", "DIY")
    t = pd.DataFrame(index=KABKOTA)
    t["p0"] = nilai_kab(df, "p0")
    t["tpt"] = nilai_kab(df, "tpt")
    t["ipm"] = nilai_kab(df, "ipm", "2025")
    t["umk"] = nilai_kab(df, "umk", "2026")
    t["cakupan_upah"] = t["umk"] / (gk.nilai * 1000)
    t["laju_p0"] = laju_kab(df)
    t["penduduk"] = nilai_kab(df, "penduduk", "2025")
    inv = nilai_kab(df, "investasi", "2025")
    t["investasi_kapita"] = inv * 1e9 / t["penduduk"] / 1e6  # juta Rp per jiwa
    t["hotel"] = nilai_kab(df, "hotel", "2025")
    t["hotel_per_100rb"] = t["hotel"] / t["penduduk"] * 1e5
    t["miskin_jiwa"] = t["p0"] / 100 * t["penduduk"]
    return t


def indeks_kerentanan(t: pd.DataFrame, bobot: dict[str, float]) -> pd.DataFrame:
    """Min-max (0 = paling baik, 100 = paling rentan) lalu rata-rata tertimbang."""
    skor = pd.DataFrame(index=t.index)
    for nama, (kol, arah) in KOMPONEN_IKW.items():
        x = t[kol] * arah
        rng = x.max() - x.min()
        skor[nama] = 0.0 if rng == 0 else (x - x.min()) / rng * 100
    w = pd.Series(bobot, dtype=float)
    w = w / w.sum() if w.sum() > 0 else w
    skor["IKW"] = (skor[list(w.index)] * w).sum(axis=1)
    return skor.sort_values("IKW", ascending=False)


# ---------------------------------------------------- peringatan dini
def status_dari(nilai: float, ambang: list[tuple[float, str]]) -> str:
    for batas, st in ambang:
        if nilai >= batas:
            return st
    return "Aman"


def peringatan_dini(df: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    p0_diy = seri(df, "p0", "DIY").set_index("periode").nilai.get("2025-03")
    tpt_diy = seri(df, "tpt", "DIY").set_index("periode").nilai.get("2025-08")
    out = []
    for w, r in t.iterrows():
        sinyal = []
        st_p0 = status_dari(r.p0, [(p0_diy + 3, "Kritis"), (p0_diy, "Waspada"), (10, "Perhatian")])
        sinyal.append(("Kemiskinan", f"{r.p0:.2f}%", st_p0, f"DIY Mar 2025 {p0_diy:.2f}%; target <10%"))
        st_tpt = status_dari(r.tpt, [(tpt_diy * 1.5, "Waspada"), (tpt_diy, "Perhatian")])
        sinyal.append(("Pengangguran", f"{r.tpt:.2f}%", st_tpt, f"DIY {tpt_diy:.2f}%"))
        st_up = status_dari(-r.cakupan_upah, [(-3.75, "Waspada"), (-4.0, "Perhatian")])
        sinyal.append(("Daya tanggung UMK", f"{r.cakupan_upah:.2f} jiwa", st_up,
                       "UMK ÷ garis kemiskinan per kapita"))
        st_laju = "Aman" if r.p0 < 10 else status_dari(r.laju_p0, [(-0.5, "Waspada"), (-0.8, "Perhatian")])
        sinyal.append(("Laju penurunan P0", f"{r.laju_p0:+.2f} pp/th", st_laju, "2021→2025"))
        for ind, val, st, ket in sinyal:
            out.append(dict(Wilayah=w, Indikator=ind, Nilai=val, Status=f"{IKON[st]} {st}", Pembanding=ket,
                            _rank=list(STATUS).index(st)))
    return pd.DataFrame(out).sort_values(["_rank", "Wilayah"]).drop(columns="_rank")


# ---------------------------------------------------- narasi otomatis
def fmt(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def narasi(df: pd.DataFrame, t: pd.DataFrame) -> list[str]:
    ins = []
    p = seri(df, "p0", "DIY")
    a, b = p.iloc[-1], p.iloc[-2]
    ins.append(
        f"**Kemiskinan DIY {label_periode(a.periode)} {fmt(a.nilai)}%**, turun {fmt(b.nilai - a.nilai)} poin dari "
        f"{label_periode(b.periode)}. "
        + ("Target **satu digit** sudah tercapai." if a.nilai < 10 else "Target satu digit belum tercapai.")
    )
    nas = terakhir(df, "p0", "Indonesia")
    p_sama = seri(df, "p0", "DIY")
    p_sama = p_sama[p_sama.periode == nas.periode]
    if not p_sama.empty:
        ins.append(f"Pada {label_periode(nas.periode)} kemiskinan DIY ({fmt(p_sama.iloc[0].nilai)}%) masih "
                   f"{fmt(p_sama.iloc[0].nilai - nas.nilai)} poin di atas nasional ({fmt(nas.nilai)}%).")
    g = seri(df, "gini", "DIY")
    gn = seri(df, "gini", "Indonesia")
    gm = g.merge(gn, on="periode", suffixes=("_d", "_n"))
    if not gm.empty:
        r = gm.iloc[-1]
        ins.append(f"**Paradoks ketimpangan:** Gini DIY {label_periode(r.periode)} {fmt(r.nilai_d, 3)} vs nasional "
                   f"{fmt(r.nilai_n, 3)}. IPM DIY termasuk tertinggi nasional tetapi distribusi pengeluarannya "
                   f"lebih timpang. Pertumbuhan belum sepenuhnya inklusif.")
    top = t.p0.idxmax()
    low = t.p0.idxmin()
    ins.append(f"**Kesenjangan wilayah:** kemiskinan {top} ({fmt(t.p0[top])}%) {fmt(t.p0[top] / t.p0[low], 1)}× "
               f"lipat {low} ({fmt(t.p0[low])}%).")
    corr = t[["p0", "tpt"]].corr().iloc[0, 1]
    if corr < -0.5:
        ins.append(f"**Miskin bekerja (working poor):** korelasi P0 vs TPT antar-kab/kota {fmt(corr)}. Wilayah termiskin "
                   f"justru TPT-nya terendah ({t.tpt.idxmin()} {fmt(t.tpt.min())}%). Masalahnya produktivitas "
                   f"dan upah, bukan sekadar lapangan kerja.")
    k = t.tpt.idxmax()
    ins.append(f"**Pengangguran terdidik perkotaan:** {k} memiliki IPM tertinggi ({fmt(t.ipm[k])}) sekaligus TPT "
               f"tertinggi ({fmt(t.tpt[k])}%).")
    th = {w: tahun_capai(t.p0[w], t.laju_p0[w], 10, 2025.17) for w in t.index if t.p0[w] >= 10}
    if th:
        lam = max(th, key=lambda w: th[w] or 9999)
        ins.append(f"**Proyeksi:** dengan laju 2021–2025 ({fmt(t.laju_p0[lam])} pp/tahun), {lam} "
                   f"({fmt(t.p0[lam])}% pada Mar 2025) baru menembus <10% sekitar "
                   f"**{int(np.ceil(th[lam])) if th[lam] else 'tidak tercapai'}**. Wilayah lain: "
                   + ", ".join(f"{w} ±{int(np.ceil(v))}" for w, v in th.items() if w != lam and v) + ".")
    c = t.cakupan_upah
    ins.append(f"**Upah vs garis kemiskinan:** UMK 2026 {c.idxmin()} hanya setara {fmt(c.min())} kali garis "
               f"kemiskinan per kapita. Satu pekerja UMK menanggung ±{fmt(c.min(), 1)} jiwa di batas miskin.")
    wn = seri(df, "wisnus", "DIY")
    if not wn.empty:
        pk, lw = wn.loc[wn.nilai.idxmax()], wn.loc[wn.nilai.idxmin()]
        ins.append(f"**Musiman pariwisata:** tamu domestik puncak {label_periode(pk.periode)} "
                   f"({fmt(pk.nilai / 1e3, 0)} rb), terendah {label_periode(lw.periode)} ({fmt(lw.nilai / 1e3, 0)} rb). "
                   f"Rasio puncak/lembah {fmt(pk.nilai / lw.nilai, 1)}×, risiko pendapatan pelaku wisata.")
    return ins
