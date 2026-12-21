"""Komponen baca-saja. Semua input, tombol, dan navigasi ditangani Streamlit."""

from base64 import b64encode
from html import escape

import pandas as pd
import streamlit as st

from retail import ROOT, UCI, angka, desimal, persen, rentang

PATHS = {
    "paket": '<path d="M3 7 12 2l9 5v10l-9 5-9-5zM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5v4"/>',
    "luar": '<path d="M14 3h7v7M21 3 10 14m0-9H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/>',
    "lulus": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "gugur": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>',
    "waktu": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 11h18"/>',
    "cari": '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6M7 10h6"/>',
}


def ikon(k):
    return f'<i class="symbol icon-{k}" aria-hidden="true"></i>'


def masker(k):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" stroke="currentColor" '
        'fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        + PATHS[k]
        + "</svg>"
    )
    encoded = b64encode(svg.encode()).decode()
    return f'.icon-{k} {{mask-image:url("data:image/svg+xml;base64,{encoded}")}}'


def kerangka(halaman, aktif):
    rules = "".join(masker(k) for k in PATHS)
    st.html("<style>" + (ROOT / "ui" / "style.css").read_text(encoding="utf8") + rules + "</style>")
    with st.sidebar:
        st.html(f'<div class="brand"><span>{ikon("paket")}</span>Online Retail UK</div>')
        with st.container(key="navigasi", gap="xxsmall"):
            for i, page in enumerate(halaman):
                key = "terpilih" if page.url_path == aktif.url_path else f"menu{i}"
                with st.container(key=key):
                    st.page_link(page, width="stretch")
        st.html(f'''<div class="footnav">
          <div>Final Project Data Mining</div><div>Kelas E &nbsp;·&nbsp; Kelompok 07</div>
          <a href="{UCI}" target="_blank" rel="noopener noreferrer">UCI Online Retail {ikon("luar")}</a>
        </div>''')


def judul(nama, deskripsi, waktu=""):
    info = f'<span class="period">{ikon("waktu")}{escape(waktu)}</span>' if waktu else ""
    st.html(f"""<header class="pagehead">
    <div><h1>{escape(nama)}</h1><p>{escape(deskripsi)}</p></div>{info}
    </header>""")


def subjudul(nama, catatan=""):
    info = f"<p>{escape(catatan)}</p>" if catatan else ""
    st.html(f'<div class="sectiontitle"><h2>{escape(nama)}</h2>{info}</div>')


def nilai_utama(items):
    isi = "".join(
        f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd><dd>{escape(teks)}</dd></div>"
        for k, v, teks in items
    )
    st.html(f'<dl class="stats">{isi}</dl>')


def status(p):
    if p.bertahan:
        return f'<span class="result pass">{ikon("lulus")}Bertahan</span>'
    return f'<span class="result miss">{ikon("gugur")}Gugur</span>'


def produk(p, huruf):
    nama, kode = p[f"nama_{huruf}"], p[f"sku_{huruf}"]
    return f"""<div class="product">
        <span class="letter">{huruf}</span><div><strong>{escape(nama)}</strong>
        <small>SKU {escape(kode)}</small></div></div>"""


def arah(p, a, b):
    prop = p[f"conf_{a}_{b}_val"]
    basis = p[f"faktur_{a}_val"]
    isi = f"{angka(p.faktur_AB_val)} dari {angka(basis)} faktur" if basis else "Tidak ada faktur"
    lebar = 0 if pd.isna(prop) else prop * 100
    return f"""<div class="direction"><div><strong title="Dari semua faktur berisi {a}, berapa yang juga memuat {b}?">{a} → {b}</strong>
       <span>{isi}</span><b>{persen(prop)}</b></div>
       <div class="rail" aria-hidden="true"><i style="width:{lebar:.5f}%"></i></div></div>"""


def rekomendasi(p):
    alasan = {
        "Set teh Regency": "Kedua produk berasal dari seri Regency. Saat validasi, lebih dari 70% faktur berisi Green juga memuat Roses, dan sebaliknya.",
        "Jumbo bag dua motif": "Saat validasi, Red Retrospot muncul pada sekitar dua pertiga faktur berisi Pink Polkadot. Sebaliknya, Pink Polkadot hanya muncul pada sekitar sepertiga faktur berisi Red Retrospot.",
        "Lunch bag dua motif": "Saat validasi, sekitar separuh faktur yang memuat salah satu tas juga memuat motif lainnya. Toko bisa menguji paket dua motif sambil tetap menjual tas satuan.",
    }
    teks = alasan.get(p.tema, "Bandingkan kedua arah pembelian untuk menilai usulan ini.")
    st.html(f"""<article class="reco" aria-live="polite">
    <div class="recohead"><h2>{escape(p.usulan_toko)}</h2>{status(p)}</div>
    <div class="pair">
      <div class="products">{produk(p, "A")}{produk(p, "B")}</div>
      <div class="directions" aria-label="Dari seluruh faktur yang memuat produk pertama, berapa yang juga memuat produk kedua?">
        <strong>Pembelian bersama saat validasi</strong>
        {arah(p, "A", "B")}{arah(p, "B", "A")}
      </div>
    </div>
    <div class="reason">{escape(teks)}</div></article>""")


def metrik(p, periode):
    """Nilai dipakai langsung dari CSV, dengan pembulatan hanya pada tampilan."""
    fields = [
        ("Faktur bersama", "faktur_AB", angka, "—"),
        ("Support", "support", persen, "≥ 1%"),
        ("Confidence A → B", "conf_A_B", persen, "≥ 30%"),
        ("Confidence B → A", "conf_B_A", persen, "≥ 30%"),
        ("Lift", "lift", desimal, "≥ 2"),
    ]
    gagal = str(p.kriteria_belum_terpenuhi).lower().replace(" ", "").split(",")
    rows = []
    for name, key, fmt, limit in fields:
        label = name.lower().replace(" ", "")
        warning = ' class="below"' if label in gagal else ""
        rows.append(f"""<tr><th scope="row">{name}</th><td>{fmt(p[key + "_latih"])}</td>
                      <td{warning}>{fmt(p[key + "_val"])}</td><td>{limit}</td></tr>""")
    lat, val = periode.loc["latih"], periode.loc["validasi"]
    st.html(f"""<div class="compare"><table aria-label="Perbandingan kedua periode">
    <thead><tr><th scope="col">Metrik</th><th scope="col">Latih</th>
    <th scope="col">Validasi</th><th scope="col">Syarat</th></tr></thead>
    <tbody>{"".join(rows)}</tbody></table></div>
    <div class="bases">Latih · {angka(lat.faktur)} faktur &nbsp; / &nbsp; Validasi · {angka(val.faktur)} faktur</div>""")


def detail(p, periode):
    pesan = ""
    if not p.bertahan:
        syarat = str(p.kriteria_belum_terpenuhi).replace("→", " → ")
        pesan = f'<div class="why">Belum memenuhi syarat untuk {escape(syarat)}.</div>'
    if p.sku_absen_di_validasi:
        absen = "B" if p.faktur_B_val == 0 else "A"
        pesan += (
            f'<p class="dim">Produk {absen} tidak muncul saat validasi. Tanda — berarti nilai '
            "tidak dapat dihitung karena tidak ada faktur untuk produk tersebut.</p>"
        )
    st.html(f"""<article class="chosen" aria-live="polite"><div class="recohead">
       <h2>Peringkat latih {int(p.peringkat_latih)}</h2>{status(p)}</div>
       <div class="twocol">{produk(p, "A")}{produk(p, "B")}</div>{pesan}</article>""")
    metrik(p, periode)


def panduan(periode, lengkap=False):
    with st.expander("Cara membaca metrik dan arah pembelian", icon=":material/help_outline:"):
        st.markdown(
            "**SKU** adalah kode pembeda produk. Setiap pasangan A dan B dihitung sekali. "
            "Panah menunjukkan kelompok faktur yang dipakai sebagai dasar perhitungan. "
            "Urutan memasukkan barang ke keranjang tidak tercatat.\n\n"
            "- **Faktur bersama** menghitung faktur yang memuat A dan B, berapa pun jumlah unitnya.\n"
            "- **Support** menunjukkan persentase seluruh faktur yang memuat keduanya. "
            "Faktur satu produk tetap masuk dalam total faktur.\n"
            "- **Confidence A → B** menunjukkan persentase faktur berisi A yang juga berisi B. "
            "Untuk arah B → A, pembaginya adalah jumlah faktur berisi B.\n"
            "- **Lift** membandingkan frekuensi pembelian bersama dengan perkiraan jika kedua produk "
            "dibeli secara independen. Nilai 2 berarti dua kali perkiraan tersebut.\n\n"
            "Jumlah faktur kedua periode berbeda. Gunakan persentase untuk membandingkan jangkauan pasangan."
        )
    if lengkap:
        with st.expander("Periode, kriteria, dan batasan analisis", icon=":material/tune:"):
            for nama, r in periode.iterrows():
                st.markdown(f"**{nama.capitalize()}** · {rentang(r)} · {angka(r.faktur)} faktur")
            st.write(
                "Apriori mencari pasangan dua produk fisik berbeda pada faktur pelanggan United Kingdom. "
                "Pasangan masuk daftar kandidat jika support ≥ 1%, confidence ≥ 30% pada setiap arah, "
                "dan lift ≥ 2 pada periode latih. Status Bertahan berarti semua syarat kembali terpenuhi "
                "pada periode validasi. Pasangan lain berstatus Gugur."
            )
            st.write(
                "Pembelian bersama menunjukkan keterkaitan. Data ini tidak mengukur dampak penawaran "
                "bundel terhadap penjualan. Harga paket, stok, margin, dan tujuan pembelian sebagai hadiah "
                "perlu diperiksa terpisah."
            )
