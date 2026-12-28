"""Dashboard Jambi Inklusif: pembangunan Provinsi Jambi dari data BPS.

Jalankan dari akar repo:  streamlit run jambi/app/app.py
"""
from __future__ import annotations

import html
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import analytics as A  # noqa: E402
import ornamen as O  # noqa: E402
import ui as UI  # noqa: E402

st.set_page_config(page_title="Jambi Inklusif · Dashboard Wilayah Provinsi Jambi", page_icon=":material/water:",
                   layout="wide", initial_sidebar_state="auto")
st.markdown(UI.CSS, unsafe_allow_html=True)
st.markdown(UI.CSS_LINTASAN, unsafe_allow_html=True)
# Animasi pembuka: sekali per sesi; ?intro=0 untuk melewati (dipakai halaman depan Vercel).
if "sambut" not in st.session_state:
    st.session_state.sambut = True
    if st.query_params.get("intro") != "0" or st.session_state.pop("ulang", False):
        st.markdown(O.INTRO, unsafe_allow_html=True)

INK, INK2, GRID = UI.TEKS, UI.REDUP, "rgba(42,26,29,0.08)"
FONT = dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=INK, size=12.5)
PROV, NAS = A.PROV, A.NAS
WARNA_SERI = {PROV: UI.MARUN, NAS: "#8d8285", "Perkotaan": UI.WARNA_PILIH[0], "Perdesaan": UI.WARNA_PILIH[1]}
POLOS = {"displayModeBar": False}


# ------------------------------------------------------------------ pembantu grafik
def n(x: float, d: int = 2) -> str:
    return A.fmt(x, d)


def bungkus(teks: str, lebar: int = 36) -> str:
    """Pecah judul grafik panjang menjadi dua baris agar tidak terpotong di kartu sempit."""
    if len(teks) <= lebar + 6:
        return teks
    i = teks.rfind(" ", 0, lebar)
    return teks[:i] + "<br>" + teks[i + 1:]


def gaya(fig: go.Figure, judul: str = "", tinggi: int = 360, legend: bool = True, hover: str = "closest") -> go.Figure:
    judul = bungkus(judul)
    atas = 14 if not judul else 82 if "<br>" in judul else 60
    fig.update_layout(
        height=tinggi + (22 if "<br>" in judul else 0), margin=dict(l=18, r=22, t=atas, b=16), font=FONT, separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode=hover,
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=UI.GARIS, font=dict(color=INK, family="Outfit, sans-serif", size=13)),
        showlegend=legend, legend=dict(orientation="h", y=-0.16, x=0, font=dict(color=INK2, size=12)),
        title=dict(text=judul, font=dict(size=15.5, color=INK, family="Plus Jakarta Sans, sans-serif", weight=700), x=0.03,
                   xanchor="left", y=1, yref="container", yanchor="top", pad=dict(t=18)))
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=UI.GARIS, tickfont=dict(color=INK2),
                     title_font=dict(color=INK2), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK2), automargin=True)
    fig.update_traces(selector=dict(type="bar"), marker_cornerradius=4)
    return fig


def legenda_bawah(fig: go.Figure) -> go.Figure:
    """Turunkan legenda bila sumbu x punya judul, supaya keduanya tidak bertumpuk."""
    return fig.update_layout(legend_y=-0.26)


def tampil(tempat, fig: go.Figure) -> None:
    tempat.plotly_chart(fig, width="stretch", config=POLOS)


def garis(s: pd.DataFrame, nama: str, warna: str, suf: str = "", putus: bool = False, titik: bool = True) -> go.Scatter:
    return go.Scatter(x=s.waktu, y=s.nilai, name=nama, mode="lines+markers" if titik else "lines",
                      line=dict(color=warna, width=2.2, dash="dash" if putus else "solid"),
                      marker=dict(size=8, line=dict(color="#fff", width=2)), customdata=s.periode.map(A.label_periode),
                      hovertemplate="%{customdata}: <b>%{y:,.2f}" + suf + "</b><extra>" + nama + "</extra>")


def sumbu_tahun(fig: go.Figure, a: int, b: int) -> go.Figure:
    th = list(range(a, b + 1, 1 if b - a <= 8 else 2))
    fig.update_xaxes(tickvals=th, ticktext=[str(y) for y in th], range=[a - 0.3, b + 0.95])
    return fig


def garis_sorot(kode: str, sorot: dict[str, str], suf: str = "") -> go.Figure:
    """Semua kab/kota abu-abu tipis, wilayah terpilih berwarna dan berlabel di ujung garis."""
    fig = go.Figure()
    for w in A.KABKOTA:
        if w not in sorot:
            s = A.seri(df, kode, w)
            fig.add_trace(go.Scatter(x=s.waktu, y=s.nilai, mode="lines", line=dict(color=UI.ABU, width=1.3), name=w,
                                     showlegend=False, customdata=s.periode.map(A.label_periode),
                                     hovertemplate="%{customdata}: %{y:,.2f}" + suf + "<extra>" + w + "</extra>"))
    for w, c in sorot.items():
        fig.add_trace(garis(A.seri(df, kode, w), w, c, suf))
    fig.add_trace(garis(A.seri(df, kode, PROV)[lambda s: s.periode.isin(A.periode_lengkap(df, kode))], PROV, INK, suf,
                        putus=True, titik=False))
    return fig


def batang_wilayah(v: pd.Series, suf: str, d: int, acuan: float | None = None) -> go.Figure:
    """Batang horizontal terurut, warna mengikuti zona geografis (warna tetap, bukan peringkat)."""
    v = v.sort_values()
    fig = go.Figure()
    for z, c in UI.WARNA_ZONA.items():
        x = v[[w for w in v.index if A.ZONA_DARI[w] == z]]
        fig.add_trace(go.Bar(x=x.values, y=x.index, orientation="h", name=z, marker_color=c, width=.78,
                             text=[n(q, d) + suf for q in x.values], cliponaxis=False, constraintext="none", textangle=0,
                             textposition=["inside" if q > v.max() * .3 else "outside" for q in x.values],
                             insidetextfont=dict(color=INK if z.startswith("Timur") else "#fff", size=12.5),
                             hovertemplate="%{y}: <b>%{text}</b><extra></extra>"))
    fig.update_yaxes(categoryorder="array", categoryarray=list(v.index), showgrid=False)
    fig.update_xaxes(visible=False, range=[min(0, v.min() * 1.25), v.max() * 1.05])
    if acuan is not None:
        fig.add_vline(x=acuan, line=dict(color=INK, dash="dot", width=1.4))
    return fig


def peta(v: pd.Series, suf: str, d: int, lo: float, hi: float) -> go.Figure:
    """Choropleth dari poligon GeoJSON yang digambar langsung (tanpa basemap daring)."""
    fig = go.Figure()
    luar = {"Kota Jambi": (78, 104), "Sungai Penuh": (-34, -92)}  # wilayah kecil: label di luar dengan penunjuk
    pusat = {"Batang Hari": (103.02, -1.78), "Bungo": (101.93, -1.6), "Kerinci": (101.41, -1.88), "Merangin": (102.05, -2.2),
             "Muaro Jambi": (103.93, -1.57), "Sarolangun": (102.8, -2.14), "Tanjab Barat": (103.08, -1.08),
             "Tanjab Timur": (103.98, -1.16), "Tebo": (102.32, -1.3)}
    for f in sorted(geo["features"], key=lambda f: f["id"] in luar):  # wilayah kecil digambar terakhir agar tidak tertutup
        w, g = f["id"], f["geometry"]
        i = 0 if hi == lo else int(np.clip(round((v[w] - lo) / (hi - lo) * (len(UI.RAMP) - 1)), 0, len(UI.RAMP) - 1))
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            r = np.array(poly[0])
            fig.add_trace(go.Scatter(x=r[:, 0], y=r[:, 1], fill="toself", mode="lines", fillcolor=UI.RAMP[i],
                                     line=dict(color="#fff", width=1.8), showlegend=False, hoveron="fills", name=w,
                                     text=f"<b>{w}</b>: {n(v[w], d)}{suf}", hoverinfo="text"))
        r = np.array(max(polys, key=lambda p: len(p[0]))[0])
        cx, cy = r[:, 0].min() / 2 + r[:, 0].max() / 2, r[:, 1].min() / 2 + r[:, 1].max() / 2
        teks = f"<b>{w}</b><br>{n(v[w], d)}{suf}"
        if w in luar:
            fig.add_annotation(x=cx, y=cy, text=teks, showarrow=True, ax=luar[w][0], ay=luar[w][1], arrowcolor=INK, arrowwidth=1,
                               arrowhead=0, font=dict(color=INK, size=11.5), bgcolor="rgba(255,255,255,.96)", bordercolor=UI.GARIS, borderpad=4)
        else:
            fig.add_annotation(x=pusat[w][0], y=pusat[w][1], showarrow=False, text=teks,
                               font=dict(color="#fff" if i >= 2 else INK, size=11.5))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    return fig


def posisi_label(x: pd.Series, y: pd.Series, rx: list[float], ry: list[float], lebar: float, tinggi: float) -> dict[str, str]:
    """Pilih posisi label tiap titik agar tidak saling menimpa (perkiraan ukuran piksel bidang grafik)."""
    px, py = (x - rx[0]) / (rx[1] - rx[0]) * lebar, (ry[1] - y) / (ry[1] - ry[0]) * tinggi
    kotak = [(px[w] - 8, py[w] - 8, px[w] + 8, py[w] + 8) for w in x.index]
    hasil = {}
    for w in y.sort_values(ascending=False).index:
        lb, tb = len(w) * 6.2, 13
        opsi = {"top center": (px[w] - lb / 2, py[w] - 9 - tb), "bottom center": (px[w] - lb / 2, py[w] + 9),
                "middle right": (px[w] + 10, py[w] - tb / 2), "middle left": (px[w] - 10 - lb, py[w] - tb / 2)}

        def biaya(o: str) -> float:
            a, b = opsi[o]
            tabrak = sum(max(0, min(a + lb, k[2]) - max(a, k[0])) * max(0, min(b + tb, k[3]) - max(b, k[1])) for k in kotak)
            return tabrak + 40 * (max(0, -a) + max(0, a + lb - lebar) + max(0, -b) + max(0, b + tb - tinggi))
        hasil[w] = min(opsi, key=biaya)
        a, b = opsi[hasil[w]]
        kotak.append((a, b, a + lb, b + tb))
    return hasil


def sebar(x: pd.Series, y: pd.Series, xj: str, yj: str, ys: str = "", xa=None, ya=None, ukuran=(330, 240)) -> go.Figure:
    fig = go.Figure()
    if ya is not None:
        fig.add_hline(y=ya, line=dict(color=INK2, dash="dot", width=1))
    if xa is not None:
        fig.add_vline(x=xa, line=dict(color=INK2, dash="dot", width=1))
    px, py = (x.max() - x.min()) * .16, (y.max() - y.min()) * .16
    rx, ry = [x.min() - px, x.max() + px], [y.min() - py, y.max() + py]
    pos = posisi_label(x, y, rx, ry, *ukuran)
    for z, c in UI.WARNA_ZONA.items():
        w = A.ZONA[z]
        fig.add_trace(go.Scatter(x=x[w], y=y[w], mode="markers+text", name=z, text=w, customdata=w,
                                 textposition=[pos[i] for i in w], textfont=dict(size=11, color=INK2),
                                 marker=dict(size=13, color=c, line=dict(color="#fff", width=2)), cliponaxis=False,
                                 hovertemplate="<b>%{customdata}</b><br>" + xj + ": %{x:,.2f}<br>" + yj + ": %{y:,.2f}" + ys + "<extra></extra>"))
    fig.update_xaxes(title=dict(text=xj, standoff=6), range=rx)
    fig.update_yaxes(title=yj, range=ry, ticksuffix=ys)
    return fig


def catatan_sumber(*kode: str) -> None:
    s = df[df.kode.isin(kode)][["nama_sumber", "url", "jenis"]].drop_duplicates("nama_sumber")
    with st.expander(f"Sumber data halaman ini ({len(s)})"):
        st.markdown("\n".join(f"- [{r.nama_sumber}]({r.url})" + (" (bukan BPS)" if r.jenis == "non_bps" else "")
                              for r in s.itertuples()))


# ------------------------------------------------------------------ data
@st.cache_data
def _data():
    d = A.muat()
    return d, A.tabel_kab(d), A.geojson()


df, T, geo = _data()


def lp(kode: str) -> str:
    return A.label_periode(A.periode_terbaru(df, kode))


HALAMAN = [":material/home: Ringkasan", ":material/trending_down: Kemiskinan", ":material/map: Kesenjangan",
           ":material/radar: Kerentanan", ":material/badge: Profil Wilayah", ":material/payments: Ekonomi",
           ":material/eco: Komoditas", ":material/tune: Simulasi", ":material/description: Data"]
if st.session_state.get("nav") not in HALAMAN:
    st.session_state.nav = HALAMAN[0]

_wib = datetime.now(timezone(timedelta(hours=7)))
_tgl = (f"{['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'][_wib.weekday()]}, {_wib.day} "
        f"{A.BLN[_wib.month - 1]} {_wib.year}")
_primer = (df.jenis == "bps_primer").mean()
_bintang = max(1, min(5, round(_primer * 5)))


def keluar() -> None:
    """Kembali ke layar pembuka."""
    for k in ("sambut", "nav"):
        st.session_state.pop(k, None)
    st.session_state.ulang = True  # putar lagi walau halaman dibuka dengan ?intro=0


with st.sidebar:
    st.markdown(f"""<div class='brand'><div class='logo'>{O.LOGO}</div><div><b>JAMBI INKLUSIF</b>
      <span>SEPUCUK JAMBI</span></div></div><div class='sb-garis'></div>
      <div class='profil'><div class='av'>{O.AVATAR}</div><div><b>Analis Wilayah</b>
      <div class='bintang' title='Porsi angka yang berasal langsung dari tabel BPS'>{"★" * _bintang}<i>{"★" * (5 - _bintang)}</i></div>
      <small>{n(_primer * 100, 1)}% angka dari BPS</small></div></div><div class='sb-garis'></div>""", unsafe_allow_html=True)
    hal = HALAMAN.index(st.radio("Navigasi", HALAMAN, key="nav", label_visibility="collapsed"))
    st.button("keluar", key="keluar", icon=":material/arrow_forward:", on_click=keluar)
    st.markdown("<div class='sb-catatan'>Proyek tugas mata kuliah Business Intelligence. Bukan produk resmi Pemprov Jambi.</div>",
                unsafe_allow_html=True)


def kepala(judul_: str, sub: str) -> None:
    st.markdown(UI.kepala(judul_, sub, _tgl), unsafe_allow_html=True)


def md(teks: str) -> None:
    st.markdown(teks, unsafe_allow_html=True)


def delta(d: float, naik_baik: bool, desimal: int = 2, suf: str = "") -> str:
    if round(d, desimal) == 0:
        return UI.badge("tetap", "netral")
    return UI.badge(("▲ " if d > 0 else "▼ ") + n(abs(d), desimal) + suf, "baik" if (d > 0) == naik_baik else "buruk")


def tebal(x: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(x))


def pilih_sorot(kunci: str, bawaan: list[str]) -> dict[str, str]:
    """Pilih maks. 4 wilayah; warna menempel pada wilayah sehingga tidak berubah saat pilihan lain dihapus."""
    pilihan = st.multiselect("Sorot wilayah (maksimal 4)", A.KABKOTA, default=bawaan, max_selections=4, key=kunci)
    peta_w = {w: c for w, c in st.session_state.get(kunci + "_warna", {}).items() if w in pilihan}
    for w in pilihan:
        if w not in peta_w:
            peta_w[w] = next(c for c in UI.WARNA_PILIH if c not in peta_w.values())
    st.session_state[kunci + "_warna"] = peta_w
    return peta_w


# Indikator lintas halaman: kode -> (nama, satuan, desimal, naik = baik)
IND = {"p0": ("Kemiskinan", "%", 2, False), "tpt": ("Pengangguran", "%", 2, False), "ipm": ("IPM", "", 2, True),
       "gini": ("Gini ratio", "", 3, False), "cakupan_upah": ("Daya tanggung UMK", "×", 2, True),
       "pdrb_kapita": ("PDRB per kapita", " jt", 1, True), "pertumbuhan": ("Pertumbuhan ekonomi", "%", 2, True)}


# ============================================================ RINGKASAN
if hal == 0:
    jam = _wib.hour
    salam = "Selamat pagi" if 4 <= jam < 11 else "Selamat siang" if jam < 15 else "Selamat sore" if jam < 18 else "Selamat malam"
    md(UI.hero("Ringkasan Wilayah", f"{salam}. Potret 9 kabupaten dan 2 kota di Bumi "
               "Sepucuk Jambi Sembilan Lurah.", _tgl))
    sp = A.seri(df, "p0", PROV)
    p0, p0b = sp.iloc[-1], sp[sp.periode == f"{int(sp.periode.iloc[-1][:4]) - 1}{sp.periode.iloc[-1][4:]}"].iloc[0]
    nas = A.seri(df, "p0", NAS).iloc[-1]
    ipm, ipmb = A.seri(df, "ipm", PROV).iloc[-1], A.seri(df, "ipm", PROV).iloc[-2]
    agu = A.seri(df, "tpt", PROV)[lambda s: s.periode.str.endswith("-08")]
    tpt, tptb = agu.iloc[-1], agu.iloc[-2]
    sg = A.seri(df, "gini", PROV)
    gin, ginb = sg.iloc[-1], sg[sg.periode == f"{int(sg.periode.iloc[-1][:4]) - 1}{sg.periode.iloc[-1][4:]}"].iloc[0]

    kol = st.columns(4, gap="small")
    with kol[0], st.container(key="utama_p0", height="stretch"):
        md(UI.judul_kartu("Penduduk miskin", A.label_periode(p0.periode), "trending_down")
           + f"<div class='nilai'>{n(p0.nilai)}<small> %</small></div>" + delta(p0.nilai - p0b.nilai, False, suf=" poin")
           + f"<span class='ket'>&nbsp; vs {A.label_periode(p0b.periode)}</span>"
           + f"<div class='ket'><b>{n(A.nilai_prov(df, 'jml_miskin'), 1)} ribu jiwa</b>, nasional {n(nas.nilai)}%</div>")
    with kol[1], st.container(key="kartu_ipm", height="stretch"):
        md(UI.judul_kartu("Pembangunan manusia", f"IPM {ipm.periode}", "school") + f"<div class='nilai'>{n(ipm.nilai)}</div>"
           + delta(ipm.nilai - ipmb.nilai, True) + f"<span class='ket'>&nbsp; vs {ipmb.periode}</span>"
           + "<div class='ket'>Kategori <b>tinggi</b> (skala BPS 70–80)</div>")
    with kol[2], st.container(key="kartu_tpt", height="stretch"):
        nt = A.seri(df, "tpt", NAS)[lambda s: s.periode == tpt.periode].nilai.iloc[0]
        md(UI.judul_kartu("Pengangguran", f"TPT {A.label_periode(tpt.periode)}", "work")
           + f"<div class='nilai'>{n(tpt.nilai)}<small> %</small></div>" + delta(tpt.nilai - tptb.nilai, False, suf=" poin")
           + f"<span class='ket'>&nbsp; vs {A.label_periode(tptb.periode)}</span><div class='ket'>Nasional {n(nt)}%</div>")
    with kol[3], st.container(key="kartu_gini", height="stretch"):
        kat = "rendah" if gin.nilai < .3 else "sedang" if gin.nilai <= .5 else "tinggi"
        md(UI.judul_kartu("Ketimpangan", f"Gini ratio {A.label_periode(gin.periode)}", "balance")
           + f"<div class='nilai'>{n(gin.nilai, 3)}</div>" + delta(gin.nilai - ginb.nilai, False, 3)
           + f"<span class='ket'>&nbsp; vs {A.label_periode(ginb.periode)}</span><div class='ket'>Ketimpangan <b>{kat}</b> "
             f"(skala BPS 0,3–0,5)</div>")

    st.write("")
    c1, c2 = st.columns([2.05, 1], gap="small")
    with c1, st.container(key="lintasan", height="stretch"):
        x = sp[sp.waktu >= 2018]
        md(UI.lintasan(x.waktu.tolist(), x.nilai.tolist(), x.periode.map(A.label_periode).tolist()))
    with c2, st.container(key="kartu_pend", height="stretch"):
        tot = T.penduduk.sum()
        zona = {z: T.penduduk[w].sum() / tot * 100 for z, w in A.ZONA.items()}
        md(UI.judul_kartu("Jumlah penduduk", f"Proyeksi BPS {lp('penduduk')}", "groups")
           + f"<div class='nilai'>{n(tot / 1e6)}<small> juta jiwa</small></div><div class='pita'>"
           + "".join(f"<span style='width:{v:.2f}%;background:{UI.WARNA_ZONA[z]}'></span>" for z, v in zona.items())
           + "</div><div class='legenda'>"
           + "".join(f"<span><i style='background:{UI.WARNA_ZONA[z]}'></i>{z} <b>{n(v, 0)}%</b></span>" for z, v in zona.items()) + "</div>")

    st.write("")
    c1, c2 = st.columns([1.6, 1], gap="small")
    with c1, st.container(key="kartu_kab", height="stretch"):
        md(UI.judul_kartu("Perbandingan kabupaten/kota", "Pilih indikator untuk berganti tampilan", "leaderboard"))
        PIL = {IND[k][0]: k for k in ("p0", "tpt", "ipm", "gini", "pdrb_kapita", "cakupan_upah")}
        pil = st.segmented_control("Indikator", list(PIL), default="Kemiskinan", key="pil_kab", label_visibility="collapsed") or "Kemiskinan"
        k = PIL[pil]
        _, suf, d, naik = IND[k]
        prov = None if k == "cakupan_upah" else A.nilai_prov(df, k)
        buruk = T[k].idxmin() if naik else T[k].idxmax()
        per = "UMK 2026 ÷ garis kemiskinan Mar 2026" if k == "cakupan_upah" else lp(k)
        md(f"<div class='baris-ket'><span>{per}" + (f" · Provinsi Jambi <b>{n(prov, d)}{suf}</b> (garis titik)" if prov else "")
           + f"</span><span>Paling perlu perhatian: <b>{buruk}</b></span></div>")
        tampil(st, gaya(batang_wilayah(T[k], suf, d, prov), tinggi=440))
    with c2, st.container(key="kartu_ew", height="stretch"):
        ew = A.peringatan_dini(df, T)
        nk, nw = (ew.Status == "Kritis").sum(), (ew.Status == "Waspada").sum()
        md(UI.judul_kartu("Peringatan dini", f"{nk} kritis, {nw} waspada", "notifications") + "<div class='daftar'>" + "".join(
            f"<div class='it'><div class='av' style='background:{UI.WARNA_ZONA[A.ZONA_DARI[r.Wilayah]]}'>{A.SINGKAT[r.Wilayah]}</div>"
            f"<div class='tx'><b>{r.Wilayah}</b><span>{r.Indikator} {r.Nilai}</span></div>"
            f"<div class='st {r.Status.lower()}'>{r.Status}</div></div>" for r in ew.head(6).itertuples()) + "</div>")
        with st.popover("Semua sinyal dan ambangnya", width="stretch"):
            st.dataframe(ew[ew.Status != "Aman"], hide_index=True, width="stretch")

    st.write("")
    c1, c2, c3 = st.columns([1.25, 1, 1], gap="small")
    beban = pd.DataFrame({"miskin": T.jml_miskin / T.jml_miskin.sum() * 100, "pend": T.penduduk / T.penduduk.sum() * 100})
    beban = beban.sort_values("miskin")
    fig = go.Figure()
    for w, r in beban.iterrows():
        fig.add_trace(go.Scatter(x=[r.pend, r.miskin], y=[w, w], mode="lines", line=dict(color=UI.ABU, width=3), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=beban.pend, y=beban.index, mode="markers", name="Porsi penduduk", marker=dict(size=10, color="#8d8285"),
                             hovertemplate="%{y}: %{x:.1f}% penduduk<extra></extra>"))
    fig.add_trace(go.Scatter(x=beban.miskin, y=beban.index, mode="markers", name="Porsi penduduk miskin", marker=dict(size=11, color=UI.MARUN),
                             hovertemplate="%{y}: <b>%{x:.1f}%</b> penduduk miskin<extra></extra>"))
    fig.update_xaxes(ticksuffix="%")
    tampil(c1, gaya(fig, "Porsi warga dan warga miskin", 360))
    fig = go.Figure()
    for (kd, nm, akh), c in zip([("p0", "Kemiskinan", "-03"), ("tpt", "Pengangguran", "-08"), ("gini", "Gini", "-03")], UI.WARNA_PILIH):
        s = A.seri(df, kd, PROV)[lambda s: s.periode.str.endswith(akh) & (s.waktu >= 2019)]
        fig.add_trace(go.Scatter(x=s.waktu.astype(int), y=s.nilai / s.nilai.iloc[0] * 100, name=nm, mode="lines+markers",
                                 line=dict(color=c, width=2.2), marker=dict(size=7, line=dict(color="#fff", width=1.5)),
                                 hovertemplate="%{y:.1f}<extra>" + nm + "</extra>"))
    fig.add_hline(y=100, line=dict(color=INK2, width=1))
    fig.update_xaxes(tickvals=[2019, 2021, 2023, 2025])
    tampil(c2, gaya(fig, "Tren Jambi (2019 = 100)", 360, hover="x unified"))
    fig = go.Figure()
    for nm, c in {"Tanaman Perkebunan Rakyat": UI.HIJAU_SUNGAI, "Tanaman Pangan": UI.EMAS}.items():
        s = A.seri(df, "ntp", PROV, nm)[lambda s: s.waktu >= 2020]
        fig.add_trace(garis(s, nm.replace("Tanaman ", "").replace(" Rakyat", ""), c, titik=False))
    fig.add_hline(y=100, line=dict(color=INK2, width=1))
    fig.update_xaxes(tickvals=[2020, 2022, 2024, 2026])
    tampil(c3, gaya(fig, "Nilai tukar petani (100 = impas)", 360, hover="x unified"))

    md(UI.bagian("Temuan utama dari data"))
    tem = A.narasi(df, T)
    for i in range(0, len(tem), 3):
        for col, (j, isi) in zip(st.columns(3, gap="small"), tem[i:i + 3]):
            with col, st.container(height="stretch", key=f"temuan_{j}"):
                md(f"<div class='temuan'><span class='tg'>{j}</span><p>{tebal(isi)}</p></div>")
        st.write("")

    md(UI.bagian("Jejak budaya Jambi"))
    for col, j in zip(st.columns(4, gap="small"), O.KARTU_BUDAYA):
        with col:
            md(O.kartu_budaya(j))

# ================================================= KEMISKINAN & KETIMPANGAN
if hal == 1:
    kepala("Kemiskinan & Ketimpangan", "Tren, proyeksi menuju sasaran nasional 2029, dan perbedaan kota dengan desa.")
    a, b = st.columns(2, gap="small")
    hist = A.seri(df, "p0", PROV)
    fig = go.Figure()
    pr = A.proyeksi_linear(hist[hist.waktu >= 2021].waktu, hist[hist.waktu >= 2021].nilai, 2029.7)
    fig.add_trace(go.Scatter(x=np.r_[pr.waktu, pr.waktu[::-1]], y=np.r_[pr.atas, pr.bawah[::-1]], fill="toself", mode="lines",
                             fillcolor="rgba(200,150,46,.20)", line=dict(width=0), name="Interval prediksi 80%", hoverinfo="skip"))
    fig.add_trace(garis(hist[hist.waktu >= 2018], PROV, WARNA_SERI[PROV], "%"))
    fig.add_trace(garis(A.seri(df, "p0", NAS)[lambda s: s.waktu >= 2018], NAS, WARNA_SERI[NAS], "%", titik=False))
    fig.add_trace(go.Scatter(x=pr.waktu, y=pr.prediksi, name="Proyeksi tren", mode="lines", line=dict(color=UI.EMAS, width=2.2, dash="dot"),
                             hovertemplate="Proyeksi: <b>%{y:.2f}%</b><extra></extra>"))
    fig.add_hline(y=5, line=dict(color=INK2, width=1, dash="dash"), annotation_text="Sasaran nasional 2029: 5%",
                  annotation_position="bottom left", annotation_font_color=INK2)
    fig.update_yaxes(ticksuffix="%")
    with a:
        tampil(st, sumbu_tahun(gaya(fig, "Persentase penduduk miskin dan proyeksi", 390), 2018, 2029))
        st.caption(f"Tren linear Mar 2021 sampai {A.label_periode(hist.periode.iloc[-1])}: {n(pr.slope.iloc[0])} poin per tahun. "
                   f"Pada 2029 tren ini mengarah ke {n(pr.prediksi.iloc[-1], 1)}% (interval {n(pr.bawah.iloc[-1], 1)}–{n(pr.atas.iloc[-1], 1)}%), "
                   "sedangkan RPJMN menyasar 4,5–5% secara nasional. Ini ekstrapolasi tren, bukan target resmi.")
    with b:
        fig = go.Figure([garis(A.seri(df, "p0_kota", PROV)[lambda s: s.waktu >= 2018], "Perkotaan", WARNA_SERI["Perkotaan"], "%"),
                         garis(A.seri(df, "p0_desa", PROV)[lambda s: s.waktu >= 2018], "Perdesaan", WARNA_SERI["Perdesaan"], "%")])
        fig.update_yaxes(ticksuffix="%", rangemode="tozero")
        tampil(st, sumbu_tahun(gaya(fig, "Kota lebih miskin daripada desa", 390), 2018, 2026))
        nko, nde = A.seri(df, "p0_kota", NAS).iloc[-1], A.seri(df, "p0_desa", NAS).iloc[-1]
        st.caption(f"Pola Jambi terbalik dari nasional: di Indonesia perkotaan {n(nko.nilai)}% dan perdesaan {n(nde.nilai)}% "
                   f"({A.label_periode(nko.periode)}). BPS tidak merilis data September 2023.")
    md(UI.bagian("Perbandingan antar-kabupaten/kota"))
    sorot = pilih_sorot("sorot_p0", ["Tanjab Timur", "Sarolangun", "Kota Jambi"])
    st.caption("Garis abu-abu tipis adalah kabupaten/kota lain, garis putus-putus hitam adalah Provinsi Jambi.")
    a, b = st.columns(2, gap="small")
    tampil(a, sumbu_tahun(gaya(garis_sorot("p0", sorot, "%"), "Kemiskinan per kabupaten/kota (Maret)", 380), 2015, 2026))
    tampil(b, sumbu_tahun(gaya(garis_sorot("gini", sorot), "Gini ratio per kabupaten/kota (Maret)", 380), 2015, 2026))
    a, b = st.columns(2, gap="small")
    tampil(a, sumbu_tahun(gaya(garis_sorot("tpt", sorot, "%"), "Pengangguran terbuka (Agustus)", 380), 2015, 2025))
    with b:
        sm = df[(df.kode == "p0") & (df.periode == hist.periode.iloc[-1]) & ~df.wilayah.isin(A.KABKOTA)].set_index("wilayah").nilai.sort_values()
        fig = go.Figure(go.Bar(x=sm.values, y=sm.index, orientation="h", width=.66, text=[n(v) + "%" for v in sm.values], textposition="outside",
                               cliponaxis=False, marker_color=[UI.MARUN if w == PROV else "#8d8285" if w == NAS else UI.ABU for w in sm.index],
                               hovertemplate="%{y}: <b>%{text}</b><extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, sm.max() * 1.2])
        fig.update_yaxes(showgrid=False)
        tampil(st, gaya(fig, f"Posisi Jambi di Sumatera, {A.label_periode(hist.periode.iloc[-1])}", 380, legend=False))
    st.caption("Gini kab/kota berasal dari sampel Susenas yang lebih kecil, sehingga naik-turun setahun (misalnya 2023) tidak selalu berarti perubahan nyata.")
    a, b = st.columns(2, gap="small")
    fig = go.Figure([garis(A.seri(df, "gini", PROV)[lambda s: s.waktu >= 2018], PROV, WARNA_SERI[PROV]),
                     garis(A.seri(df, "gini", NAS)[lambda s: s.waktu >= 2018], NAS, WARNA_SERI[NAS])])
    tampil(a, sumbu_tahun(gaya(fig, "Gini ratio: Jambi dan nasional", 380), 2018, 2026))
    fig = sebar(T.p0, T.p1, "Kemiskinan (%)", "Kedalaman (P1)", ukuran=(320, 210))
    tampil(b, legenda_bawah(gaya(fig, f"Seberapa dalam kemiskinannya? ({lp('p1')})", 380)))
    st.caption("P1 mengukur jarak rata-rata pengeluaran penduduk miskin terhadap garis kemiskinan. Pada tingkat kemiskinan yang mirip, "
               "P1 lebih tinggi berarti butuh bantuan per orang yang lebih besar.")
    catatan_sumber("p0", "p0_kota", "gini", "tpt", "p1")

# ====================================================== KESENJANGAN WILAYAH
if hal == 2:
    kepala("Kesenjangan Wilayah", "Peta 11 kabupaten/kota lintas tahun, tipologi ekonomi, dan hubungan antar-indikator.")
    PETA = {"Kemiskinan (%)": ("p0", "%", 2), "Jumlah penduduk miskin (ribu jiwa)": ("jml_miskin", " rb", 1),
            "Indeks Pembangunan Manusia": ("ipm", "", 2), "Pengangguran terbuka (%)": ("tpt", "%", 2), "Gini ratio": ("gini", "", 3),
            "Garis kemiskinan (ribu Rp/kapita/bulan)": ("gk", " rb", 0), "PDRB per kapita (juta Rp)": ("pdrb_kapita", " jt", 1),
            "Pertumbuhan ekonomi (%)": ("pertumbuhan", "%", 2), "Rata-rata lama sekolah (tahun)": ("rls", " th", 2),
            "Umur harapan hidup (tahun)": ("uhh", " th", 2), "Daya tanggung UMK 2026 (jiwa)": ("cakupan_upah", "", 2)}
    k1, k2 = st.columns([1, 1.4], gap="medium")
    pilih = k1.selectbox("Indikator peta", list(PETA))
    kode, suf, d = PETA[pilih]
    if kode == "cakupan_upah":
        v, per, lo, hi = T[kode], "2026", T[kode].min(), T[kode].max()
        k2.caption("Indikator turunan ini hanya tersedia untuk 2026.")
    else:
        per_ = A.periode_lengkap(df, kode)
        per = k2.select_slider("Tahun", per_, value=per_[-1], format_func=A.label_periode, key=f"thn_{kode}")
        v = A.nilai_kab(df, kode, per)
        semua = df[(df.kode == kode) & df.periode.isin(per_) & df.wilayah.isin(A.KABKOTA)].nilai
        lo, hi = semua.min(), semua.max()
    a, b = st.columns([1.55, 1], gap="small")
    with a:
        tampil(st, gaya(peta(v, suf, d, lo, hi), f"{pilih}, {A.label_periode(per)}", 500, legend=False))
        st.caption("Warna makin tua berarti nilai makin tinggi. Skala warna tetap di semua tahun sehingga perubahan antar-tahun bisa dibandingkan. "
                   "Batas wilayah: BPS (2020) via HDX, CC BY 3.0 IGO, bersifat ilustratif.")
    tampil(b, gaya(batang_wilayah(v, suf, d, None if kode == "cakupan_upah" else A.nilai_prov(df, kode, per) if kode != "jml_miskin" else None),
                   "Peringkat wilayah", 500))
    md(UI.bagian("Tipologi Klassen dan ketimpangan antarwilayah"))
    a, b = st.columns([1.35, 1], gap="small")
    K, yp, gp = A.klassen(df)
    with a:
        fig = sebar(K.pdrb_kapita, K.pertumbuhan, "PDRB per kapita (juta Rp)", "Pertumbuhan rata-rata 3 tahun", "%", yp, gp, (400, 285))
        for x, y, t, xa, ya in ((1, 1, "Maju & tumbuh cepat", "right", "top"), (1, 0, "Maju tapi tertekan", "right", "bottom"),
                                (0, 1, "Berkembang cepat", "left", "top"), (0, 0, "Relatif tertinggal", "left", "bottom")):
            fig.add_annotation(xref="paper", yref="paper", x=x, y=y, text=f"<i>{t}</i>", showarrow=False, xanchor=xa, yanchor=ya,
                               font=dict(size=12, color=UI.MARUN))
        tampil(st, legenda_bawah(gaya(fig, "Siapa maju, siapa tertinggal", 430)))
        st.caption(f"Garis titik = rata-rata Provinsi Jambi (Rp{n(yp, 1)} juta; {n(gp)}%). Pertumbuhan 2023–2025.")
    with b:
        W = A.williamson(df)
        fig = go.Figure(go.Scatter(x=W.index, y=W.values, mode="lines+markers", line=dict(color=UI.MARUN, width=2.2),
                                   marker=dict(size=8, line=dict(color="#fff", width=2)), hovertemplate="%{x}: <b>%{y:.3f}</b><extra></extra>"))
        for i in (W.index[0], W.index[-1]):
            fig.add_annotation(x=i, y=W[i], text=f"<b>{n(W[i], 3)}</b>", showarrow=False, yshift=16)
        fig.update_yaxes(range=[W.min() - .04, W.max() + .04])
        fig.update_xaxes(tickvals=[2015, 2017, 2019, 2021, 2023, 2025])
        tampil(st, gaya(fig, "Indeks Williamson antar-wilayah", 430, legend=False))
        st.caption("Koefisien variasi PDRB per kapita (harga konstan) tertimbang penduduk. Makin kecil, makin merata. "
                   "Perbaikan sejak 2020 berhenti sekitar 2023.")
    md(UI.bagian("Hubungan antar-indikator"))
    a, b = st.columns(2, gap="small")
    r1, r2 = T[["pdrb_kapita", "p0"]].corr().iloc[0, 1], T[["ipm", "p0"]].corr().iloc[0, 1]
    tampil(a, legenda_bawah(gaya(sebar(T.pdrb_kapita, T.p0, "PDRB per kapita (juta Rp)", "Kemiskinan", "%"), f"Paradoks PDRB (r = {n(r1)})", 410)))
    tampil(b, legenda_bawah(gaya(sebar(T.ipm, T.p0, "IPM", "Kemiskinan", "%"), f"IPM dan kemiskinan (r = {n(r2)})", 410)))
    st.caption("Hanya 11 titik wilayah: korelasi bersifat deskriptif, bukan bukti sebab-akibat.")
    catatan_sumber("p0", "ipm", "tpt", "gini", "gk", "pdrb_kapita", "pdrb_adhk", "pertumbuhan", "penduduk", "umk")

# ======================================================== INDEKS KERENTANAN
if hal == 3:
    kepala("Indeks Kerentanan Wilayah", "Gabungkan lima dimensi dengan bobot pilihan Anda untuk menentukan prioritas.")
    md("**Indeks Kerentanan Wilayah (IKW)** merangkum lima dimensi menjadi skor 0–100. Makin tinggi, makin rentan dibanding wilayah "
       "Jambi lainnya. Geser bobotnya untuk menguji apakah urutan prioritas tetap sama.")
    cols = st.columns(len(A.KOMPONEN_IKW), gap="medium")
    bobot = {k: c.slider(k, 0, 5, 3 if k == "Kemiskinan (P0)" else 1, key=k) for k, c in zip(A.KOMPONEN_IKW, cols)}
    skor = A.indeks_kerentanan(T, bobot)
    if not sum(bobot.values()):
        st.warning("Semua bobot nol. Naikkan minimal satu bobot untuk menghitung indeks.")
    else:
        urut = skor.IKW.sort_values(ascending=False)
        a, b = st.columns([1, 1.35], gap="small")
        tampil(a, gaya(batang_wilayah(skor.IKW, "", 1), "Skor IKW (tertinggi = prioritas)", 470))
        m = skor.drop(columns="IKW").loc[urut.index[::-1]]
        fig = go.Figure(go.Heatmap(z=m.values, x=["Kemiskinan", "TPT", "Defisit<br>IPM", "Upah<br>rendah", "Penurunan<br>lambat"], y=m.index,
                                   zmin=0, zmax=100, colorscale=[[0, "#f9ece9"]] + [[(i + 1) / 7, c] for i, c in enumerate(UI.RAMP)],
                                   text=np.round(m.values), texttemplate="%{text:.0f}", xgap=2, ygap=2, showscale=False,
                                   customdata=np.array([list(m.columns)] * len(m)), hovertemplate="%{y} · %{customdata}: <b>%{z:.0f}</b><extra></extra>"))
        fig.update_xaxes(side="bottom", tickangle=0)
        tampil(b, gaya(fig, "Skor per dimensi (0 terbaik, 100 terburuk)", 470, legend=False))
        rng = np.random.default_rng(7)
        acak = pd.DataFrame([A.indeks_kerentanan(T, dict(zip(A.KOMPONEN_IKW, w))).IKW.rank(ascending=False) <= 3
                             for w in rng.dirichlet(np.ones(5), 500)]).mean().sort_values(ascending=False) * 100
        kuat = [f"**{w}** ({n(v, 0)}%)" for w, v in acak.head(4).items()]
        with st.container(key="kartu_uji"):
            md("**Uji ketahanan.** Dari 500 kombinasi bobot acak, wilayah yang paling sering masuk tiga besar adalah "
                + ", ".join(kuat) + ". Makin besar persentasenya, makin kecil pengaruh selera bobot.")
    st.caption("Metode: normalisasi min-max antar 11 wilayah lalu rata-rata tertimbang, mengikuti pendekatan indeks komposit OECD/JRC. "
               "Skornya relatif, jadi 0 bukan berarti tanpa masalah.")
    with st.expander("Data masukan indeks"):
        st.dataframe(T[["p0", "tpt", "ipm", "cakupan_upah", "laju_p0", "laju_relatif"]].round(2), width="stretch")
    catatan_sumber("p0", "tpt", "ipm", "umk", "gk")

# ============================================================ PROFIL WILAYAH
RAPOR = {"p0": ("Kemiskinan", "%", 2, False), "p1": ("Kedalaman (P1)", "", 2, False), "gini": ("Gini ratio", "", 3, False),
         "ipm": ("IPM", "", 2, True), "uhh": ("Harapan hidup (th)", "", 2, True), "hls": ("Harapan sekolah (th)", "", 2, True),
         "rls": ("Lama sekolah (th)", "", 2, True), "pengeluaran_pk": ("Pengeluaran riil (rb)", "", 0, True),
         "tpt": ("Pengangguran", "%", 2, False), "tpak": ("Partisipasi kerja", "%", 2, True),
         "pertumbuhan": ("Pertumbuhan ekonomi", "%", 2, True), "pdrb_kapita": ("PDRB per kapita", " jt", 1, True),
         "cakupan_upah": ("Daya tanggung UMK", "×", 2, True)}


def tabel_rapor(w: str) -> pd.DataFrame:
    out = []
    for k, (nama, suf, d, naik) in RAPOR.items():
        lalu = None
        if k != "cakupan_upah":
            per = A.periode_terbaru(df, k)
            l5 = f"{int(per[:4]) - 5}{per[4:]}"
            lalu = A.nilai_kab(df, k, l5)[w] if l5 in A.periode_lengkap(df, k) else None
        out.append(dict(kode=k, Indikator=nama, Periode="2026" if k == "cakupan_upah" else A.label_periode(per), Nilai=T[k][w],
                        Provinsi=None if k == "cakupan_upah" else A.nilai_prov(df, k),
                        Peringkat=int(T[k].rank(ascending=not naik, method="min")[w]),
                        Perubahan=None if lalu is None else T[k][w] - lalu, suf=suf, d=d, naik=naik))
    return pd.DataFrame(out)


def rapor_html(w: str) -> str:
    r = []
    for x in tabel_rapor(w).itertuples():
        kls = "atas" if x.Peringkat <= 3 else "bawah" if x.Peringkat >= 9 else ""
        prov = "–" if pd.isna(x.Provinsi) else n(x.Provinsi, x.d) + x.suf
        ub = "–" if pd.isna(x.Perubahan) else ("+" if x.Perubahan > 0 else "") + n(x.Perubahan, x.d)
        r.append(f"<tr><td>{x.Indikator}<small>{x.Periode}</small></td><td><b>{n(x.Nilai, x.d)}{x.suf}</b></td><td>{prov}</td>"
                 f"<td>{ub}</td><td><span class='pk {kls}'>{x.Peringkat}/11</span></td></tr>")
    return ("<table class='rapor'><thead><tr><th>Indikator</th><th>Nilai</th><th>Provinsi</th><th>5 tahun</th>"
            "<th>Peringkat</th></tr></thead><tbody>" + "".join(r) + "</tbody></table>")


if hal == 4:
    kepala("Profil Wilayah", "Rapor satu kabupaten/kota: posisi, kekuatan, kelemahan, dan pembandingnya.")
    k1, k2 = st.columns(2, gap="medium")
    w = k1.selectbox("Kabupaten/kota", A.KABKOTA, index=A.KABKOTA.index("Tanjab Timur"))
    lain = [x for x in A.KABKOTA if x != w]
    w2 = k2.selectbox("Bandingkan dengan", lain, index=lain.index("Kota Jambi") if "Kota Jambi" in lain else 0)
    naik = {k: v[3] for k, v in RAPOR.items()}
    kuat, lemah = A.kekuatan_kelemahan(T, w, naik)
    tipe = A.klassen(df)[0].tipe[w]
    ikw = A.indeks_kerentanan(T, {k: 3 if k == "Kemiskinan (P0)" else 1 for k in A.KOMPONEN_IKW}).IKW
    pp = A.periode_ke_waktu(A.periode_terbaru(df, "p0"))
    th = A.tahun_capai(T.p0[w], T.laju_p0[w], 5, pp)

    def daftar(ks: list[str]) -> str:
        return ", ".join(f"<b>{RAPOR[k][0]}</b>" for k in ks) if ks else "tidak ada indikator"

    kol = st.columns(4, gap="small")
    with kol[0], st.container(key="utama_profil", height="stretch"):
        md(UI.judul_kartu(w, f"{A.ZONA_DARI[w]}", "location_on") + f"<div class='nilai'>{n(T.penduduk[w] / 1000, 1)}<small> ribu jiwa</small></div>"
           f"<div class='ket'><b>{n(T.jml_miskin[w], 1)} ribu</b> di antaranya miskin</div>")
    with kol[1], st.container(key="kartu_ikw_p", height="stretch"):
        md(UI.judul_kartu("Kerentanan (IKW)", "bobot bawaan", "radar") + f"<div class='nilai'>{n(ikw[w], 1)}</div>"
           f"<div class='ket'>Paling rentan ke-<b>{int(ikw.rank(ascending=False)[w])}</b> dari 11</div>")
    with kol[2], st.container(key="kartu_tipe_p", height="stretch"):
        md(UI.judul_kartu("Tipologi Klassen", "PDRB per kapita × pertumbuhan", "category") + f"<div class='nilai' style='font-size:23px;letter-spacing:0;line-height:1.25'>{tipe}</div>")
    with kol[3], st.container(key="kartu_capai_p", height="stretch"):
        teks = "Sudah" if th == pp else str(int(th)) if th else "Tak tercapai"
        md(UI.judul_kartu("Kemiskinan 5%", "bila laju 2021–2026 berlanjut", "flag") + f"<div class='nilai'>{teks}</div>"
           f"<div class='ket'>Laju {n(T.laju_p0[w])} poin per tahun</div>")
    st.write("")
    a, b = st.columns([1.2, 1], gap="small")
    with a, st.container(key="kartu_rapor", height="stretch"):
        md(UI.judul_kartu(f"Rapor {w}", "Peringkat 1 selalu terbaik. Kolom 5 tahun = perubahan nilai.", "assignment") + rapor_html(w))
    with b:
        fig = go.Figure()
        ks = list(RAPOR)[::-1]
        z = pd.DataFrame({k: (T[k] - T[k].min()) / (T[k].max() - T[k].min()) * 100 for k in ks})
        for k in ks:
            if not naik[k]:
                z[k] = 100 - z[k]
        nm = [RAPOR[k][0] for k in ks]
        lainnya = [x for x in A.KABKOTA if x not in (w, w2)]
        fig.add_trace(go.Scatter(x=z.loc[lainnya].values.ravel(), y=nm * len(lainnya), mode="markers", marker=dict(size=7, color=UI.ABU), name="Wilayah lain",
                                 customdata=np.repeat(lainnya, len(ks)), hovertemplate="%{customdata}<extra></extra>"))
        for q, c, s_ in ((w2, UI.WARNA_PILIH[1], "diamond"), (w, UI.WARNA_PILIH[0], "circle")):
            fig.add_trace(go.Scatter(x=z.loc[q], y=nm, mode="markers", name=q, marker=dict(size=13, color=c, symbol=s_, line=dict(color="#fff", width=2)),
                                     customdata=[n(T[k][q], RAPOR[k][2]) + RAPOR[k][1] for k in ks], hovertemplate=q + ": <b>%{customdata}</b><extra></extra>"))
        fig.update_xaxes(range=[-6, 106], tickvals=[0, 100], ticktext=["terburuk", "terbaik"])
        fig.update_yaxes(tickfont=dict(size=11.5))
        tampil(st, gaya(fig, f"Posisi {w} dan {w2}", 780))
        with st.container(key="kartu_kuat"):
            md(f"<div class='ket' style='margin-top:0'>Tiga besar pada: {daftar(kuat)}.</div><div class='ket'>Tiga terbawah pada: {daftar(lemah)}.</div>")
    a, b, c = st.columns(3, gap="small")
    for t_, k in ((a, "p0"), (b, "ipm"), (c, "pdrb_kapita")):
        fig = go.Figure([garis(A.seri(df, k, q), q, cc, RAPOR[k][1], titik=False) for q, cc in ((w, UI.WARNA_PILIH[0]), (w2, UI.WARNA_PILIH[1]))])
        s = A.seri(df, k, PROV)[lambda s: s.periode.isin(A.periode_lengkap(df, k))]
        fig.add_trace(garis(s, PROV, INK, RAPOR[k][1], True, False))
        fig = sumbu_tahun(gaya(fig, RAPOR[k][0], 310), 2020 if k == "ipm" else 2015, 2026)
        if k == "ipm":
            fig.update_xaxes(tickvals=[2020, 2022, 2024, 2026], ticktext=["2020", "2022", "2024", "2026"])
        tampil(t_, fig)
    gaya_cetak = ("body{font-family:'Segoe UI',Arial,sans-serif;color:#2a1a1d;max-width:760px;margin:32px auto;padding:0 20px}h1{color:#7a1f2e;margin:0}"
                  "table{width:100%;border-collapse:collapse;margin:18px 0}th,td{padding:8px;border-bottom:1px solid #ece3e0;text-align:right}"
                  "th:first-child,td:first-child{text-align:left}small{color:#75646a;display:block}")
    dok = (f"<!DOCTYPE html><html lang='id'><meta charset='utf-8'><title>Rapor {w}</title><style>{gaya_cetak}</style><h1>Rapor {w}</h1>"
           f"<p>Dashboard Jambi Inklusif, {_tgl}. Penduduk {n(T.penduduk[w] / 1000, 1)} ribu jiwa, tipologi: {tipe}, IKW {n(ikw[w], 1)}.</p>"
           f"{rapor_html(w)}<p>Tiga besar pada: {daftar(kuat)}.<br>Tiga terbawah pada: {daftar(lemah)}.</p>"
           f"<small>Sumber: tabel dinamis BPS dan SK Gubernur Jambi (UMK). Proyek tugas Business Intelligence, bukan dokumen resmi.</small></html>")
    k1, k2, _ = st.columns([1, 1, 2])
    berkas = f"rapor_{w.lower().replace(' ', '_')}"
    k1.download_button("Unduh rapor (siap cetak)", dok.encode(), berkas + ".html", "text/html", icon=":material/print:", width="stretch")
    k2.download_button("Unduh data (CSV)", tabel_rapor(w).drop(columns=["kode", "d", "naik"]).rename(columns={"suf": "Satuan"}).to_csv(index=False).encode(),
                       berkas + ".csv", "text/csv", icon=":material/download:", width="stretch")
    catatan_sumber(*[k for k in RAPOR if k != "cakupan_upah"], "umk", "gk")

# ================================================ EKONOMI, UPAH, PARIWISATA
if hal == 5:
    kepala("Ekonomi, Upah & Pariwisata", "Apakah pertumbuhan, upah, dan kunjungan wisata menjangkau semua wilayah?")
    a, b = st.columns(2, gap="small")
    s = A.seri(df, "pertumbuhan", PROV)
    fig = go.Figure(go.Bar(x=s.periode, y=s.nilai, marker_color=UI.MARUN, width=.62, text=[n(v) for v in s.nilai], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: <b>%{y:.2f}%</b><extra></extra>"))
    fig.add_hline(y=0, line=dict(color=INK2, width=1))
    fig.update_yaxes(range=[-1.4, s.nilai.max() + 1], ticksuffix="%")
    fig.update_xaxes(type="category")
    tampil(a, gaya(fig, "Pertumbuhan ekonomi Jambi per tahun", 350, legend=False))
    q = A.seri(df, "pertumbuhan_yoy", PROV, "Total")[lambda s: s.waktu >= 2024]
    fig = go.Figure(go.Bar(x=q.periode.map(lambda p: f"Tw{p[-1]}<br>{p[:4]}"), y=q.nilai, marker_color=UI.EMAS, width=.62, text=[n(v) for v in q.nilai],
                           textposition="outside", cliponaxis=False, hovertemplate="%{x}: <b>%{y:.2f}%</b><extra></extra>"))
    fig.update_yaxes(range=[0, q.nilai.max() + 1], ticksuffix="%")
    tampil(b, gaya(fig, "Pertumbuhan triwulanan (y-on-y)", 350, legend=False))
    if (q.nilai.diff().tail(3) < 0).all():
        st.caption(f"Pertumbuhan melambat tiga triwulan berturut-turut, dari {n(q.nilai.iloc[-4])}% ({A.label_periode(q.periode.iloc[-4])}) menjadi "
                   f"{n(q.nilai.iloc[-1])}% ({A.label_periode(q.periode.iloc[-1])}).")
    a, b = st.columns(2, gap="small")
    with a:
        u = T.sort_values(["umk_2027", "umk"])
        fig = go.Figure()
        for w, r_ in u.iterrows():
            fig.add_trace(go.Scatter(x=[r_.umk / 1e6, r_.umk_2027 / 1e6], y=[w, w], mode="lines", line=dict(color=UI.ABU, width=3), showlegend=False, hoverinfo="skip"))
        for k, nm, c in (("umk", "2026", "#8d8285"), ("umk_2027", "2027", UI.MARUN)):
            fig.add_trace(go.Scatter(x=u[k] / 1e6, y=u.index, mode="markers" + ("+text" if k == "umk_2027" else ""), name=nm, marker=dict(size=11, color=c),
                                     text=[n(q / 1e6, 2) for q in u[k]], textposition="middle right", textfont=dict(size=11.5, color=INK), cliponaxis=False,
                                     hovertemplate="%{y} " + nm + ": <b>Rp%{x:.3f} juta</b><extra></extra>"))
        fig.update_xaxes(range=[u.umk.min() / 1e6 - .06, u.umk_2027.max() / 1e6 + .13], ticksuffix=" jt")
        tampil(st, gaya(fig, "Upah minimum 2026 dan 2027", 440))
        st.caption("Upah 2027 berlaku mulai 1 Januari 2027. Kerinci, Sungai Penuh, Merangin, Tebo, dan Bungo mengikuti UMP; Batang Hari baru punya UMK sendiri pada 2027.")
    with b:
        fig = batang_wilayah(T.cakupan_upah, "×", 2)
        tampil(st, gaya(fig, "Daya tanggung UMK 2026", 440))
        st.caption(f"UMK dibagi garis kemiskinan per kapita ({lp('gk')}): berapa orang yang bisa hidup di garis kemiskinan dari satu upah minimum. "
                   "Kota Jambi terendah karena garis kemiskinannya paling tinggi.")
    a, b = st.columns(2, gap="small")
    for t_, k, j, d_ in ((a, "investasi_pmdn", "Investasi dalam negeri (triliun Rp)", 1), (b, "investasi_pma", "Investasi asing (juta US$)", 0)):
        s = A.seri(df, k, PROV)
        fig = go.Figure(go.Bar(x=s.periode, y=s.nilai, marker_color=UI.HIJAU_SUNGAI, width=.62, text=[n(v, d_) for v in s.nilai], textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}: <b>%{text}</b><extra></extra>"))
        fig.update_xaxes(type="category")
        fig.update_yaxes(visible=False, range=[0, s.nilai.max() * 1.15])
        tampil(t_, gaya(fig, j, 310, legend=False))
    st.caption("Tabel investasi per provinsi di BPS baru tersedia sampai 2023. Rincian per kabupaten/kota berhenti di 2017, jadi tidak ditampilkan.")
    md(UI.bagian("Pariwisata"))
    a, b, c = st.columns([1.1, 1, 1], gap="small")
    tampil(a, gaya(batang_wilayah(T.wisnus, "", 0), "Tujuan wisnus 2024 (ribu)", 450))
    fig = go.Figure()
    for th_, c_ in ((2023, UI.ABU), (2024, UI.MARUN)):
        s = A.seri(df, "wisnus", PROV)[lambda s: s.periode.str.startswith(str(th_))]
        fig.add_trace(go.Scatter(x=[A.BLN[int(p[-2:]) - 1] for p in s.periode], y=s.nilai / 1000, name=str(th_), mode="lines+markers", line=dict(color=c_, width=2.2),
                                 marker=dict(size=7, line=dict(color="#fff", width=1.5)), hovertemplate="%{x}: <b>%{y:,.0f} ribu</b><extra>" + str(th_) + "</extra>"))
    fig.update_yaxes(rangemode="tozero")
    fig.update_xaxes(tickvals=A.BLN[::2])
    tampil(b, gaya(fig, "Wisnus per bulan (ribu)", 450, hover="x unified"))
    fig = go.Figure()
    for th_, c_ in ((2025, UI.ABU), (2026, UI.MARUN)):
        s = A.seri(df, "tpk", PROV)[lambda s: s.periode.str.startswith(str(th_))]
        fig.add_trace(go.Scatter(x=[A.BLN[int(p[-2:]) - 1] for p in s.periode], y=s.nilai, name=str(th_), mode="lines+markers", line=dict(color=c_, width=2.2),
                                 marker=dict(size=7, line=dict(color="#fff", width=1.5)), hovertemplate="%{x}: <b>%{y:.1f}%</b><extra>" + str(th_) + "</extra>"))
    fig.update_yaxes(ticksuffix="%", rangemode="tozero")
    fig.update_xaxes(categoryorder="array", categoryarray=A.BLN, tickvals=A.BLN[::2])
    tampil(c, gaya(fig, "Hunian kamar hotel bintang", 450, hover="x unified"))
    st.caption("Hunian Oktober 2026 tidak ditampilkan karena tabel BPS memuat 5,35%, kemungkinan besar salah letak koma.")
    catatan_sumber("pertumbuhan", "pertumbuhan_yoy", "umk", "ump", "gk", "investasi_pmdn", "investasi_pma", "wisnus", "tpk")

# ============================================================ KOMODITAS
SEK = A.seri(df, "pdrb_sektor", PROV)
SEK_TH = SEK.periode.iloc[-1]
sek = SEK[(SEK.periode == SEK_TH) & (SEK.rincian != "Total")].set_index("rincian").nilai


def nama_sektor(s: str) -> str:
    return s.split(". ", 1)[1].split(",")[0].split(";")[0]


if hal == 6:
    kepala("Komoditas & Ketahanan Ekonomi", "Seberapa bergantung Jambi pada sawit, karet, dan batu bara, dan siapa yang menikmatinya?")
    tani, tambang = sek[[i for i in sek.index if i[:2] == "A."]].iloc[0], sek[[i for i in sek.index if i[:2] == "B."]].iloc[0]
    kebun, pangan = A.seri(df, "ntp", PROV, "Tanaman Perkebunan Rakyat"), A.seri(df, "ntp", PROV, "Tanaman Pangan")
    kol = st.columns(4, gap="small")
    bb = A.seri(df, "ekspor_nilai", PROV, "Batu bara")
    for t_, kunci, isi in (
        (kol[0], "utama_kom", UI.judul_kartu("Pertanian + tambang", f"porsi PDRB {SEK_TH}", "eco") + f"<div class='nilai'>{n(tani + tambang, 1)}<small> %</small></div>"
         f"<div class='ket'>Pertanian <b>{n(tani, 1)}%</b>, tambang <b>{n(tambang, 1)}%</b></div>"),
        (kol[1], "kartu_kom1", UI.judul_kartu("NTP perkebunan", A.label_periode(kebun.periode.iloc[-1]), "forest") + f"<div class='nilai'>{n(kebun.nilai.iloc[-1], 1)}</div>"
         + delta(kebun.nilai.iloc[-1] - kebun.nilai.iloc[-13], True, 1) + "<span class='ket'>&nbsp; setahun</span>"),
        (kol[2], "kartu_kom2", UI.judul_kartu("NTP tanaman pangan", A.label_periode(pangan.periode.iloc[-1]), "grass") + f"<div class='nilai'>{n(pangan.nilai.iloc[-1], 1)}</div>"
         + delta(pangan.nilai.iloc[-1] - pangan.nilai.iloc[-13], True, 1) + "<span class='ket'>&nbsp; setahun</span>"),
        (kol[3], "kartu_kom3", UI.judul_kartu("Ekspor batu bara", bb.periode.iloc[-1], "local_shipping") + f"<div class='nilai'>{n(bb.nilai.iloc[-1], 0)}<small> juta US$</small></div>"
         f"<div class='ket'>{n(bb.nilai.iloc[-1] / bb.nilai.iloc[-5], 1)}× nilai {bb.periode.iloc[-5]}</div>")):
        with t_, st.container(key=kunci, height="stretch"):
            md(isi)
    st.write("")
    a, b = st.columns([1.35, 1], gap="small")
    with a:
        fig = go.Figure()
        for nm, c in zip(["Hortikultura", "Tanaman Perkebunan Rakyat", "Tanaman Pangan", "Peternakan"], UI.WARNA_PILIH):
            fig.add_trace(garis(A.seri(df, "ntp", PROV, nm)[lambda s: s.waktu >= 2019], nm.replace("Tanaman ", "").replace(" Rakyat", "").capitalize(), c, titik=False))
        fig.add_hline(y=100, line=dict(color=INK2, width=1))
        tampil(st, sumbu_tahun(gaya(fig, "Nilai tukar petani (100 = impas)", 430, hover="x unified"), 2019, 2026))
        st.caption("NTP di atas 100 berarti harga yang diterima petani naik lebih cepat daripada harga yang dibayar sejak tahun dasar. Ini indeks daya beli, bukan besaran pendapatan.")
    with b:
        s = sek.sort_values().tail(8)
        fig = go.Figure(go.Bar(x=s.values, y=[nama_sektor(i) for i in s.index], orientation="h", width=.66, text=[n(v, 1) + "%" for v in s.values], textposition="outside",
                               cliponaxis=False, marker_color=[UI.MARUN if i[:2] in ("A.", "B.") else UI.ABU for i in s.index], hovertemplate="%{y}: <b>%{text}</b><extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, s.max() * 1.22])
        fig.update_yaxes(showgrid=False)
        tampil(st, gaya(fig, f"Delapan sektor terbesar PDRB {SEK_TH}", 430, legend=False))
    md(UI.bagian("Ekspor empat komoditas asal Jambi"))
    kol = st.columns(4, gap="small")
    for t_, nm in zip(kol, ["Batu bara", "Minyak sawit (CPO)", "Pinang", "Kopi"]):
        s = A.seri(df, "ekspor_nilai", PROV, nm)
        fig = go.Figure(go.Bar(x=s.waktu.astype(int), y=s.nilai, marker_color=[UI.ABU] * (len(s) - 1) + [UI.MARUN], width=.68,
                               hovertemplate="%{x}: <b>US$%{y:,.1f} juta</b><extra></extra>"))
        fig.update_xaxes(tickvals=[2015, 2019, 2023], range=[2014.4, 2023.9])
        fig.update_yaxes(range=[0, s.nilai.max() * 1.18], nticks=4)
        fig.add_annotation(x=2023, y=s.nilai.iloc[-1], text=f"<b>{n(s.nilai.iloc[-1], 1)}</b>", showarrow=False, yshift=11, xshift=-4)
        tampil(t_, gaya(fig, nm, 270, legend=False))
    st.caption("Nilai FOB dalam juta US$; skala tiap grafik berbeda. Tabel BPS berhenti di 2023. Ekspor dihitung menurut asal barang, "
               "bukan pelabuhan muat.")
    fig = go.Figure()
    gs = A.seri(df, "pertumbuhan_yoy", PROV)[lambda s: s.waktu >= 2019]
    for nm, c, lab in (("A. Pertanian, Kehutanan, dan Perikanan", UI.WARNA_PILIH[1], "Pertanian"), ("B. Pertambangan dan Penggalian", UI.WARNA_PILIH[2], "Pertambangan"),
                       ("Total", UI.MARUN, "Total PDRB")):
        fig.add_trace(garis(gs[gs.rincian == nm], lab, c, "%"))
    fig.add_hline(y=0, line=dict(color=INK2, width=1))
    fig.update_yaxes(ticksuffix="%")
    tampil(st, sumbu_tahun(gaya(fig, "Gejolak sektor komoditas (y-on-y)", 370, hover="x unified"), 2019, 2026))
    vol = gs.pivot_table(index="periode", columns="rincian", values="nilai").std()
    st.caption(f"Sejak 2019, simpangan baku pertumbuhan pertambangan {n(vol['B. Pertambangan dan Penggalian'], 1)} poin, pertanian "
               f"{n(vol['A. Pertanian, Kehutanan, dan Perikanan'], 1)} poin, dan total PDRB {n(vol['Total'], 1)} poin.")
    catatan_sumber("ntp", "ekspor_nilai", "pdrb_sektor", "pertumbuhan_yoy")

# ======================================================= SIMULASI KEBIJAKAN
if hal == 7:
    kepala("Simulasi Kebijakan", "Uji skenario sebelum mengambil keputusan.")
    t1, t2 = st.tabs(["Penurunan kemiskinan", "Guncangan harga komoditas"])
    with t1:
        md("Geser percepatan penurunan kemiskinan di atas tren Maret 2021 sampai Maret 2026, lalu lihat kapan tiap wilayah mencapai target.")
        k1, k2, k3 = st.columns([1, 1, 1.2], gap="medium")
        tambah = k1.slider("Percepatan (poin per tahun)", 0.0, 1.5, 0.3, 0.1, format="%.1f")
        target = k2.slider("Target kemiskinan (%)", 2.0, 9.0, 5.0, 0.5, format="%.1f")
        pilih = k3.multiselect("Wilayah yang dipercepat", A.KABKOTA, default=["Tanjab Timur", "Tanjab Barat", "Sarolangun"])
        pp = A.periode_ke_waktu(A.periode_terbaru(df, "p0"))
        hasil, selamat, fig = [], 0.0, go.Figure()
        warna = dict(zip(pilih[:4], UI.WARNA_PILIH))
        xs = np.arange(pp, 2036.3, .25)
        for w in sorted(A.KABKOTA, key=lambda w: w in warna):
            dasar = T.laju_p0[w]
            laju = dasar - (tambah if w in pilih else 0)
            ys = np.maximum(T.p0[w] + laju * (xs - pp), 0)
            c = warna.get(w)
            fig.add_trace(go.Scatter(x=xs, y=ys, name=w, mode="lines", showlegend=bool(c), line=dict(color=c or UI.ABU, width=2.4 if c else 1.3),
                                     hovertemplate="%{x:.0f}: <b>%{y:.2f}%</b><extra>" + w + "</extra>"))
            p29 = max(T.p0[w] + laju * (2029.17 - pp), 0)
            beda = max(T.p0[w] + dasar * (2029.17 - pp), 0) - p29
            selamat += beda / 100 * T.penduduk[w]
            th = A.tahun_capai(T.p0[w], laju, target, pp)
            hasil.append(dict(w=w, kini=T.p0[w], laju=laju, p29=p29, capai="sudah" if th == pp else str(int(th)) if th else "tidak"))
        fig.add_hline(y=target, line=dict(color=INK, dash="dash", width=1.2), annotation_text=f"target {n(target, 1)}%", annotation_position="bottom left")
        fig.update_yaxes(ticksuffix="%", rangemode="tozero")
        a, b = st.columns([1.25, 1], gap="small")
        with a:
            tampil(st, sumbu_tahun(gaya(fig, "Lintasan kemiskinan hasil simulasi", 622), 2026, 2035))
        with b:
            with st.container(key="utama_sim"):
                md(UI.judul_kartu("Dampak percepatan", "dibanding tren, Maret 2029", "diversity_3")
                   + f"<div class='nilai'>{n(selamat, 0)}<small> jiwa</small></div><div class='ket'>lebih sedikit penduduk miskin, dengan jumlah penduduk 2026</div>")
            with st.container(key="kartu_sim"):
                md("<table class='rapor padat'><thead><tr><th>Wilayah</th><th>Kini</th><th>Laju/th</th><th>Mar 2029</th><th>Capai</th></tr></thead><tbody>"
                   + "".join(f"<tr><td>{'<b>' + h['w'] + '</b>' if h['w'] in pilih else h['w']}</td><td>{n(h['kini'])}%</td><td>{n(h['laju'])}</td>"
                             f"<td>{n(h['p29'])}%</td><td>{h['capai']}</td></tr>" for h in sorted(hasil, key=lambda h: -h["kini"])) + "</tbody></table>")
        st.caption("Simulasi deterministik dengan laju tetap. Kemiskinan biasanya makin sulit turun saat sudah rendah, jadi hasil jangka panjang cenderung terlalu optimistis.")
    with t2:
        md("Apa jadinya bila harga komoditas jatuh? Atur perubahan nilai tambah tiap sektor dan lihat dampak langsungnya ke ekonomi Jambi.")
        k1, k2, k3 = st.columns(3, gap="medium")
        g_tani = k1.slider("Pertanian & perkebunan (%)", -30, 20, -10, 1)
        g_tambang = k2.slider("Pertambangan (%)", -30, 20, -20, 1)
        g_olah = k3.slider("Industri pengolahan (%)", -30, 20, 0, 1)
        kode_s = {"A.": ("Pertanian", g_tani), "B.": ("Pertambangan", g_tambang), "C.": ("Industri pengolahan", g_olah)}
        dampak = pd.Series({nm: sek[[i for i in sek.index if i[:2] == k]].iloc[0] * g / 100 for k, (nm, g) in kode_s.items()})
        tot = dampak.sum()
        tumbuh = A.seri(df, "pertumbuhan", PROV).iloc[-1]
        a, b = st.columns([1, 1.5], gap="small")
        with a, st.container(key="utama_shock", height="stretch"):
            pdrb = A.nilai_prov(df, "pdrb_kapita") * A.nilai_prov(df, "penduduk", "2025") / 1e6
            md(UI.judul_kartu("Dampak langsung ke PDRB", "tanpa efek berantai", "bolt") + f"<div class='nilai'>{'+' if tot > 0 else ''}{n(tot)}<small> %</small></div>"
               f"<div class='ket'>setara <b>Rp{n(abs(tot) / 100 * pdrb, 1)} triliun</b> dari PDRB 2025 sebesar Rp{n(pdrb, 0)} triliun</div>"
               f"<div class='ket'>Sebagai pembanding, seluruh pertumbuhan ekonomi {tumbuh.periode} adalah <b>{n(tumbuh.nilai)}%</b>.</div>")
        with b:
            v = pd.concat([dampak, pd.Series({"Total": tot})])
            fig = go.Figure(go.Bar(x=v.values, y=v.index, orientation="h", width=.6, marker_color=[UI.MARUN if i == "Total" else UI.EMAS for i in v.index],
                                   text=[("+" if q > 0 else "") + n(q) for q in v.values], textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}: <b>%{text}</b> poin<extra></extra>"))
            m_ = max(abs(v).max(), .5) * 1.25
            fig.update_xaxes(range=[-m_ if v.min() < 0 else 0, m_ if v.max() > 0 else m_ * .12], ticksuffix="%")
            fig.update_yaxes(autorange="reversed", showgrid=False)
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            tampil(st, gaya(fig, "Sumbangan tiap sektor (persen PDRB)", 320, legend=False))
        st.caption(f"Dampak = porsi sektor pada PDRB {SEK_TH} × perubahan yang Anda atur. Efek lanjutan ke perdagangan, angkutan, dan belanja rumah tangga tidak dihitung, "
                   "jadi angka sebenarnya bisa lebih besar.")
    catatan_sumber("p0", "penduduk", "pdrb_sektor", "pertumbuhan", "pdrb_kapita")

# ======================================================= DATA & METODOLOGI
if hal == 8:
    kepala("Data & Metodologi", "Setiap angka punya sumber, tautan, dan label keandalan.")
    kol = st.columns(4)
    for c, (j, v) in zip(kol, (("Angka", n(len(df), 0)), ("Indikator", str(df.kode.nunique())), ("Langsung dari tabel BPS", n(_primer * 100, 1) + "%"),
                               ("Rentang data", f"{int(df.waktu.min())}–{int(df.waktu.max())}"))):
        c.metric(j, v)
    st.write("")
    t = df[["tema", "nama", "wilayah", "rincian", "periode", "nilai", "satuan", "sdg", "jenis", "nama_sumber", "url", "catatan"]]
    k1, k2 = st.columns(2, gap="medium")
    tema = k1.multiselect("Tema", sorted(t.tema.unique()), placeholder="Semua tema")
    wl = k2.multiselect("Wilayah", [PROV, *A.KABKOTA, NAS], placeholder="Semua wilayah")
    t = t[(t.tema.isin(tema) if tema else True) & (t.wilayah.isin(wl) if wl else True)] if tema or wl else t
    st.dataframe(t, hide_index=True, width="stretch", height=380, column_config={"url": st.column_config.LinkColumn("tautan")})
    st.download_button(f"Unduh {n(len(t), 0)} baris (CSV)", t.to_csv(index=False).encode(), "indikator_jambi.csv", "text/csv", icon=":material/download:")
    a, b = st.columns(2, gap="medium")
    with a:
        md(UI.bagian("Metode"))
        md("""
- **Proyeksi**: garis tren OLS dari data semesteran sejak Maret 2021, interval prediksi 80%.
- **IKW**: normalisasi min-max antar 11 wilayah lalu rata-rata tertimbang. Uji ketahanan memakai 500 bobot acak (Dirichlet).
- **Tipologi Klassen**: PDRB per kapita terbaru dan rata-rata pertumbuhan tiga tahun, dibanding Provinsi Jambi.
- **Indeks Williamson**: koefisien variasi PDRB per kapita harga konstan, tertimbang penduduk.
- **Daya tanggung UMK**: UMK 2026 dibagi garis kemiskinan per kapita Maret 2026 wilayah yang sama.
- **Uji guncangan**: porsi sektor dikali perubahan nilai tambah, tanpa efek berantai.
- **Sasaran 5%**: batas atas target kemiskinan nasional 2029 dalam RPJMN 2025–2029 (4,5–5%), bukan target resmi Jambi.
""")
    with b:
        md(UI.bagian("Batasan"))
        md("""
- Pengangguran per kabupaten/kota terakhir Agustus 2025. Angka provinsi sudah Agustus 2026.
- Ekspor per komoditas dan investasi di tabel BPS berhenti di 2023, struktur PDRB di 2024.
- UMK bukan dari API BPS, melainkan penetapan Gubernur Jambi yang dikutip media data.
- Zona barat, tengah, dan timur adalah pengelompokan geografis untuk dashboard ini, bukan klasifikasi BPS.
- Dengan 11 wilayah, korelasi hanya deskriptif.
- IPM memakai seri umur harapan hidup hasil Long Form SP2020, tersedia sejak 2020.
""")
    md(UI.bagian("Ambang peringatan dini"))
    st.dataframe(A.peringatan_dini(df, T), hide_index=True, width="stretch", height=300)
