"""Grafik Altair. Palet kategori dan warna sumbu mengikuti tema aktif Streamlit."""

import altair as alt
import streamlit as st

from retail import BULAN, angka, baca, desimal, persen
from ui.parts import subjudul

JUMLAH = "replace(format(datum.value, ',d'), ',', '.')"
PERSEN = "replace(format(datum.value, '.1%'), '.', ',')"
CONTOH = (
    "Faktur UK per bulan",
    "Produk UK paling sering dibeli",
    "Ukuran keranjang UK",
    "Faktur kandidat per negara",
)


def render(chart, teks, key, tinggi=310):
    visual = (
        chart.properties(height=tinggi, background="transparent")
        .configure_view(stroke=None)
        .configure_axis(
            domain=False,
            ticks=False,
            gridOpacity=0.55,
            gridWidth=0.7,
            labelPadding=8,
            titlePadding=14,
            titleFontWeight=500,
            labelFontSize=12,
            titleFontSize=12,
        )
        .configure_legend(labelFontSize=12, title=None, padding=4)
    )
    st.altair_chart(visual, theme="streamlit", width="stretch", key=key, alt=teks)


def batang(data):
    hover = alt.selection_point(on="pointerover", clear="pointerout", fields=["kategori"], empty=True)
    return (
        alt.Chart(data)
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            color=alt.Color("seri:N", legend=None),
            opacity=alt.condition(hover, alt.value(1.0), alt.value(0.55)),
        )
        .add_params(hover)
    )


def per_bulan():
    b = baca("bulanan_fokus").copy()
    b["periode"] = b.bulan.map(lambda s: f"{BULAN[int(s[-2:]) - 1]} {s[:4]}")
    b["kategori"] = b.periode.str[:3]
    for i in (b.index[0], b.index[-1]):
        b.loc[i, "kategori"] += " " + b.loc[i, "bulan"][2:4]
    b["jumlah"] = b.jumlah_invoice.map(angka)
    b["seri"] = "Faktur"
    top = b.loc[b.jumlah_invoice.idxmax()]
    insight = f"{top.periode} mencatat jumlah tertinggi dengan {top.jumlah} faktur."
    subjudul(CONTOH[0], insight)
    ch = batang(b).encode(
        x=alt.X(
            "kategori:N",
            title=None,
            sort=b.kategori.tolist(),
            axis=alt.Axis(labelAngle=alt.ExprRef(expr="width < 285 ? -90 : -45"), labelOverlap=False),
            scale=alt.Scale(padding=0.28),
        ),
        y=alt.Y("jumlah_invoice:Q", title="Jumlah faktur", axis=alt.Axis(labelExpr=JUMLAH, tickCount=5)),
        tooltip=[
            alt.Tooltip("periode:N", title="Bulan"),
            alt.Tooltip("jumlah:N", title="Faktur"),
            alt.Tooltip("cakupan:N", title="Cakupan"),
        ],
    )
    render(ch, insight, "bulan")
    st.caption(
        "Desember 2011 hanya mencakup 1–9 Desember. Jumlahnya tidak bisa langsung dibandingkan dengan bulan penuh."
    )


def per_produk():
    d = baca("produk_menurut_invoice").nlargest(10, "invoice_berisi").copy()
    d["kategori"] = d.StockCode
    d["jumlah"] = d.invoice_berisi.map(angka)
    d["seri"] = "Faktur"
    d["nama"] = d.contoh_nama.str.strip()
    d["porsi"] = d.persen_invoice_fokus.map(lambda n: desimal(n) + "%")
    d["label"] = d["nama"].str.replace(r"\s+", " ", regex=True)
    top = d.iloc[0]
    insight = f"{top.nama} muncul di {top.jumlah} faktur UK ({top.porsi})."
    subjudul(CONTOH[1], insight)
    # Nama di atas batang agar sumbu kategori tidak memakan lebar plot pada ponsel.
    y = alt.Y("kategori:N", axis=None, sort=d.kategori.tolist())
    tips = [
        alt.Tooltip("nama:N", title="Produk"),
        alt.Tooltip("StockCode:N", title="SKU"),
        alt.Tooltip("jumlah:N", title="Faktur"),
        alt.Tooltip("porsi:N", title="Porsi UK"),
    ]
    ch = (
        batang(d)
        .mark_bar(size=8, cornerRadiusEnd=2, yOffset=9)
        .encode(
            y=y,
            x=alt.X(
                "invoice_berisi:Q",
                title="Faktur yang memuat produk",
                axis=alt.Axis(labelExpr=JUMLAH, tickCount=4),
            ),
            tooltip=tips,
        )
    )
    label = (
        alt.Chart(d)
        .mark_text(align="left", baseline="middle", dy=-7, fontSize=12, color="currentColor")
        .encode(y=y, x=alt.value(0), text="label:N", tooltip=tips)
    )
    render(ch + label, insight, "produk", 456)
    st.caption(
        "Sepuluh produk teratas menurut jumlah faktur, terlepas dari banyaknya unit per pembelian."
    )
    with st.expander("Nama lengkap, kode produk, dan jumlah faktur"):
        for r in d.itertuples():
            st.write(f"**{r.StockCode}** · {r.nama} · {r.jumlah} faktur")


def per_keranjang():
    d = baca("distribusi_keranjang_fokus").copy()
    d["kategori"] = d.sku_berbeda
    d["seri"] = "Faktur"
    d["jumlah"] = d.jumlah_invoice.map(angka)
    d["persen"] = d.persen_invoice_fokus.map(lambda n: desimal(n) + "%")
    top = d.loc[d.jumlah_invoice.idxmax()]
    insight = f"Keranjang dengan {top.kategori} produk berbeda paling sering ditemukan, sebanyak {top.jumlah} faktur ({top.persen})."
    subjudul(CONTOH[2], insight)
    ch = batang(d).encode(
        x=alt.X(
            "kategori:N",
            title="Produk berbeda per faktur",
            sort=d.kategori.tolist(),
            scale=alt.Scale(padding=0.35),
            axis=alt.Axis(labelAngle=alt.ExprRef(expr="width < 300 ? -48 : 0"), labelOverlap=False),
        ),
        y=alt.Y("jumlah_invoice:Q", title="Jumlah faktur", axis=alt.Axis(labelExpr=JUMLAH, tickCount=5)),
        tooltip=[
            alt.Tooltip("kategori:N", title="Produk berbeda"),
            alt.Tooltip("jumlah:N", title="Faktur"),
            alt.Tooltip("persen:N", title="Porsi UK"),
        ],
    )
    render(ch, insight, "keranjang")
    st.caption(
        "Satu produk dihitung sekali dalam setiap faktur meskipun pelanggan membeli lebih dari satu unit."
    )


def per_negara():
    n = baca("negara_global").nlargest(10, "invoice_kandidat").copy()
    top = n.iloc[0]
    insight = f"{top.Country} mencakup {desimal(top.persen_invoice_kandidat)}% faktur kandidat dari seluruh negara."
    subjudul(CONTOH[3], insight)
    if st.toggle(
        "Perbesar skala untuk peringkat 2–10",
        key="tanpa_uk",
        help="Sembunyikan peringkat pertama dari grafik agar selisih antarnegara lain terlihat.",
    ):
        n = n.iloc[1:].copy()
    n["kategori"] = n.Country
    n["seri"] = "Faktur"
    n["jumlah"] = n.invoice_kandidat.map(angka)
    n["porsi"] = n.persen_invoice_kandidat.map(lambda v: desimal(v) + "%")
    ch = batang(n).encode(
        y=alt.Y("kategori:N", title=None, sort=n.kategori.tolist(), scale=alt.Scale(padding=0.38)),
        x=alt.X(
            "invoice_kandidat:Q", title="Faktur kandidat", axis=alt.Axis(labelExpr=JUMLAH, tickCount=3)
        ),
        tooltip=[
            alt.Tooltip("Country:N", title="Negara"),
            alt.Tooltip("jumlah:N", title="Faktur"),
            alt.Tooltip("porsi:N", title="Porsi global"),
        ],
    )
    render(ch, insight, "negara", 350)
    st.caption(
        "Cakupan awal grafik adalah sepuluh negara dengan faktur terbanyak. Persentase tetap memakai total global."
    )


def sebaran(f):
    d = f.dropna(subset=["support_val", "lift_val"]).copy()
    hilang = len(f) - len(d)
    if d.empty:
        st.info(
            "Semua pasangan hasil filter tidak memiliki nilai lift. Lihat rincian pada tabel di bawah."
        )
        return
    d["status"] = d.bertahan.map({True: "Bertahan", False: "Gugur"})
    d["produk_a"] = d.sku_A + " · " + d.nama_A
    d["produk_b"] = d.sku_B + " · " + d.nama_B
    d["porsi"] = d.support_val.map(persen)
    d["kekuatan"] = d.lift_val.map(desimal)
    d["jumlah"] = d.faktur_AB_val.map(angka)
    fmt = PERSEN if d.support_val.max() >= 0.005 else PERSEN.replace(".1%", ".3%")
    domain = ["Bertahan", "Gugur"]
    legend = alt.Legend(
        orient="bottom",
        direction="horizontal",
        title=None,
        symbolSize=105,
        values=[s for s in domain if s in set(d.status)],
    )
    pilih = alt.selection_point(
        on="pointerover", clear="pointerout", fields=["peringkat_latih"], empty=False
    )
    ch = (
        alt.Chart(d)
        .mark_point(filled=True, opacity=0.82)
        .encode(
            x=alt.X(
                "support_val:Q",
                title="Support validasi",
                scale=alt.Scale(zero=True),
                axis=alt.Axis(labelExpr=fmt, tickCount=5),
            ),
            y=alt.Y(
                "lift_val:Q",
                title="Lift validasi",
                scale=alt.Scale(zero=True),
                axis=alt.Axis(tickCount=5, labelExpr="replace(datum.label, '.', ',')"),
            ),
            color=alt.Color("status:N", scale=alt.Scale(domain=domain), legend=legend),
            shape=alt.Shape(
                "status:N", scale=alt.Scale(domain=domain, range=["circle", "diamond"]), legend=legend
            ),
            size=alt.condition(pilih, alt.value(165), alt.value(76)),
            tooltip=[
                alt.Tooltip("produk_a:N", title="A"),
                alt.Tooltip("produk_b:N", title="B"),
                alt.Tooltip("status:N", title="Status"),
                alt.Tooltip("jumlah:N", title="Faktur bersama"),
                alt.Tooltip("porsi:N", title="Support"),
                alt.Tooltip("kekuatan:N", title="Lift"),
            ],
        )
        .add_params(pilih)
    )
    render(
        ch,
        "Setiap titik menunjukkan support dan lift satu pasangan pada periode validasi.",
        "sebaran",
        264,
    )
    if hilang:
        st.caption(
            f"{angka(hilang)} pasangan tetap tercantum di tabel, tetapi tidak bisa digambar karena lift tidak tersedia."
        )
