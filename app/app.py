"""Dashboard Pembangunan Inklusif D.I. Yogyakarta (data BPS).

Jalankan:  streamlit run app/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import html
import re
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import analytics as A  # noqa: E402
import tema as TM  # noqa: E402
import ui as UI  # noqa: E402

st.set_page_config(page_title="Jogja Inklusif · Dashboard Wilayah DIY", page_icon="🏯", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(TM.CSS3, unsafe_allow_html=True)   # gaya animasi pembuka
st.markdown(UI.CSS, unsafe_allow_html=True)    # sistem desain v5
st.markdown(UI.CSS_LINTASAN, unsafe_allow_html=True)
# animasi pembuka "Sugeng Rawuh": sekali per sesi; ?intro=0 untuk melewati (dipakai halaman Vercel)
if "rawuh" not in st.session_state:
    st.session_state.rawuh = True
    if st.query_params.get("intro") != "0":
        st.markdown(TM.INTRO, unsafe_allow_html=True)
A.WARNA.update(TM.WARNA_KAB)

INK, INK2, GRID = UI.TEKS, UI.REDUP, "rgba(15,30,54,0.07)"
FONT = dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=INK, size=12.5)


def bungkus(teks: str, lebar: int = 34) -> str:
    """Pecah judul grafik panjang menjadi dua baris agar tidak terpotong di kartu sempit."""
    if not teks or len(teks) <= lebar + 6 or "<br>" in teks:
        return teks
    kata, baris = teks.split(" "), ""
    for i in range(len(kata)):
        uji = " ".join(kata[:i + 1])
        if len(uji) > lebar and baris:
            return baris + "<br>" + " ".join(kata[i:])
        baris = uji
    return teks


def gaya(fig: go.Figure, tinggi: int = 360, legend: bool = True) -> go.Figure:
    if fig.layout.title.text:
        fig.update_layout(title_text=bungkus(fig.layout.title.text))
    dua = bool(fig.layout.title.text) and "<br>" in fig.layout.title.text
    fig.update_layout(
        height=tinggi + (22 if dua else 0), margin=dict(l=18, r=18, t=(80 if dua else 58) if fig.layout.title.text else 14, b=14), font=FONT, separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=UI.GARIS, font=dict(color=INK, family="Outfit, sans-serif", size=13)),
        showlegend=legend, legend=dict(orientation="h", y=-0.16, x=0, font=dict(color=INK2, size=12)),
        title=dict(font=dict(size=15.5, color=INK, family="Plus Jakarta Sans, sans-serif", weight=700), x=0.03, xanchor="left",
                   y=1, yref="container", yanchor="top", pad=dict(t=18)),
    )
    fig.update_xaxes(showgrid=False, linecolor=UI.GARIS, tickfont=dict(color=INK2), title_font=dict(color=INK2),
                     nticks=8, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    fig.update_traces(selector=dict(type="bar"), marker_cornerradius=6)
    return fig


def garis(df: pd.DataFrame, judul: str, ysuf: str = "", tinggi: int = 360, titik=True) -> go.Figure:
    fig = go.Figure()
    for w, g in df.groupby("wilayah", sort=False):
        dash = "dash" if w == "Indonesia" else "solid"
        fig.add_trace(go.Scatter(
            x=g.waktu, y=g.nilai, name=w, mode="lines+markers" if titik else "lines",
            line=dict(color=A.WARNA.get(w, INK), width=2, dash=dash),
            marker=dict(size=8, line=dict(color=TM.SURF, width=2)),
            customdata=g.periode.map(A.label_periode),
            hovertemplate="%{customdata}: <b>%{y}" + ysuf + "</b><extra>" + w + "</extra>",
        ))
    fig.update_layout(title=judul)
    return gaya(fig, tinggi)


def sumbu_tahun(fig: go.Figure, a: int, b: int) -> go.Figure:
    langkah = 1 if b - a <= 8 else 2
    th = list(range(a, b + 1, langkah))
    fig.update_xaxes(tickvals=th, ticktext=[str(y) for y in th])
    return fig


def catatan_sumber(df: pd.DataFrame, kode: list[str]) -> None:
    s = df[df.kode.isin(kode)][["nama_sumber", "url", "jenis"]].drop_duplicates()
    teks = " · ".join(f"[{r.nama_sumber}]({r.url})" + (" ⚠️sekunder" if r.jenis.startswith("sekunder") else "")
                      for r in s.itertuples())
    st.caption("Sumber: " + teks)


RAMP = TM.RAMP


def peta(data: pd.DataFrame, kol: str, suf: str) -> go.Figure:
    """Peta choropleth dari poligon GeoJSON yang digambar langsung (tanpa basemap daring)."""
    v = data.set_index("wilayah")[kol]
    lo, hi = v.min(), v.max()
    fig = go.Figure()
    for f in geo["features"]:
        w = f["id"]
        idx = 0 if hi == lo else int(round((v[w] - lo) / (hi - lo) * (len(RAMP) - 1)))
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for i, poly in enumerate(polys):
            ring = np.array(poly[0])
            fig.add_trace(go.Scatter(x=ring[:, 0], y=ring[:, 1], fill="toself", mode="lines",
                                     fillcolor=RAMP[idx], line=dict(color=TM.SURF, width=2),
                                     name=w, showlegend=False, hoveron="fills",
                                     text=f"{w}: {v[w]:,.2f}{suf}", hoverinfo="text"))
        ring = np.array(max(polys, key=lambda p: len(p[0]))[0])
        cx, cy = ring[:, 0].mean(), ring[:, 1].mean()
        teks = f"<b>{w}</b><br>{v[w]:,.2f}{suf}"
        if w == "Kota Yogyakarta":  # wilayah kecil: label di luar dengan penunjuk
            fig.add_annotation(x=cx, y=cy, text=teks, showarrow=True, ax=150, ay=-70, arrowcolor=INK2,
                               font=dict(color=INK, size=12), bgcolor="rgba(255,255,255,0.95)", bordercolor=TM.BIRU)
        else:
            dy = 0.04 if w == "Sleman" else 0
            fig.add_annotation(x=cx, y=cy + dy, showarrow=False, text=teks,
                               font=dict(color="#ffffff" if idx >= 3 else INK, size=12))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    fig.update_layout(hovermode="closest")
    return fig


# ------------------------------------------------------------------ data
df = A.muat()
T = A.tabel_kab(df)
geo = A.geojson()


def lp(kode: str) -> str:
    """Label periode terbaru yang lengkap untuk 5 kab/kota."""
    return A.label_periode(A.periode_terbaru(df, kode))

HALAMAN = [":material/home: Ringkasan", ":material/trending_down: Kemiskinan", ":material/map: Kesenjangan",
           ":material/radar: Kerentanan", ":material/payments: Ekonomi", ":material/tune: Simulasi",
           ":material/description: Data"]
if "nav" not in st.session_state or st.session_state.nav not in HALAMAN:
    st.session_state.nav = HALAMAN[0]

_wib = datetime.now(timezone(timedelta(hours=7)))
_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"][_wib.weekday()]
_pasaran = ["Legi", "Pahing", "Pon", "Wage", "Kliwon"][((_wib.date() - date(1900, 1, 1)).days + 1) % 5]  # 17-08-1945 = Jumat Legi
_bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
          "Oktober", "November", "Desember"]
_tgl = f"{_hari} {_pasaran}, {_wib.day} {_bulan[_wib.month - 1][:3]} {_wib.year}"

_jenis = df.jenis.value_counts(normalize=True)
_bintang = max(1, min(5, round(_jenis.get("bps_primer", 0) * 5)))
AVATAR = """<svg viewBox='0 0 60 60'><circle cx='30' cy='23' r='11' fill='#f1c9a5'/>
<path d='M18 20 C18 8 42 8 42 20 C40 14 20 14 18 20Z' fill='#1d4e89'/><path d='M17 19 H43' stroke='#c9a23a' stroke-width='2'/>
<path d='M8 60 C10 42 50 42 52 60Z' fill='#2c6cb5'/><path d='M24 44 L30 52 L36 44' fill='#fff'/></svg>"""


def keluar() -> None:
    """Kembali ke layar pembuka Sugeng Rawuh."""
    for k in ("rawuh", "nav"):
        st.session_state.pop(k, None)


with st.sidebar:
    st.markdown(f"""<div class='brand'><img src='{TM.FOTO}/gunungan.png' alt=''><div><b>JOGJA INKLUSIF</b>
      <span>DASHBOARD WILAYAH DIY</span></div></div><div class='sb-garis'></div>
      <div class='profil'><div class='av'>{AVATAR}</div><div><b>Analis Wilayah</b>
      <div class='bintang' title='Keandalan data: porsi angka dari rilis BPS langsung'>{"★" * _bintang}<i>{"★" * (5 - _bintang)}</i></div>
      <small>keandalan data {_jenis.get("bps_primer", 0) * 100:.0f}% BPS primer</small></div></div>
      <div class='sb-garis'></div>""", unsafe_allow_html=True)
    hal = HALAMAN.index(st.radio("Navigasi", HALAMAN, key="nav", label_visibility="collapsed"))
    st.button("keluar", key="keluar", icon=":material/arrow_forward:", on_click=keluar)
    st.markdown("<div class='sb-catatan'>Proyek tugas mata kuliah Business Intelligence. Bukan produk resmi Pemda DIY.</div>",
                unsafe_allow_html=True)


def koma(x) -> str:
    """Desimal gaya Indonesia: 9.70 -> 9,70."""
    return re.sub(r"(\d)\.(\d)", r"\1,\2", str(x))


def kepala(judul_: str, sub: str) -> None:
    st.markdown(UI.kepala(judul_, sub, _tgl), unsafe_allow_html=True)


def delta(d: float, naik_baik: bool, fmt: str = "{:.2f}", suf: str = "") -> str:
    if d == 0:
        return UI.badge("tetap", "netral")
    naik = d > 0
    return UI.badge(("▲ " if naik else "▼ ") + koma(fmt.format(abs(d))) + suf, "baik" if naik == naik_baik else "buruk")


POSISI_LABEL = {"Gunungkidul": "bottom center", "Sleman": "top left", "Kota Yogyakarta": "bottom left"}
SINGKAT = {"Kulon Progo": "KP", "Bantul": "BT", "Gunungkidul": "GK", "Sleman": "SL", "Kota Yogyakarta": "KY"}


# ============================================================ RINGKASAN
if hal == 0:
    p0, p0b = A.terakhir(df, "p0", "DIY"), A.sebelumnya(df, "p0", "DIY")
    ipm, ipmb = A.terakhir(df, "ipm", "DIY"), A.sebelumnya(df, "ipm", "DIY")
    _t = A.seri(df, "tpt", "DIY")
    _t = _t[_t.periode.str.endswith("-08")]  # bandingkan Agustus ke Agustus
    tpt, tptb = _t.iloc[-1], _t.iloc[-2]
    g_s = A.seri(df, "gini", "DIY")
    gin, ginb = g_s.iloc[-1], g_s.iloc[-2]
    jm_diy = A.terakhir(df, "jml_miskin", "DIY")
    pend = A.nilai_kab(df, "penduduk")
    wis = A.seri(df, "wisnus", "DIY").nilai.sum() + A.seri(df, "wisman", "DIY").nilai.sum()
    jam = _wib.hour
    salam = "Sugeng enjing" if 4 <= jam < 11 else "Sugeng siang" if jam < 15 else "Sugeng sonten" if jam < 18 else "Sugeng dalu"
    kepala("Ringkasan Wilayah", f"{salam}. Potret pembangunan inklusif lima kabupaten/kota D.I. Yogyakarta dari data resmi BPS.")

    # ---- baris 1: KPI
    kiri, k3 = st.columns([2.08, 1.1], gap="medium")
    k1, k2 = kiri.columns(2, gap="medium")
    with k1:
        with st.container(key="utama_p0"):
            st.markdown(UI.judul_kartu("Penduduk miskin DIY", A.label_periode(p0.periode), "trending_down")
                        + f"<div class='nilai'>{koma(f'{p0.nilai:.2f}')}<small> %</small></div>"
                        + delta(p0.nilai - p0b.nilai, False, suf=" poin")
                        + f"<div class='ket'><b>{koma(f'{jm_diy.nilai:,.2f}'.replace(',', ' '))} ribu jiwa</b> · pertama kali "
                          f"satu digit dalam seri BPS 2018–2026</div>", unsafe_allow_html=True)
        with st.container(key="kartu_ipm"):
            st.markdown(UI.judul_kartu("Indeks Pembangunan Manusia", f"{ipm.periode} · kategori sangat tinggi", "school")
                        + f"<div class='nilai'>{koma(f'{ipm.nilai:.2f}')}</div>"
                        + delta(ipm.nilai - ipmb.nilai, True) + f"<span class='ket'>&nbsp; vs {ipmb.periode}</span>",
                        unsafe_allow_html=True)
    with k2:
        with st.container(key="kartu_pend"):
            tot = pend.sum()
            pita = "".join(f"<span style='width:{v / tot * 100:.2f}%;background:{A.WARNA[w]}'></span>" for w, v in pend.items())
            leg = "".join(f"<span><i style='background:{A.WARNA[w]}'></i>{w} <b>{v / tot * 100:.0f}%</b></span>"
                          for w, v in pend.items())
            st.markdown(UI.judul_kartu("Jumlah penduduk", "Dukcapil, 31 Des 2025", "groups")
                        + f"<div class='nilai'>{koma(f'{tot / 1e6:.2f}')}<small> juta jiwa</small></div>"
                        + f"<div class='pita'>{pita}</div><div class='legenda'>{leg}</div>", unsafe_allow_html=True)
        with st.container(key="kartu_tpt"):
            st.markdown(UI.judul_kartu("Pengangguran terbuka", f"{A.label_periode(tpt.periode)} · Sakernas", "work")
                        + f"<div class='nilai'>{koma(f'{tpt.nilai:.2f}')}<small> %</small></div>"
                        + delta(tpt.nilai - tptb.nilai, False, suf=" poin")
                        + f"<span class='ket'>&nbsp; vs {A.label_periode(tptb.periode)}</span>", unsafe_allow_html=True)
    with kiri, st.container(key="lintasan"):
        sp = A.seri(df, "p0", "DIY")
        st.markdown(UI.lintasan(sp.waktu.tolist(), sp.nilai.tolist(), sp.periode.map(A.label_periode).tolist()),
                    unsafe_allow_html=True)
    with k3:
        with st.container(key="kartu_gini"):
            kat = "rendah" if gin.nilai < 0.3 else "sedang" if gin.nilai <= 0.5 else "tinggi"
            st.markdown(UI.judul_kartu("Ketimpangan pengeluaran", "Gini ratio · " + A.label_periode(gin.periode), "balance")
                        + f"<div class='gauge'>{UI.gauge_angka(gin.nilai / 0.6, koma(f'{gin.nilai:.3f}'))}"
                          f"<div class='g-ket'>Ketimpangan <b>{kat}</b> (skala BPS: &lt;0,3 rendah · 0,3–0,5 sedang)</div></div>"
                        + f"<div style='text-align:center;margin-top:10px'>{delta(gin.nilai - ginb.nilai, False, '{:.3f}')}"
                          f"<span class='ket'>&nbsp; vs {A.label_periode(ginb.periode)}</span></div>", unsafe_allow_html=True)
        with st.container(key="kartu_wis"):
            wd = A.seri(df, "wisnus", "DIY").nilai.sum()
            wm = wis - wd
            st.markdown(UI.judul_kartu("Tamu hotel 2025", "Hotel bintang & nonbintang", "hotel")
                        + f"<div class='nilai'>{koma(f'{wis / 1e6:.2f}')}<small> juta tamu</small></div>"
                        + f"<div class='pita'><span style='width:{wd / wis * 100:.1f}%;background:{UI.BIRU}'></span>"
                          f"<span style='width:{wm / wis * 100:.1f}%;background:{UI.EMAS}'></span></div>"
                        + f"<div class='legenda'><span><i style='background:{UI.BIRU}'></i>Domestik <b>{koma(f'{wd / 1e6:.2f}')} jt</b></span>"
                          f"<span><i style='background:{UI.EMAS}'></i>Mancanegara <b>{wm / 1e3:.0f} rb</b></span></div>",
                        unsafe_allow_html=True)

    # ---- baris 2: per kab/kota + peringatan
    st.write("")
    c1, c2 = st.columns([1.45, 1], gap="medium")
    with c1, st.container(key="kartu_kab"):
        PIL = {"Kemiskinan": ("p0", "%", True, "{:.2f}"), "Pengangguran": ("tpt", "%", True, "{:.2f}"),
               "IPM": ("ipm", "", False, "{:.2f}"), "Gini": ("gini", "", True, "{:.3f}"),
               "Daya tanggung UMK": ("cakupan_upah", "×", False, "{:.2f}")}
        st.markdown(UI.judul_kartu("Perbandingan kabupaten/kota", "Pilih indikator untuk berganti tampilan", "leaderboard"),
                    unsafe_allow_html=True)
        pil = st.segmented_control("Indikator", list(PIL), default="Kemiskinan", key="pil_kab",
                                   label_visibility="collapsed") or "Kemiskinan"
        kode, suf, tinggi_buruk, fm = PIL[pil]
        v = T[kode]
        buruk = v.idxmax() if tinggi_buruk else v.idxmin()
        s1, s2 = st.columns([1, 2.6])
        diy = {"p0": p0.nilai, "tpt": tpt.nilai, "ipm": ipm.nilai, "gini": gin.nilai}.get(kode)
        ket = {"cakupan_upah": "UMK dibagi garis kemiskinan per kapita wilayahnya: berapa jiwa yang bisa ditanggung."}.get(
            kode, "Nilai D.I. Yogyakarta sebagai pembanding.")
        s1.markdown(f"<div class='stat-kiri'><div class='nilai'>{koma(fm.format(diy)) + suf if diy else '–'}</div>"
                    f"<div class='ket'>{'D.I. Yogyakarta' if diy else ''}</div><div class='ket' style='margin-top:14px'>"
                    f"Paling perlu perhatian: <b>{buruk}</b> ({koma(fm.format(v[buruk]))}{suf})</div>"
                    f"<div class='ket'>{ket}</div></div>", unsafe_allow_html=True)
        fig = go.Figure(go.Bar(x=[SINGKAT[w] for w in v.index], y=v.values, customdata=v.index,
                               marker_color=[UI.BIRU if w == buruk else "#a9c6ea" for w in v.index],
                               text=[koma(fm.format(x)) + suf for x in v.values], textposition="outside", cliponaxis=False,
                               hovertemplate="%{customdata}: <b>%{text}</b><extra></extra>"))
        if diy:
            fig.add_hline(y=diy, line=dict(color=UI.EMAS, dash="dot", width=1.5))
        fig.update_layout(hovermode="closest", bargap=0.38, yaxis_range=[0, v.max() * 1.18])
        fig.update_yaxes(visible=False)
        s2.plotly_chart(gaya(fig, 270, legend=False), width="stretch", config={"displayModeBar": False})
        st.caption("Singkatan: KP Kulon Progo · BT Bantul · GK Gunungkidul · SL Sleman · KY Kota Yogyakarta. "
                   "Garis titik emas = D.I. Yogyakarta.")
    with c2, st.container(key="kartu_ew"):
        ew = A.peringatan_dini(df, T)
        ew = ew[~ew.Status.str.contains("Aman")].head(5)
        n_k = ew.Status.str.contains("Kritis").sum()
        st.markdown(UI.judul_kartu("Peringatan dini", f"{n_k} sinyal kritis · ambang di halaman Data", "notifications")
                    + "<div class='daftar'>" + "".join(
                        f"<div class='it'><div class='av' style='background:{A.WARNA[r.Wilayah]}'>{SINGKAT[r.Wilayah]}</div>"
                        f"<div class='tx'><b>{r.Wilayah}</b><span>{r.Indikator} {koma(r.Nilai)}</span></div>"
                        f"<div class='st {r.Status.split()[1].lower()}'>{r.Status.split()[1]}</div></div>"
                        for r in ew.itertuples()) + "</div>", unsafe_allow_html=True)

    # ---- baris 3: grafik
    st.write("")
    c1, c2, c3 = st.columns([1, 1.15, 1.15], gap="medium")
    with c1:
        jm = A.nilai_kab(df, "jml_miskin")
        fig = go.Figure(go.Pie(labels=jm.index, values=jm.values, hole=.66, sort=False,
                               marker=dict(colors=[A.WARNA[w] for w in jm.index], line=dict(color="#fff", width=3)),
                               textinfo="none",
                               hovertemplate="%{label}: <b>%{value:.2f} ribu jiwa</b> (%{percent})<extra></extra>"))
        fig.add_annotation(text=f"<b>{koma(f'{jm.sum():.0f}')}</b><br><span style='font-size:11px'>ribu jiwa</span>",
                           showarrow=False, font=dict(color=INK, size=20, family="Outfit"))
        fig.update_layout(title=f"Penduduk miskin, {lp('jml_miskin')}", hovermode="closest")
        fig = gaya(fig, 320)
        fig.update_layout(legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center", yanchor="top", font=dict(size=11.5)),
                          margin=dict(b=40))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with c2:
        idx = []
        for kd, nama in [("p0", "Kemiskinan"), ("tpt", "Pengangguran"), ("gini", "Gini")]:
            x = A.seri(df, kd, "DIY")
            x = x[x.periode.str.endswith("-03" if kd != "tpt" else "-08")]
            x = x[x.waktu >= 2019]
            idx.append(x.assign(wilayah=nama, nilai=x.nilai / x.nilai.iloc[0] * 100))
        fig = go.Figure()
        for (nama, gx), col in zip(pd.concat(idx).groupby("wilayah", sort=False), ["#257de0", "#f47230", "#00b894"]):
            fig.add_trace(go.Scatter(x=gx.waktu.round().astype(int), y=gx.nilai, name=nama, mode="lines+markers",
                                     line=dict(color=col, width=2.2, shape="spline"),
                                     marker=dict(size=7, line=dict(color="#fff", width=2)),
                                     hovertemplate="%{y:.1f}<extra>" + nama + "</extra>"))
        fig.add_hline(y=100, line=dict(color=INK2, dash="dot", width=1))
        fig.update_layout(title="Tren DIY (2019 = 100)")
        fig = gaya(fig, 320)
        fig.update_xaxes(tickvals=[2019, 2021, 2023, 2025], range=[2018.7, 2026.3])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with c3:
        wn = A.seri(df, "wisnus", "DIY")
        fig = go.Figure(go.Scatter(x=wn.periode.map(lambda p: A.label_periode(p)[:3]), y=wn.nilai / 1e3, mode="lines+markers",
                                   line=dict(color=UI.BIRU, width=2.2, shape="spline"), fill="tozeroy",
                                   fillcolor="rgba(29,78,137,0.12)", marker=dict(size=6, line=dict(color="#fff", width=1.5)),
                                   hovertemplate="%{x}: <b>%{y:,.0f} ribu</b> tamu domestik<extra></extra>"))
        fig.update_layout(title="Tamu hotel domestik 2025", yaxis_rangemode="tozero", yaxis_ticksuffix=" rb")
        _bln = wn.periode.map(lambda p: A.label_periode(p)[:3]).tolist()
        fig.update_xaxes(tickangle=0, tickfont=dict(size=10.5), tickvals=_bln[::2], ticktext=_bln[::2])
        st.plotly_chart(gaya(fig, 320, legend=False), width="stretch", config={"displayModeBar": False})

    # ---- baris 4: temuan otomatis sebagai kartu
    st.markdown(UI.bagian("Temuan utama dari data"), unsafe_allow_html=True)
    tem = A.narasi(df, T)

    def kartu_temuan(x: str) -> str:
        m = re.match(r"\*\*(.+?):\*\*\s*(.*)", x)
        tag, isi = (m.group(1), m.group(2)) if m else ("Sorotan", x)
        isi = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(isi))
        isi = isi[:1].upper() + isi[1:]
        return f"<div class='temuan'><span class='tg'>{html.escape(tag)}</span><p>{isi}</p></div>"

    for i in range(0, min(len(tem), 6), 3):
        for col, x in zip(st.columns(3, gap="medium"), tem[i:i + 3]):
            col.markdown(kartu_temuan(x), unsafe_allow_html=True)
        st.write("")
    if len(tem) > 6:
        with st.expander(f"Lihat {len(tem) - 6} temuan lainnya"):
            for x in tem[6:]:
                st.markdown(kartu_temuan(x), unsafe_allow_html=True)
                st.write("")

    # ---- baris 5: Jogja istimewa (foto budaya)
    st.markdown(UI.bagian("Jogja Istimewa"), unsafe_allow_html=True)
    _pus = [("kraton.jpg", "", "Pagelaran Kraton", "Pusat budaya dan sejarah Ngayogyakarta Hadiningrat."),
            ("ramayana.jpg", "", "Sendratari Ramayana", "Seni pertunjukan kawasan Prambanan, magnet wisata budaya."),
            ("keris.jpg", " terang", "Keris", "Pusaka Jawa, warisan budaya takbenda UNESCO (2008)."),
            ("topeng.jpg", " tp", "Topeng kayu", "Kerajinan khas, salah satunya sentra Bobung, Gunungkidul.")]
    for col, (f, kls, j, t) in zip(st.columns(4, gap="medium"), _pus):
        col.markdown(f"<div class='pusaka5{kls}' style=\"background-image:url('{TM.FOTO}/{f}')\"><div class='cap'>"
                     f"<b>{j}</b><span>{t}</span></div></div>", unsafe_allow_html=True)

# ================================================= KEMISKINAN & KETIMPANGAN
if hal == 1:
    kepala("Kemiskinan & Ketimpangan", "Tren semesteran, proyeksi menuju target satu digit, dan ketimpangan antarwilayah.")
    a, b = st.columns(2)
    with a:
        s = A.seri(df, "p0", ["DIY", "Indonesia"])
        fig = garis(s, "Persentase penduduk miskin DIY + proyeksi", "%")
        hist = A.seri(df, "p0", "DIY")
        hist = hist[hist.waktu >= 2021]
        pr = A.proyeksi_linear(hist.waktu.values, hist.nilai.values, 2029.2)
        fig.add_trace(go.Scatter(x=np.r_[pr.waktu, pr.waktu[::-1]], y=np.r_[pr.atas, pr.bawah[::-1]],
                                 fill="toself", fillcolor="rgba(243,214,138,0.12)", line=dict(width=0), mode="lines",
                                 name="Interval prediksi 80%", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=pr.waktu, y=pr.prediksi, name="Proyeksi tren", mode="lines",
                                 line=dict(color=TM.EMAS_TUA, width=2, dash="dot"),
                                 hovertemplate="Proyeksi: <b>%{y:.2f}%</b><extra></extra>"))
        fig.add_hline(y=10, line=dict(color=INK2, width=1, dash="dash"),
                      annotation_text="Target satu digit (10%)", annotation_position="bottom left",
                      annotation_font_color=INK2)
        st.plotly_chart(sumbu_tahun(fig, 2018, 2029), width="stretch")
        st.caption(f"Tren linear Mar 2021–Mar 2026 (titik semesteran): {pr.slope.iloc[0]*1:+.2f} pp/tahun. "
                   "Proyeksi adalah ekstrapolasi tren, bukan target resmi. Data 2018–2020 ditampilkan tetapi tidak dipakai untuk tren (guncangan pandemi). BPS tidak merilis data provinsi Sept 2023.")
    with b:
        s = A.seri(df, "gini", ["DIY", "Indonesia"])
        fig = garis(s, "Gini ratio: DIY vs nasional")
        fig.add_hrect(y0=0.4, y1=0.5, fillcolor="#b5452f", opacity=0.14, line_width=0,
                      annotation_text="≥ 0,40", annotation_position="top left", annotation_font_color=INK2)
        st.plotly_chart(sumbu_tahun(fig, 2018, 2026), width="stretch")
        st.caption("Ketimpangan DIY konsisten di atas nasional walau tren menurun sejak 2022.")
    a, b = st.columns(2)
    with a:
        kd = A.seri(df, "p0_kota", "DIY").assign(wilayah="Perkotaan")
        ds = A.seri(df, "p0_desa", "DIY").assign(wilayah="Perdesaan")
        s = pd.concat([kd, ds])
        fig = garis(s, "Kemiskinan perkotaan vs perdesaan DIY", "%")
        fig = sumbu_tahun(fig, 2019, 2026)
        st.plotly_chart(gaya(fig), width="stretch")
    with b:
        s = A.seri(df, "p0", A.KABKOTA)
        fig = garis(s, "Kemiskinan per kabupaten/kota (Maret)", "%")
        fig.add_hline(y=10, line=dict(color=INK2, width=1, dash="dash"))
        st.plotly_chart(sumbu_tahun(fig, 2018, 2026), width="stretch")
    a, b = st.columns(2)
    with a:
        fig = garis(A.seri(df, "gini", A.KABKOTA), "Gini ratio per kabupaten/kota (Maret)")
        st.plotly_chart(sumbu_tahun(fig, 2018, 2024), width="stretch")
        st.caption("Ketimpangan tertinggi justru di wilayah paling makmur (Kota Yogyakarta, Sleman).")
    with b:
        fig = garis(A.seri(df, "tpt", A.KABKOTA), "Tingkat pengangguran terbuka per kabupaten/kota (Agustus)", "%")
        st.plotly_chart(sumbu_tahun(fig, 2018, 2026), width="stretch")
        st.caption("Lonjakan 2020 (pandemi) paling tajam di Kota Yogyakarta, sektor jasa & pariwisata.")
    catatan_sumber(df, ["p0", "gini", "p0_kota", "p0_desa", "tpt"])

# ====================================================== KESENJANGAN WILAYAH
if hal == 2:
    kepala("Kesenjangan Wilayah", "Peta lima kabupaten/kota dan hubungan antar-indikator.")
    pilihan = {
        f"Kemiskinan (%) {lp('p0')}": ("p0", "%"), f"IPM {lp('ipm')}": ("ipm", ""),
        f"TPT (%) {lp('tpt')}": ("tpt", "%"), f"Gini ratio {lp('gini')}": ("gini", ""),
        f"Garis kemiskinan {lp('gk')} (ribu Rp/kapita)": ("gk", ""),
        f"UMK {lp('umk')} ÷ garis kemiskinan lokal (jiwa)": ("cakupan_upah", " jiwa"),
        f"Pertumbuhan ekonomi {lp('pertumbuhan')} (%)": ("pertumbuhan", "%"),
        f"PDRB per kapita ADHB {lp('pdrb_kapita')} (juta Rp)": ("pdrb_kapita", " jt"),
        "Investasi per kapita 2025 (juta Rp)": ("investasi_kapita", " jt"),
        "Hotel per 100 ribu penduduk 2025": ("hotel_per_100rb", ""),
        "Jumlah penduduk miskin (estimasi jiwa)": ("miskin_jiwa", " jiwa"),
    }
    k1, k2 = st.columns([1, 1])
    pilih = k1.selectbox("Indikator peta", list(pilihan))
    kol, suf = pilihan[pilih]
    data = T.reset_index(names="wilayah")
    a, b = st.columns([3, 2])
    with a:
        fig = peta(data, kol, suf)
        fig.update_layout(title=pilih)
        st.plotly_chart(gaya(fig, 460, legend=False), width="stretch")
    with b:
        d = data.sort_values(kol)
        fig = go.Figure(go.Bar(x=d[kol], y=d.wilayah, orientation="h",
                               marker_color=[A.WARNA[w] for w in d.wilayah],
                               texttemplate="%{x:,.2f}" + suf, textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}: <b>%{x:,.2f}" + suf + "</b><extra></extra>"))
        fig.update_layout(title="Peringkat", hovermode="closest", xaxis_range=[0, d[kol].max() * 1.3])
        st.plotly_chart(gaya(fig, 460, legend=False), width="stretch")
    st.markdown(UI.bagian("Hubungan antar-indikator"), unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.ipm], y=[r.p0], mode="markers+text", name=w, text=[w],
                                     textposition=POSISI_LABEL.get(w, "top center"),
                                     marker=dict(size=np.sqrt(r.penduduk) / 22, color=A.WARNA[w],
                                                 line=dict(color=TM.SURF, width=2)),
                                     hovertemplate=f"{w}<br>IPM %{{x:.2f}}<br>P0 %{{y:.2f}}%<br>"
                                                   f"Penduduk {r.penduduk:,.0f}<extra></extra>"))
        fig.update_layout(title="IPM vs kemiskinan (ukuran = penduduk)", hovermode="closest",
                          yaxis_range=[T.p0.min() - 2, T.p0.max() + 2.5], xaxis_range=[T.ipm.min() - 3, T.ipm.max() + 3],
                          xaxis_title=f"IPM {lp('ipm')}", yaxis_title=f"P0 {lp('p0')} (%)")
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    with b:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.tpt], y=[r.p0], mode="markers+text", name=w, text=[w],
                                     textposition={"Kulon Progo": "top right", "Gunungkidul": "bottom right"}.get(w, "top center"),
                                     marker=dict(size=14, color=A.WARNA[w], line=dict(color=TM.SURF, width=2)),
                                     hovertemplate=f"{w}<br>TPT %{{x:.2f}}%<br>P0 %{{y:.2f}}%<extra></extra>"))
        r = T[["p0", "tpt"]].corr().iloc[0, 1]
        fig.update_layout(title=f"Paradoks 'miskin tapi bekerja' (r = {r:.2f})", hovermode="closest",
                          yaxis_range=[T.p0.min() - 2, T.p0.max() + 2.5], xaxis_range=[T.tpt.min() - 0.8, T.tpt.max() + 0.8],
                          xaxis_title=f"TPT {lp('tpt')} (%)", yaxis_title=f"P0 {lp('p0')} (%)")
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    st.caption("n = 5 kab/kota: korelasi bersifat deskriptif, bukan kausal.")
    catatan_sumber(df, ["p0", "ipm", "tpt", "gini", "umk", "investasi", "hotel", "penduduk", "gk", "pertumbuhan", "pdrb_kapita"])

# ======================================================== INDEKS KERENTANAN
if hal == 3:
    kepala("Indeks Kerentanan Wilayah", "Gabungkan lima dimensi dengan bobot pilihan Anda untuk menentukan prioritas.")
    st.markdown("**Indeks Kerentanan Wilayah (IKW)** menggabungkan lima dimensi menjadi skor 0–100 "
                "(100 = paling rentan relatif terhadap kab/kota lain). Bobot bisa diubah untuk menguji "
                "kepekaan prioritas kebijakan.")
    cols = st.columns(len(A.KOMPONEN_IKW))
    bobot = {k: c.slider(k, 0, 5, 3 if k == "Kemiskinan (P0)" else 1, key=k) for k, c in zip(A.KOMPONEN_IKW, cols)}
    skor = A.indeks_kerentanan(T, bobot)
    a, b = st.columns([2, 3])
    with a:
        d = skor.reset_index(names="wilayah").sort_values("IKW")
        fig = go.Figure(go.Bar(x=d.IKW, y=d.wilayah, orientation="h", marker_color=[A.WARNA[w] for w in d.wilayah],
                               texttemplate="%{x:.1f}", textposition="outside",
                               hovertemplate="%{y}: <b>%{x:.1f}</b><extra></extra>"))
        fig.update_layout(title="Skor IKW (tertinggi = prioritas)", hovermode="closest", xaxis_range=[0, 110])
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    with b:
        m = skor.drop(columns="IKW")
        fig = go.Figure(go.Heatmap(z=m.values, x=[{"Kemiskinan (P0)": "Kemiskinan", "Pengangguran (TPT)": "TPT", "Daya tanggung upah rendah": "Upah<br>rendah",
                                      "Penurunan kemiskinan lambat": "Penurunan<br>lambat"}.get(c, c) for c in m.columns],
                                   customdata=np.array([list(m.columns)] * len(m.index)), y=m.index, zmin=0, zmax=100,
                                   colorscale=[[i / 6, c] for i, c in enumerate(TM.RAMP)],
                                   text=np.round(m.values, 0), texttemplate="%{text:.0f}",
                                   xgap=2, ygap=2, hovertemplate="%{y} · %{customdata}: <b>%{z:.0f}</b><extra></extra>"))
        fig.update_layout(title="Skor per dimensi (0 terbaik, 100 terburuk)", hovermode="closest")
        fig.update_xaxes(tickangle=0, tickfont=dict(size=11))
        fig.update_layout(margin=dict(b=50))
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    st.caption("Metode: normalisasi min-max antar 5 wilayah lalu rata-rata tertimbang (mengikuti pendekatan "
               "indeks komposit OECD/JRC Handbook). Karena relatif, skor 0 bukan berarti tanpa masalah.")
    with st.expander("Data masukan indeks"):
        st.dataframe(T.round(2), width="stretch")

# ================================================ EKONOMI, UPAH, PARIWISATA
if hal == 4:
    kepala("Ekonomi, Upah & Pariwisata", "Apakah pertumbuhan, upah, dan investasi menjangkau wilayah termiskin?")
    a, b = st.columns(2)
    with a:
        s = A.seri(df, "pertumbuhan", "DIY")
        fig = go.Figure(go.Bar(x=s.periode, y=s.nilai, marker_color=TM.BIRU, texttemplate="%{y:.2f}%",
                               textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}: <b>%{y:.2f}%</b><extra></extra>"))
        fig.update_layout(title="Pertumbuhan ekonomi DIY (tahunan)", hovermode="closest",
                          yaxis_range=[min(s.nilai.min() - 1, 0), s.nilai.max() + 1])
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    with b:
        q = A.seri(df, "pdrb_adhk_q", "DIY").copy()
        q["tw"] = q.periode.str[-2:]
        q["tahun"] = q.periode.str[:4]
        pv = q.pivot(index="tw", columns="tahun", values="nilai")
        yoy = (pv["2025"] / pv["2024"] - 1) * 100
        fig = go.Figure(go.Bar(x=[f"Tw{t[-1]} 2025" for t in yoy.index], y=yoy.values, marker_color=TM.BIRU,
                               texttemplate="%{y:.2f}%", textposition="outside",
                               hovertemplate="%{x}: <b>%{y:.2f}%</b> (y-on-y)<extra></extra>"))
        fig.update_layout(title="Pertumbuhan triwulanan 2025 (y-on-y)",
                          hovermode="closest", yaxis_range=[0, 7])
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    a, b = st.columns(2)
    with a:
        fig = garis(A.seri(df, "pertumbuhan", A.KABKOTA), "Pertumbuhan ekonomi per kabupaten/kota", "%")
        fig.add_hline(y=0, line=dict(color=INK2, width=1))
        st.plotly_chart(sumbu_tahun(fig, 2018, 2025), width="stretch")
    with b:
        u = T.reset_index(names="wilayah")
        fig = go.Figure()
        fig.add_trace(go.Bar(x=u.wilayah, y=u.umk / 1e6, name="UMK", marker_color="#257de0",
                             marker_line=dict(color=TM.SURF, width=2),
                             hovertemplate="%{x}: UMK <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.add_trace(go.Bar(x=u.wilayah, y=u.upah_buruh / 1e6, name="Rata-rata upah buruh", marker_color="#f47230",
                             marker_line=dict(color=TM.SURF, width=2),
                             hovertemplate="%{x}: upah rata-rata <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.add_trace(go.Scatter(x=u.wilayah, y=u.gk * 4 / 1e3, name="4 × garis kemiskinan lokal", mode="markers",
                                 marker=dict(symbol="line-ew", size=40, line=dict(width=3, color=TM.BIRU_TUA)),
                                 hovertemplate="%{x}: 4×GK <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.update_layout(title=f"UMK {lp('umk')} vs upah buruh vs 4× garis kemiskinan (jt Rp)",
                          barmode="group", hovermode="closest")
        st.plotly_chart(gaya(fig), width="stretch")
    a, b = st.columns(2)
    with a:
        d = T.reset_index(names="wilayah").sort_values("cakupan_upah")
        fig = go.Figure(go.Bar(x=d.wilayah, y=d.cakupan_upah, marker_color=[A.WARNA[w] for w in d.wilayah],
                               texttemplate="%{y:.2f}", textposition="outside",
                               hovertemplate="%{x}: UMK 2026 = <b>%{y:.2f}×</b> garis kemiskinan<extra></extra>"))
        fig.add_hline(y=4, line=dict(color=INK2, dash="dash", width=1),
                      annotation_text="ilustrasi: rumah tangga 4 jiwa", annotation_position="top left",
                      annotation_font_color=INK2, annotation_bgcolor="rgba(255,255,255,0.9)")
        fig.update_layout(title=f"Daya tanggung UMK {lp('umk')} (× garis kemiskinan lokal)",
                          hovermode="closest", yaxis_range=[0, 5])
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
        st.caption(f"UMK ÷ garis kemiskinan masing-masing kab/kota ({lp('gk')}). "
                   "Garis 4 jiwa hanya ilustrasi, bukan rata-rata ART resmi.")
    with b:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.investasi_kapita], y=[r.p0], mode="markers+text", text=[w],
                                     textposition=POSISI_LABEL.get(w, "top center"), name=w,
                                     marker=dict(size=14, color=A.WARNA[w], line=dict(color=TM.SURF, width=2)),
                                     hovertemplate=f"{w}<br>Investasi/kapita Rp%{{x:.2f}} jt<br>P0 %{{y:.2f}}%<extra></extra>"))
        fig.update_layout(title="Investasi per kapita 2025 vs kemiskinan",
                          hovermode="closest", xaxis_range=[-0.5, T.investasi_kapita.max() * 1.25],
                          yaxis_range=[T.p0.min() - 1.5, T.p0.max() + 2], xaxis_title="Investasi per kapita (juta Rp)", yaxis_title="P0 (%)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    a, b = st.columns(2)
    with a:
        wn = A.seri(df, "wisnus", "DIY")
        wm = A.seri(df, "wisman", "DIY")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=wn.periode.map(A.label_periode), y=wn.nilai / 1e3, name="Domestik",
                                 line=dict(color=TM.BIRU, width=2), mode="lines+markers",
                                 marker=dict(size=8, line=dict(color=TM.SURF, width=2)),
                                 hovertemplate="%{x}: <b>%{y:,.0f} rb</b><extra>Domestik</extra>"))
        fig.update_layout(title="Tamu domestik menginap di hotel DIY 2025 (ribu orang)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    with b:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=wm.periode.map(A.label_periode), y=wm.nilai / 1e3, name="Asing",
                                 line=dict(color="#f47230", width=2), mode="lines+markers",
                                 marker=dict(size=8, line=dict(color=TM.SURF, width=2)),
                                 hovertemplate="%{x}: <b>%{y:,.1f} rb</b><extra>Asing</extra>"))
        fig.update_layout(title="Tamu asing menginap di hotel DIY 2025 (ribu orang)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    st.caption("Dua grafik terpisah karena skala berbeda jauh (tanpa sumbu ganda).")
    catatan_sumber(df, ["pertumbuhan", "pdrb_adhk_q", "umk", "upah_buruh", "gk", "investasi", "wisnus", "wisman"])

# ======================================================= SIMULASI KEBIJAKAN
if hal == 5:
    kepala("Simulasi Kebijakan", "Kapan setiap wilayah menembus kemiskinan satu digit?")
    st.markdown("**Kapan setiap wilayah menembus kemiskinan satu digit?** Geser percepatan penurunan "
                "kemiskinan (tambahan poin persen per tahun di atas tren Maret 2021–Maret 2026) untuk melihat dampaknya.")
    k1, k2 = st.columns(2)
    tambah = k1.slider("Percepatan penurunan (pp/tahun)", 0.0, 1.5, 0.0, 0.1)
    target = k2.slider("Target kemiskinan (%)", 5.0, 10.0, 10.0, 0.5)
    hasil, fig = [], go.Figure()
    pp = A.periode_terbaru(df, "p0")
    th0 = A.periode_ke_waktu(pp)
    for w, r in T.iterrows():
        laju = r.laju_p0 - tambah
        th = A.tahun_capai(r.p0, laju, target, th0)
        xs = np.arange(th0, 2036, 0.25)
        ys = np.maximum(r.p0 + laju * (xs - th0), 0)
        fig.add_trace(go.Scatter(x=xs, y=ys, name=w, line=dict(color=A.WARNA[w], width=2),
                                 hovertemplate="%{x:.0f}: <b>%{y:.2f}%</b><extra>" + w + "</extra>"))
        hasil.append(dict(Wilayah=w, **{f"P0 {A.label_periode(pp)}": r.p0, "Laju tren (pp/th)": round(r.laju_p0, 2),
                                        "Laju simulasi (pp/th)": round(laju, 2),
                                        "Tahun capai target": "sudah" if th == th0 else (str(int(np.ceil(th))) if th else "tidak")}))
    fig.add_hline(y=target, line=dict(color=INK2, dash="dash", width=1), annotation_text=f"target {target}%")
    fig.update_layout(title="Lintasan kemiskinan hasil simulasi")
    a, b = st.columns([3, 2])
    a.plotly_chart(sumbu_tahun(gaya(fig, 400), 2026, 2035), width="stretch")
    b.dataframe(pd.DataFrame(hasil), hide_index=True, width="stretch")
    b.caption("Simulasi deterministik sederhana (laju linier). Gunakan sebagai alat diskusi skenario, bukan prediksi resmi.")

# ======================================================= DATA & METODOLOGI
if hal == 6:
    kepala("Data & Metodologi", "Setiap angka punya sumber, tautan, dan tingkat keandalan.")
    st.markdown(UI.bagian("Silsilah data (data lineage)"), unsafe_allow_html=True)
    st.markdown("Setiap angka ditautkan ke sumbernya. **bps_primer** = rilis BPS langsung; "
                "**dokumen_resmi_pemda** = dokumen Pemda DIY yang mengutip BPS; **sekunder_kutip_bps** = media/portal "
                "data yang mengutip BPS (perlu diverifikasi ulang ke tabel BPS); **non_bps** = data administratif.")
    ringkas = df.groupby("jenis").size().rename("jumlah angka").reset_index()
    c = st.columns(len(ringkas))
    for col, r in zip(c, ringkas.itertuples()):
        col.metric(r.jenis, r._2)
    t = df[["tema", "nama", "wilayah", "periode", "nilai", "satuan", "sdg", "jenis", "nama_sumber", "url", "catatan"]]
    tema = st.multiselect("Filter tema", sorted(t.tema.dropna().unique()))
    if tema:
        t = t[t.tema.isin(tema)]
    st.dataframe(t, hide_index=True, width="stretch",
                 column_config={"url": st.column_config.LinkColumn("tautan")})
    st.download_button("Unduh data (CSV)", t.to_csv(index=False).encode("utf-8"), "indikator_diy.csv", "text/csv")
    st.markdown(UI.bagian("Keterkaitan dengan SDGs"), unsafe_allow_html=True)
    st.dataframe(pd.read_csv(A.DATA / "meta_indikator.csv")[["nama", "satuan", "sdg", "tema"]],
                 hide_index=True, width="stretch")
