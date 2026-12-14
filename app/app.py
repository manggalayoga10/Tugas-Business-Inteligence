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

st.set_page_config(page_title="Jogja Inklusif · Dashboard Pembangunan DIY", page_icon="🏯", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(TM.CSS, unsafe_allow_html=True)
st.markdown(TM.CSS2, unsafe_allow_html=True)
st.markdown(TM.CSS3, unsafe_allow_html=True)
st.markdown(TM.CSS4, unsafe_allow_html=True)
# animasi pembuka "Sugeng Rawuh": sekali per sesi; ?intro=0 untuk melewati (dipakai halaman Vercel)
if "rawuh" not in st.session_state:
    st.session_state.rawuh = True
    if st.query_params.get("intro") != "0":
        st.markdown(TM.INTRO, unsafe_allow_html=True)
A.WARNA.update(TM.WARNA_KAB)

INK, INK2, GRID = TM.INK, TM.INK2, TM.GRID
FONT = dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=INK, size=13)


def gaya(fig: go.Figure, tinggi: int = 360, legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=40, b=10), font=FONT, separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=TM.BIRU, font=dict(color=INK, family="Outfit, Plus Jakarta Sans, sans-serif")),
        showlegend=legend, legend=dict(orientation="h", y=-0.18, x=0, font=dict(color=INK2)),
        title=dict(font=dict(size=18, color=TM.EMAS_MUDA, family="Cormorant Garamond, serif"), x=0, xanchor="left"),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(19,41,75,0.22)", tickfont=dict(color=INK2), title_font=dict(color=INK2))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    judul_ = fig.layout.title.text
    if judul_:  # judul grafik dijadikan "kartu" kecil berlatar, senada dengan judul bagian
        fig.update_layout(title=None, margin=dict(t=56))
        fig.add_annotation(name="judul", xref="paper", yref="paper", x=0, y=1, yshift=14, xanchor="left", yanchor="bottom",
                           showarrow=False, align="left", borderpad=7, bgcolor="#eef4fb",
                           bordercolor="rgba(168,120,28,0.55)", borderwidth=1,
                           text=f"<span style='color:{TM.EMAS_TUA}'>◆</span>  {judul_}",
                           font=dict(size=16, color=TM.BIRU_TUA, family="Cormorant Garamond, serif"))
    if any(a.name == "judul" for a in fig.layout.annotations):
        fig.update_layout(margin=dict(t=56))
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
    fig.update_xaxes(tickvals=list(range(a, b + 1)), ticktext=[str(y) for y in range(a, b + 1)])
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

HALAMAN = ["🏯  Pendhapa · Ringkasan", "📉  Kemiskinan & Ketimpangan", "🗺️  Kesenjangan Wilayah",
           "🧭  Indeks Kerentanan", "💼  Ekonomi, Upah & Wisata", "🧪  Simulasi Kebijakan", "📜  Data & Metodologi"]
if "nav" not in st.session_state:
    st.session_state.nav = HALAMAN[0]


def ke(i: int) -> None:
    st.session_state.nav = HALAMAN[i]


with st.sidebar:
    st.markdown("<div class='menu-lbl'>MENU UTAMA</div>", unsafe_allow_html=True)
    hal = HALAMAN.index(st.radio("Navigasi", HALAMAN, key="nav", label_visibility="collapsed"))
    st.markdown("""<div class='menu-lbl' style='margin-top:18px'>TAUTAN PENTING</div><div class='tautan'>
      <a href='https://yogyakarta.bps.go.id' target='_blank'>📊 BPS Provinsi D.I. Yogyakarta</a>
      <a href='https://webapi.bps.go.id/developer/' target='_blank'>🔗 BPS WebAPI</a>
      <a href='https://github.com/manggalayoga10/Tugas-Business-Inteligence' target='_blank'>💻 Kode & data (GitHub)</a>
      </div>""", unsafe_allow_html=True)
    st.markdown(f"""<div class='istimewa'><img src='{TM.FOTO}/gunungan.png' alt='gunungan'><div class='t'>Yogyakarta<br>Istimewa</div>
      <div class='aksara' style='font-family:Noto Sans Javanese;color:{TM.EMAS}'>ꦔꦪꦺꦴꦒꦾꦏꦂꦠ</div>
      <div class='s'>Hamemayu Hayuning Bawana</div></div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- top bar
_wib = datetime.now(timezone(timedelta(hours=7)))
_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"][_wib.weekday()]
_pasaran = ["Legi", "Pahing", "Pon", "Wage", "Kliwon"][((_wib.date() - date(1900, 1, 1)).days + 1) % 5]  # 17-08-1945 = Jumat Legi
_bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
          "Oktober", "November", "Desember"]
_tgl = f"{_hari} {_pasaran}, {_wib.day} {_bulan[_wib.month - 1]} {_wib.year}"
st.markdown(f"""<div class='topbar'><div class='lg'>{TM.GUNUNGAN}</div>
  <div><div class='t1'>JOGJA INKLUSIF</div><div class='t2'>Dashboard Wilayah &amp; Statistik Pembangunan D.I. Yogyakarta</div>
  <div class='t3'>Hamemayu Hayuning Bawana</div></div>
  <div class='kanan'><b>{_tgl}</b>Data: BPS Provinsi D.I. Yogyakarta<br>
  <span class='badge-tugas'>Proyek Tugas Business Intelligence · bukan produk resmi Pemda</span></div></div>""",
            unsafe_allow_html=True)

# ticker warta (temuan otomatis + rilis data terbaru)
_rilis = [f"Rilis BPS: kemiskinan DIY {A.label_periode(A.terakhir(df, 'p0', 'DIY').periode)} "
          f"{A.terakhir(df, 'p0', 'DIY').nilai:.2f}%".replace(".", ","),
          f"Rilis BPS: TPT kab/kota {lp('tpt')} tersedia", f"Rilis BPS: IPM kab/kota {lp('ipm')} tersedia"]
_kabar = _rilis + [re.sub(r"\*\*(.+?)\*\*", r"\1", x) for x in A.narasi(df, T)]
st.markdown("<div class='ticker'><div class='lbl'>📢 WARTA TERKINI</div><div class='jalan'><div class='isi'>"
            + "".join(f"<span><i>◆</i>{html.escape(k)}</span>" for k in _kabar) + "</div></div></div>",
            unsafe_allow_html=True)


def koma(x) -> str:
    """Desimal gaya Indonesia: 9.70 -> 9,70."""
    return re.sub(r"(\d)\.(\d)", r"\1,\2", str(x))


def kepala(judul_: str, sub: str) -> None:
    st.markdown(f"<div class='kepala'>{TM.ORNAMEN}<div><h3>{html.escape(judul_)}</h3><p>{sub}</p></div></div>",
                unsafe_allow_html=True)


def kartu_kpi(label: str, per: str, nilai: str, delta: str, arah: str, warna: tuple, seri_: list) -> str:
    c1, c2, c3 = warna
    return (f"<div class='kpi' style='--c1:{c1};--c2:{c2};--c3:{c3}'><div class='lbl'>{label}</div>"
            f"<div class='per'>{per}</div><div class='val'>{nilai}</div><div class='dl {arah}'>{delta}</div>"
            f"<div class='spark'>{TM.sparkline(seri_, c2)}</div></div>")


def arah_delta(d: float, naik_baik: bool) -> tuple[str, str]:
    if d == 0:
        return "•", ""
    naik = d > 0
    kelas = ("naik" if naik else "turun") + ("-baik" if naik == naik_baik else "-buruk")
    return ("▲" if naik else "▼"), kelas


# ============================================================ RINGKASAN
if hal == 0:
    p0, p0b = A.terakhir(df, "p0", "DIY"), A.sebelumnya(df, "p0", "DIY")
    g, gb = A.terakhir(df, "gini", "DIY"), A.sebelumnya(df, "gini", "DIY")
    ipm, ipmb = A.terakhir(df, "ipm", "DIY"), A.sebelumnya(df, "ipm", "DIY")
    _t = A.seri(df, "tpt", "DIY")
    _t = _t[_t.periode.str.endswith("-08")]  # bandingkan Agustus ke Agustus
    tpt, tptb = _t.iloc[-1], _t.iloc[-2]
    pe = A.terakhir(df, "pertumbuhan", "DIY")
    pek = A.terakhir(df, "pdrb_kapita", "DIY")
    jam = _wib.hour
    salam = ("Sugeng Enjing", "ꦱꦸꦒꦼꦁꦌꦚ꧀ꦗꦶꦁ") if 4 <= jam < 11 else ("Sugeng Siang", "ꦱꦸꦒꦼꦁꦱꦶꦪꦁ") if jam < 15 \
        else ("Sugeng Sonten", "ꦱꦸꦒꦼꦁꦱꦺꦴꦤ꧀ꦠꦼꦤ꧀") if jam < 18 else ("Sugeng Dalu", "ꦱꦸꦒꦼꦁꦢꦭꦸ")
    sud = "".join(f"<div class='sudut {k}'></div>" for k in ("tl", "tr", "bl", "br"))
    kiri, kanan = st.columns([2.45, 1])
    kiri.markdown(f"""<div class='hero2 foto'>{sud}
      <div class='teks'><h1>Dashboard Wilayah<br>D.I. Yogyakarta</h1>
      <div class='s1'>Statistik pembangunan inklusif lima kabupaten/kota berbasis data resmi BPS</div>
      <div class='s2'>Nguri-uri kabudayan, mbangun Ngayogyakarta ingkang istimewa</div>
      <div style='margin-top:10px'><span class='pill'>BPS 2018–2026</span><span class='pill'>{len(df):,} titik data</span></div></div></div>""", unsafe_allow_html=True)
    kanan.markdown(f"""<div class='salam2'><div class='tgl'>{_tgl} · Yogyakarta</div>
      <div class='sg'>{salam[0]}</div><div class='aks'>{salam[1]}</div>
      <div class='ket'>Kemiskinan DIY kini <b>{p0.nilai:.2f}%</b>, pertama kali satu digit dalam seri BPS 2018–2026.</div>
      <div class='topeng'></div><div class='segel'>{TM.SEGEL}</div></div>""", unsafe_allow_html=True)
    st.write("")

    pend = A.seri(df, "penduduk", A.KABKOTA)
    wis = A.seri(df, "wisnus", "DIY").nilai.sum() + A.seri(df, "wisman", "DIY").nilai.sum()
    d1, k1 = arah_delta(p0.nilai - p0b.nilai, False)
    d3, k3 = arah_delta(ipm.nilai - ipmb.nilai, True)

    def kpi2(ik: str, label: str, nilai: str, satuan: str, delta: str, kelas: str, per: str) -> str:
        return (f"<div class='kpi2'><div class='ik'>{TM.IKON[ik]}</div><div><div class='lbl'>{label}</div>"
                f"<div class='val'>{nilai} <small>{satuan}</small></div><div class='dl {kelas}'>{delta}</div>"
                f"<div class='per'>{per}</div></div></div>")

    kartu = [
        kpi2("penduduk", "Total Penduduk", f"{pend.nilai.sum() / 1e6:.2f}".replace(".", ","), "juta jiwa",
             f"{pend.nilai.sum():,.0f} jiwa · 5 kab/kota".replace(",", "."), "", "Dukcapil, 31 Des 2025"),
        kpi2("lumbung", "Penduduk Miskin", f"{p0.nilai:.2f}".replace(".", ","), "%",
             f"{d1} {abs(p0.nilai - p0b.nilai):.2f} pp vs {A.label_periode(p0b.periode)}".replace(".", ","), k1,
             f"{A.terakhir(df, 'jml_miskin', 'DIY').nilai:,.2f} ribu jiwa · {A.label_periode(p0.periode)}".replace(",", "X").replace(".", ",").replace("X", ".")),
        kpi2("blangkon", "Indeks Pembangunan Manusia", f"{ipm.nilai:.2f}".replace(".", ","), "",
             f"{d3} {abs(ipm.nilai - ipmb.nilai):.2f} vs {ipmb.periode}".replace(".", ","), k3, f"Kategori sangat tinggi · {ipm.periode}"),
        kpi2("topeng", "Tamu Hotel (Wisatawan)", f"{wis / 1e6:.2f}".replace(".", ","), "juta",
             "puncak Des · lembah Mar", "", "Hotel bintang & nonbintang, 2025"),
    ]
    for col, k in zip(st.columns(4), kartu):
        col.markdown(k, unsafe_allow_html=True)
    st.write("")

    c1, c2, c3 = st.columns([1.15, 1.15, 1])
    with c1:
        jm = A.nilai_kab(df, "jml_miskin")
        fig = go.Figure(go.Pie(labels=jm.index, values=jm.values, hole=.62, sort=False,
                               marker=dict(colors=[A.WARNA[w] for w in jm.index], line=dict(color=TM.SURF, width=3)),
                               textinfo="percent", textfont=dict(color="#0b1730", size=12),
                               hovertemplate="%{label}: <b>%{value:.2f} ribu jiwa</b> (%{percent})<extra></extra>"))
        fig.add_annotation(text=f"<b>{jm.sum():.0f}</b><br>ribu jiwa", showarrow=False,
                           font=dict(color=TM.BIRU_TUA, size=17, family="Outfit"))
        fig.update_layout(title=f"Sebaran penduduk miskin ({lp('jml_miskin')})",
                          legend=dict(orientation="h", y=-0.08, x=0), hovermode="closest")
        st.plotly_chart(gaya(fig, 330), width="stretch")
    with c2.container(border=True):
        st.markdown(TM.judul("Linimasa capaian data"), unsafe_allow_html=True)
        g_s = A.seri(df, "gini", "DIY")
        lini = [
            (f"Kemiskinan DIY {p0.nilai:.2f}%", A.label_periode(p0.periode), "Satu digit"),
            (f"Kemiskinan Gunungkidul {T.p0['Gunungkidul']:.2f}%", lp("p0"), "Prioritas"),
            (f"TPT DIY {tpt.nilai:.2f}%", A.label_periode(tpt.periode), "Sakernas"),
            (f"IPM DIY {ipm.nilai:.2f}", ipm.periode, "Sangat tinggi"),
            (f"Gini DIY {g_s.iloc[-1].nilai:.3f}", A.label_periode(g_s.iloc[-1].periode), "Ketimpangan"),
        ]
        st.markdown("<div class='lini'>" + "".join(
            f"<div class='it'><div><div class='j'>{koma(j)}</div><div class='w'>{w}</div></div><div class='tag'>{t}</div></div>"
            for j, w, t in lini) + "</div>", unsafe_allow_html=True)
    with c3.container(border=True):
        st.markdown(TM.judul("Peringatan dini"), unsafe_allow_html=True)
        ew = A.peringatan_dini(df, T)
        ew = ew[ew.Status.str.contains("Kritis|Waspada")].head(5)
        st.markdown("".join(
            f"<div class='sinyal'><div class='ik'>{r.Status.split()[0]}</div><div><div class='t'>{r.Wilayah}</div>"
            f"<div class='s'>{r.Indikator}: {koma(r.Nilai)} · {r.Status.split(' ', 1)[1]}</div></div></div>"
            for r in ew.itertuples()), unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.15, 1.15, 1])
    with c1:
        wn = A.seri(df, "wisnus", "DIY")
        fig = go.Figure(go.Bar(x=wn.periode.map(lambda p: A.label_periode(p)[:3]), y=wn.nilai / 1e3, cliponaxis=False,
                               marker_color=TM.BIRU, marker_line=dict(color=TM.SURF, width=2),
                               hovertemplate="%{x}: <b>%{y:,.0f} rb</b> tamu domestik<extra></extra>"))
        fig.update_layout(title="Tamu domestik per bulan, 2025 (ribu)", hovermode="closest")
        fig.update_xaxes(tickangle=0, tickfont=dict(size=10))
        st.plotly_chart(gaya(fig, 300, legend=False), width="stretch")
    with c2.container(border=True):
        st.markdown(TM.judul("Aksi cepat"), unsafe_allow_html=True)
        aksi = [("🗺️ Peta wilayah", 2), ("🧭 Indeks rentan", 3), ("🧪 Simulasi", 5),
                ("📉 Kemiskinan", 1), ("💼 Upah & wisata", 4), ("📜 Sumber data", 6)]
        for baris in (aksi[:2], aksi[2:4], aksi[4:]):
            for col, (lbl, i) in zip(st.columns(2), baris):
                col.button(lbl, key=f"aksi{i}", on_click=ke, args=(i,))
    with c3:
        idx = []
        for kode, nama in [("p0", "Kemiskinan"), ("tpt", "Pengangguran"), ("gini", "Gini")]:
            x = A.seri(df, kode, "DIY")
            x = x[x.periode.str.endswith("-03" if kode != "tpt" else "-08")]
            x = x[x.waktu >= 2019]
            idx.append(x.assign(wilayah=nama, nilai=x.nilai / x.nilai.iloc[0] * 100))
        fig = go.Figure()
        for (nama, gx), col in zip(pd.concat(idx).groupby("wilayah", sort=False), ["#257de0", "#f47230", "#00b894"]):
            fig.add_trace(go.Scatter(x=gx.waktu, y=gx.nilai, name=nama, mode="lines+markers", line=dict(color=col, width=2),
                                     marker=dict(size=7, line=dict(color=TM.SURF, width=2)),
                                     hovertemplate="%{y:.1f}<extra>" + nama + "</extra>"))
        fig.add_hline(y=100, line=dict(color=INK2, dash="dot", width=1))
        fig.update_layout(title="Kinerja (indeks 2019 = 100)")
        fig = gaya(fig, 300)
        fig.update_layout(legend=dict(orientation="h", y=-0.15, x=0))
        fig.update_xaxes(tickvals=[2019, 2021, 2023, 2025], ticktext=["2019", "2021", "2023", "2025"])
        st.plotly_chart(fig, width="stretch")

    st.markdown(TM.judul("Pusaka budaya Ngayogyakarta"), unsafe_allow_html=True)
    _pus = [
        ("ramayana.jpg", "", "Sendratari Ramayana", "Seni pertunjukan kawasan Prambanan, magnet wisata budaya. "
         "Tamu hotel DIY 2025: " + f"{wis / 1e6:.2f}".replace(".", ",") + " juta."),
        ("keris.jpg", " terang", "Keris", "Pusaka Jawa, warisan budaya takbenda UNESCO (2008)."),
        ("topeng.jpg", " tp", "Topeng kayu", "Kerajinan khas, salah satunya sentra topeng batik Bobung, Gunungkidul."),
    ]
    for col, (f, kls, j, t) in zip(st.columns(3), _pus):
        col.markdown(f"<div class='pusaka{kls}' style=\"background-image:url('{TM.FOTO}/{f}')\"><div class='cap'>"
                     f"<b>{j}</b><span>{t}</span></div></div>", unsafe_allow_html=True)
    st.write("")

    with st.container(border=True):
        st.markdown(TM.judul("Temuan otomatis"), unsafe_allow_html=True)
        st.caption("Ditulis oleh aturan analitik dari data, sehingga ikut berubah saat data BPS diperbarui.")
        st.markdown("<ul class='insight'>" + "".join(
            "<li>" + re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(x)) + "</li>"
            for x in A.narasi(df, T)) + "</ul>", unsafe_allow_html=True)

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
                      annotation_text="Target satu digit (10%)", annotation_font_color=INK2)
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
    st.markdown(TM.judul("Hubungan antar-indikator"), unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.ipm], y=[r.p0], mode="markers+text", name=w, text=[w],
                                     textposition="top center",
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
        fig = go.Figure(go.Heatmap(z=m.values, x=m.columns, y=m.index, zmin=0, zmax=100,
                                   colorscale=[[i / 6, c] for i, c in enumerate(TM.RAMP)],
                                   text=np.round(m.values, 0), texttemplate="%{text:.0f}",
                                   xgap=2, ygap=2, hovertemplate="%{y} · %{x}: <b>%{z:.0f}</b><extra></extra>"))
        fig.update_layout(title="Skor per dimensi (0 terbaik, 100 terburuk)", hovermode="closest")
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
                      annotation_font_color=INK2)
        fig.update_layout(title=f"Daya tanggung UMK {lp('umk')} (× garis kemiskinan lokal)",
                          hovermode="closest", yaxis_range=[0, 5])
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
        st.caption(f"UMK ÷ garis kemiskinan masing-masing kab/kota ({lp('gk')}). "
                   "Garis 4 jiwa hanya ilustrasi, bukan rata-rata ART resmi.")
    with b:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.investasi_kapita], y=[r.p0], mode="markers+text", text=[w],
                                     textposition="top center", name=w,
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
                "kemiskinan (tambahan poin persen per tahun di atas tren 2021–2025) untuk melihat dampaknya.")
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
    st.markdown(TM.judul("Silsilah data (data lineage)"), unsafe_allow_html=True)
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
    st.markdown(TM.judul("Keterkaitan dengan SDGs"), unsafe_allow_html=True)
    st.dataframe(pd.read_csv(A.DATA / "meta_indikator.csv")[["nama", "satuan", "sdg", "tema"]],
                 hide_index=True, width="stretch")
