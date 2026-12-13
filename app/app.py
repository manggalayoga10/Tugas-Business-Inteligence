"""Dashboard Pembangunan Inklusif D.I. Yogyakarta (data BPS).

Jalankan:  streamlit run app/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import analytics as A  # noqa: E402

st.set_page_config(page_title="Dashboard Pembangunan Inklusif DIY", page_icon="📊", layout="wide")

INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
FONT = dict(family="Inter, Segoe UI, sans-serif", color=INK, size=13)


def gaya(fig: go.Figure, tinggi: int = 360, legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=40, b=10), font=FONT,
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", hovermode="x unified",
        showlegend=legend, legend=dict(orientation="h", y=-0.18, x=0, font=dict(color=INK2)),
        title=dict(font=dict(size=15, color=INK), x=0, xanchor="left"),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    return fig


def garis(df: pd.DataFrame, judul: str, ysuf: str = "", tinggi: int = 360, titik=True) -> go.Figure:
    fig = go.Figure()
    for w, g in df.groupby("wilayah", sort=False):
        dash = "dash" if w == "Indonesia" else "solid"
        fig.add_trace(go.Scatter(
            x=g.waktu, y=g.nilai, name=w, mode="lines+markers" if titik else "lines",
            line=dict(color=A.WARNA.get(w, INK), width=2, dash=dash),
            marker=dict(size=8, line=dict(color="#ffffff", width=2)),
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


RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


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
                                     fillcolor=RAMP[idx], line=dict(color="#ffffff", width=2),
                                     name=w, showlegend=False, hoveron="fills",
                                     text=f"{w}: {v[w]:,.2f}{suf}", hoverinfo="text"))
        ring = np.array(max(polys, key=lambda p: len(p[0]))[0])
        cx, cy = ring[:, 0].mean(), ring[:, 1].mean()
        teks = f"<b>{w}</b><br>{v[w]:,.2f}{suf}"
        if w == "Kota Yogyakarta":  # wilayah kecil: label di luar dengan penunjuk
            fig.add_annotation(x=cx, y=cy, text=teks, showarrow=True, ax=150, ay=-70, arrowcolor=INK2,
                               font=dict(color=INK, size=12), bgcolor="rgba(255,255,255,0.85)")
        else:
            dy = 0.04 if w == "Sleman" else 0
            fig.add_annotation(x=cx, y=cy + dy, showarrow=False, text=teks,
                               font=dict(color="#ffffff" if idx >= 3 else INK, size=12))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    fig.update_layout(hovermode="closest")
    return fig


def kpi(kol, label: str, nilai: str, delta: str | None = None, warna_delta: str = "normal", bantu: str = ""):
    kol.metric(label, nilai, delta, delta_color=warna_delta, help=bantu)


# ------------------------------------------------------------------ data
df = A.muat()
T = A.tabel_kab(df)
geo = A.geojson()


def lp(kode: str) -> str:
    """Label periode terbaru yang lengkap untuk 5 kab/kota."""
    return A.label_periode(A.periode_terbaru(df, kode))

st.title("Dashboard Pembangunan Inklusif D.I. Yogyakarta")
st.markdown(
    "Dari **serapan anggaran** ke **dampak pembangunan**: kemiskinan, ketimpangan, modal manusia, "
    "pekerjaan, upah, dan pariwisata per kabupaten/kota, dilengkapi proyeksi, indeks kerentanan, "
    "dan peringatan dini. Data: BPS (dan dokumen resmi Pemda yang mengutip BPS)."
)

tab = st.tabs(["🏠 Ringkasan", "📉 Kemiskinan & Ketimpangan", "🗺️ Kesenjangan Wilayah",
               "🧭 Indeks Kerentanan", "💼 Ekonomi, Upah & Pariwisata", "🧪 Simulasi Kebijakan",
               "📚 Data & Metodologi"])

# ============================================================ RINGKASAN
with tab[0]:
    p0, p0b = A.terakhir(df, "p0", "DIY"), A.sebelumnya(df, "p0", "DIY")
    g, gb = A.terakhir(df, "gini", "DIY"), A.sebelumnya(df, "gini", "DIY")
    ipm, ipmb = A.terakhir(df, "ipm", "DIY"), A.sebelumnya(df, "ipm", "DIY")
    _t = A.seri(df, "tpt", "DIY")
    _t = _t[_t.periode.str.endswith("-08")]  # bandingkan Agustus ke Agustus
    tpt, tptb = _t.iloc[-1], _t.iloc[-2]
    pe = A.terakhir(df, "pertumbuhan", "DIY")
    pek = A.terakhir(df, "pdrb_kapita", "DIY")
    c = st.columns(6)
    kpi(c[0], f"Kemiskinan ({A.label_periode(p0.periode)})", f"{p0.nilai:.2f}%",
        f"{p0.nilai - p0b.nilai:+.2f} pp", "inverse", "Persentase penduduk miskin (P0)")
    kpi(c[1], f"Gini ratio ({A.label_periode(g.periode)})", f"{g.nilai:.3f}", f"{g.nilai - gb.nilai:+.3f}", "inverse")
    kpi(c[2], f"IPM ({ipm.periode})", f"{ipm.nilai:.2f}", f"{ipm.nilai - ipmb.nilai:+.2f}")
    kpi(c[3], f"TPT ({A.label_periode(tpt.periode)})", f"{tpt.nilai:.2f}%", f"{tpt.nilai - tptb.nilai:+.2f} pp", "inverse")
    kpi(c[4], f"Pertumbuhan ekonomi ({pe.periode})", f"{pe.nilai:.2f}%")
    kpi(c[5], f"PDRB per kapita ({pek.periode})", f"Rp{pek.nilai:.2f} jt")

    st.subheader("Temuan otomatis")
    st.caption("Narasi dibangkitkan dari data oleh aturan analitik (bukan ditulis manual), sehingga ikut berubah saat data diperbarui.")
    kiri, kanan = st.columns([3, 2])
    with kiri:
        for s in A.narasi(df, T):
            st.markdown(f"- {s}")
    with kanan:
        st.markdown("**Peringatan dini per wilayah**")
        ew = A.peringatan_dini(df, T)
        st.dataframe(ew[ew.Status.str.contains("Kritis|Waspada")], hide_index=True, width="stretch")
        st.caption("🔴 Kritis ≥ 3 pp di atas DIY · 🟠 Waspada di atas DIY / UMK < 4× GK lokal / Gini ≥ 0,45 · 🟡 Perhatian · 🟢 Aman. "
                   "Ambang dapat disesuaikan di `analytics.py`.")

# ================================================= KEMISKINAN & KETIMPANGAN
with tab[1]:
    a, b = st.columns(2)
    with a:
        s = A.seri(df, "p0", ["DIY", "Indonesia"])
        fig = garis(s, "Persentase penduduk miskin DIY + proyeksi", "%")
        hist = A.seri(df, "p0", "DIY")
        hist = hist[hist.waktu >= 2021]
        pr = A.proyeksi_linear(hist.waktu.values, hist.nilai.values, 2029.2)
        fig.add_trace(go.Scatter(x=np.r_[pr.waktu, pr.waktu[::-1]], y=np.r_[pr.atas, pr.bawah[::-1]],
                                 fill="toself", fillcolor="rgba(37,125,224,0.12)", line=dict(width=0), mode="lines",
                                 name="Interval prediksi 80%", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=pr.waktu, y=pr.prediksi, name="Proyeksi tren", mode="lines",
                                 line=dict(color="#257de0", width=2, dash="dot"),
                                 hovertemplate="Proyeksi: <b>%{y:.2f}%</b><extra></extra>"))
        fig.add_hline(y=10, line=dict(color=INK2, width=1, dash="dash"),
                      annotation_text="Target satu digit (10%)", annotation_font_color=INK2)
        st.plotly_chart(sumbu_tahun(fig, 2018, 2029), width="stretch")
        st.caption(f"Tren linear Mar 2021–Mar 2026 (titik semesteran): {pr.slope.iloc[0]*1:+.2f} pp/tahun. "
                   "Proyeksi adalah ekstrapolasi tren, bukan target resmi. Data 2018–2020 ditampilkan tetapi tidak dipakai untuk tren (guncangan pandemi). BPS tidak merilis data provinsi Sept 2023.")
    with b:
        s = A.seri(df, "gini", ["DIY", "Indonesia"])
        fig = garis(s, "Gini ratio: DIY vs nasional")
        fig.add_hrect(y0=0.4, y1=0.5, fillcolor="#f18a59", opacity=0.08, line_width=0,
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
with tab[2]:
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
    st.subheader("Hubungan antar-indikator")
    a, b = st.columns(2)
    with a:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.ipm], y=[r.p0], mode="markers+text", name=w, text=[w],
                                     textposition="top center",
                                     marker=dict(size=np.sqrt(r.penduduk) / 22, color=A.WARNA[w],
                                                 line=dict(color="#fff", width=2)),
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
                                     marker=dict(size=14, color=A.WARNA[w], line=dict(color="#fff", width=2)),
                                     hovertemplate=f"{w}<br>TPT %{{x:.2f}}%<br>P0 %{{y:.2f}}%<extra></extra>"))
        r = T[["p0", "tpt"]].corr().iloc[0, 1]
        fig.update_layout(title=f"Paradoks 'miskin tapi bekerja' (r = {r:.2f})", hovermode="closest",
                          yaxis_range=[T.p0.min() - 2, T.p0.max() + 2.5], xaxis_range=[T.tpt.min() - 0.8, T.tpt.max() + 0.8],
                          xaxis_title=f"TPT {lp('tpt')} (%)", yaxis_title=f"P0 {lp('p0')} (%)")
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    st.caption("n = 5 kab/kota: korelasi bersifat deskriptif, bukan kausal.")
    catatan_sumber(df, ["p0", "ipm", "tpt", "gini", "umk", "investasi", "hotel", "penduduk", "gk", "pertumbuhan", "pdrb_kapita"])

# ======================================================== INDEKS KERENTANAN
with tab[3]:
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
                                   colorscale=[[0, "#cce3fd"], [0.5, "#338ced"], [1, "#0e3d7e"]],
                                   text=np.round(m.values, 0), texttemplate="%{text:.0f}",
                                   xgap=2, ygap=2, hovertemplate="%{y} · %{x}: <b>%{z:.0f}</b><extra></extra>"))
        fig.update_layout(title="Skor per dimensi (0 terbaik, 100 terburuk)", hovermode="closest")
        st.plotly_chart(gaya(fig, 380, legend=False), width="stretch")
    st.caption("Metode: normalisasi min-max antar 5 wilayah lalu rata-rata tertimbang (mengikuti pendekatan "
               "indeks komposit OECD/JRC Handbook). Karena relatif, skor 0 bukan berarti tanpa masalah.")
    with st.expander("Data masukan indeks"):
        st.dataframe(T.round(2), width="stretch")

# ================================================ EKONOMI, UPAH, PARIWISATA
with tab[4]:
    a, b = st.columns(2)
    with a:
        s = A.seri(df, "pertumbuhan", "DIY")
        fig = go.Figure(go.Bar(x=s.periode, y=s.nilai, marker_color="#257de0", texttemplate="%{y:.2f}%",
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
        fig = go.Figure(go.Bar(x=[f"Tw{t[-1]} 2025" for t in yoy.index], y=yoy.values, marker_color="#257de0",
                               texttemplate="%{y:.2f}%", textposition="outside",
                               hovertemplate="%{x}: <b>%{y:.2f}%</b> (y-on-y)<extra></extra>"))
        fig.update_layout(title="Pertumbuhan triwulanan 2025 (y-on-y, dihitung dari PDRB ADHK)",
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
                             marker_line=dict(color="#fff", width=2),
                             hovertemplate="%{x}: UMK <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.add_trace(go.Bar(x=u.wilayah, y=u.upah_buruh / 1e6, name="Rata-rata upah buruh", marker_color="#f47230",
                             marker_line=dict(color="#fff", width=2),
                             hovertemplate="%{x}: upah rata-rata <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.add_trace(go.Scatter(x=u.wilayah, y=u.gk * 4 / 1e3, name="4 × garis kemiskinan lokal", mode="markers",
                                 marker=dict(symbol="line-ew", size=40, line=dict(width=3, color=INK)),
                                 hovertemplate="%{x}: 4×GK <b>Rp%{y:.2f} jt</b><extra></extra>"))
        fig.update_layout(title=f"UMK {lp('umk')} vs upah rata-rata buruh {lp('upah_buruh')} vs kebutuhan 4 jiwa (juta Rp)",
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
        fig.update_layout(title=f"Daya tanggung UMK {lp('umk')}: berapa jiwa di atas garis kemiskinan lokal?",
                          hovermode="closest", yaxis_range=[0, 5])
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
        st.caption(f"UMK ÷ garis kemiskinan masing-masing kab/kota ({lp('gk')}). "
                   "Garis 4 jiwa hanya ilustrasi, bukan rata-rata ART resmi.")
    with b:
        fig = go.Figure()
        for w, r in T.iterrows():
            fig.add_trace(go.Scatter(x=[r.investasi_kapita], y=[r.p0], mode="markers+text", text=[w],
                                     textposition="top center", name=w,
                                     marker=dict(size=14, color=A.WARNA[w], line=dict(color="#fff", width=2)),
                                     hovertemplate=f"{w}<br>Investasi/kapita Rp%{{x:.2f}} jt<br>P0 %{{y:.2f}}%<extra></extra>"))
        fig.update_layout(title="Investasi per kapita 2025 vs kemiskinan terbaru: apakah modal mengalir ke wilayah miskin?",
                          hovermode="closest", xaxis_range=[-0.5, T.investasi_kapita.max() * 1.25],
                          yaxis_range=[T.p0.min() - 1.5, T.p0.max() + 2], xaxis_title="Investasi per kapita (juta Rp)", yaxis_title="P0 (%)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    a, b = st.columns(2)
    with a:
        wn = A.seri(df, "wisnus", "DIY")
        wm = A.seri(df, "wisman", "DIY")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=wn.periode.map(A.label_periode), y=wn.nilai / 1e3, name="Domestik",
                                 line=dict(color="#257de0", width=2), mode="lines+markers",
                                 marker=dict(size=8, line=dict(color="#fff", width=2)),
                                 hovertemplate="%{x}: <b>%{y:,.0f} rb</b><extra>Domestik</extra>"))
        fig.update_layout(title="Tamu domestik menginap di hotel DIY 2025 (ribu orang)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    with b:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=wm.periode.map(A.label_periode), y=wm.nilai / 1e3, name="Asing",
                                 line=dict(color="#f47230", width=2), mode="lines+markers",
                                 marker=dict(size=8, line=dict(color="#fff", width=2)),
                                 hovertemplate="%{x}: <b>%{y:,.1f} rb</b><extra>Asing</extra>"))
        fig.update_layout(title="Tamu asing menginap di hotel DIY 2025 (ribu orang)")
        st.plotly_chart(gaya(fig, legend=False), width="stretch")
    st.caption("Dua grafik terpisah karena skala berbeda jauh (tanpa sumbu ganda).")
    catatan_sumber(df, ["pertumbuhan", "pdrb_adhk_q", "umk", "upah_buruh", "gk", "investasi", "wisnus", "wisman"])

# ======================================================= SIMULASI KEBIJAKAN
with tab[5]:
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
with tab[6]:
    st.subheader("Silsilah data (data lineage)")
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
    st.subheader("Keterkaitan dengan SDGs")
    st.dataframe(pd.read_csv(A.DATA / "meta_indikator.csv")[["nama", "satuan", "sdg", "tema"]],
                 hide_index=True, width="stretch")
