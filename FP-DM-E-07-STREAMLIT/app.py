"""Aplikasi Final Project Data Mining · Kelas E / 07. Jalankan dari akar proyek."""

from dataclasses import asdict
from functools import partial
from hashlib import sha256

import streamlit as st

from retail import Filter, angka, baca, desimal, ekspor, persen, rentang, tanggal
from ui import charts, parts

st.set_page_config(
    page_title="Bundel hadiah · Online Retail UK",
    page_icon=":material/package_2:",
    layout="wide",
    initial_sidebar_state="auto",
)


def ringkasan():
    e = baca("evaluasi_seluruh_kandidat")
    periode = baca("periode").set_index("periode")
    contoh = baca("contoh_bundel_bab_iv")
    parts.judul(
        "Ringkasan Bundel",
        "Tiga usulan paket hadiah dari pola pembelian di United Kingdom.",
        f"{tanggal(periode.loc['latih', 'mulai'])} – {tanggal(periode.loc['validasi', 'akhir'])}",
    )
    with st.container(key="rekomendasi", gap=None):
        daftar = contoh.tema.tolist()
        tema = st.segmented_control(
            "Pilih tema bundel",
            daftar,
            default=daftar[0],
            required=True,
            key="tema",
            label_visibility="collapsed",
            width="stretch",
            wrap=True,
        )
        p = contoh.loc[contoh.tema.eq(tema)].iloc[0]
        parts.rekomendasi(p)
    n = int(e.bertahan.sum())
    parts.nilai_utama(
        [
            ("Kandidat latih", angka(len(e)), "Pasangan yang lolos seleksi awal"),
            ("Bertahan", angka(n), "Kembali memenuhi semua syarat"),
            ("Tingkat bertahan", persen(n / len(e)), "Dari seluruh kandidat latih"),
        ]
    )
    parts.subjudul("Perbandingan periode", f"{tema} · {p.sku_A} + {p.sku_B}")
    parts.metrik(p, periode)
    parts.panduan(periode, lengkap=True)


def transaksi():
    n, b = baca("negara_global"), baca("bulanan_fokus")
    parts.judul(
        "Eksplorasi Transaksi",
        "Lihat kapan pelanggan berbelanja, produk yang dipilih, dan isi keranjangnya.",
        "Des 2010 – Des 2011",
    )
    parts.nilai_utama(
        [
            ("Baris item mentah", angka(n.baris_mentah.sum()), "Semua negara sebelum seleksi"),
            ("Faktur kandidat", angka(n.invoice_kandidat.sum()), "Seluruh negara setelah seleksi awal"),
            ("Faktur UK", angka(b.jumlah_invoice.sum()), "Dasar grafik transaksi UK"),
        ]
    )
    with st.container(key="grafik"):
        topik = ["Per bulan", "Produk", "Keranjang", "Negara"]
        pilihan = st.segmented_control(
            "Pilih grafik transaksi",
            topik,
            required=True,
            default=topik[0],
            key="grafik_pilih",
            label_visibility="collapsed",
            width="stretch",
            wrap=True,
        )
        fungsi = (charts.per_bulan, charts.per_produk, charts.per_keranjang, charts.per_negara)
        fungsi[topik.index(pilihan)]()
    total = baca("periode").faktur.sum()
    with st.expander("Mengapa jumlah faktur UK berbeda dari analisis bundel?", icon=":material/info:"):
        st.write(
            f"Grafik memakai {angka(b.jumlah_invoice.sum())} faktur kandidat UK pada eksplorasi awal. "
            f"Setelah pemeriksaan akhir layanan, barang digital, dan voucer, {angka(total)} faktur "
            "berisi barang fisik masuk ke tahap pelatihan atau validasi. Kode yang hanya berbeda "
            "kapitalisasi juga diperiksa pada tahap tersebut."
        )


def reset():
    for nama, nilai in asdict(Filter()).items():
        st.session_state["pilih_" + nama] = nilai
    st.session_state["nomor_tabel"] = st.session_state.get("nomor_tabel", 0) + 1


def gunakan_ambang():
    # Hanya mengisi tiga batas eksplorasi. Status dan pencarian tetap dipakai.
    st.session_state.update(pilih_support=1.0, pilih_confidence=30.0, pilih_lift=2.0)


def kendali():
    with st.container(key="filter", gap="xsmall"):
        c1, c2 = st.columns([1, 1.45], gap="small", vertical_alignment="bottom")
        status = c1.segmented_control(
            "Status validasi",
            ["Semua", "Bertahan", "Gugur"],
            default="Semua",
            key="pilih_status",
            width="stretch",
            required=True,
            wrap=False,
        )
        cari = c2.text_input(
            "Cari SKU atau nama produk",
            key="pilih_cari",
            type="search",
            placeholder="22697 atau Regency",
            live=True,
        )
        c1, c2, c3 = st.columns(3, vertical_alignment="bottom")
        sup = c1.number_input(
            "Support minimum (%)",
            0.0,
            100.0,
            step=0.1,
            key="pilih_support",
            help="Porsi seluruh faktur yang memuat kedua produk.",
        )
        conf = c2.number_input(
            "Confidence dua arah (%)",
            0.0,
            100.0,
            step=1.0,
            key="pilih_confidence",
            help="Nilai minimum yang harus dicapai masing-masing arah A → B dan B → A.",
        )
        lift = c3.number_input(
            "Lift minimum",
            min_value=0.0,
            step=0.5,
            key="pilih_lift",
            help="Perbandingan frekuensi bersama dengan perkiraan apabila pembelian independen.",
        )
        kondisi = Filter(status, cari, sup, conf, lift)
        with st.container(
            horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"
        ):
            st.html(
                f'<span class="active-count" role="status">{kondisi.aktif} filter aktif</span>',
                width="content",
            )
            with st.container(
                horizontal=True, width="content", vertical_alignment="center", gap="xsmall"
            ):
                st.button(
                    "Ambang penelitian",
                    key="cepat",
                    type="tertiary",
                    on_click=gunakan_ambang,
                    help="Isi support 1%, confidence 30% di kedua arah, dan lift 2. Pencarian serta status tetap berlaku.",
                )
                st.button(
                    "Atur ulang",
                    icon=":material/restart_alt:",
                    key="reset",
                    type="tertiary",
                    on_click=reset,
                )
    return kondisi


def hasil_tabel(f):
    cols = [
        "bertahan",
        "sku_A",
        "sku_B",
        "faktur_AB_val",
        "support_val",
        "conf_A_B_val",
        "conf_B_A_val",
        "lift_val",
        "nama_A",
        "nama_B",
    ]
    t = f.loc[:, cols].copy().reset_index(drop=True)
    t["bertahan"] = t.bertahan.map({True: "Bertahan", False: "Gugur"})
    t.columns = [
        "Status",
        "SKU A",
        "SKU B",
        "Faktur",
        "Support",
        "A → B",
        "B → A",
        "Lift",
        "Produk A",
        "Produk B",
    ]
    # Pertahankan nilai numerik agar urutan kolom tetap benar ketika diklik.
    return t.style.format(
        {"Support": persen, "A → B": persen, "B → A": persen, "Faktur": angka, "Lift": desimal},
        na_rep="—",
    )


def dari_tabel(tkey, skey, ids):
    rows = st.session_state[tkey]["selection"]["rows"]
    if rows and rows[0] < len(ids):
        st.session_state[skey] = ids[rows[0]]


def dari_pilihan(tkey, skey, ids):
    index = ids.index(st.session_state[skey])
    st.session_state[tkey] = {"selection": {"rows": [index]}}


def daftar_pasangan(f, periode):
    # Bila daftar berubah, jangan memakai indeks baris dari hasil sebelumnya.
    ids = f.peringkat_latih.tolist()
    kode = sha256(str(ids).encode()).hexdigest()[:16] + "_" + str(st.session_state.get("nomor_tabel", 0))
    tkey, skey = "tabel_" + kode, "pasangan_" + kode
    args = (tkey, skey, ids)
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.html('<h2 class="subinline">Daftar pasangan</h2>', width="content")
        st.download_button(
            "Unduh CSV",
            ekspor(f),
            "kandidat_terfilter.csv",
            "text/csv",
            icon=":material/download:",
            on_click="ignore",
            help="Seluruh hasil filter dengan metrik asli kedua periode. Support dan confidence berupa proporsi 0–1.",
        )
    st.caption(
        "Pilih baris untuk membandingkan periode. A → B dan B → A menunjukkan confidence. Geser tabel untuk melihat nama lengkap."
    )
    st.dataframe(
        hasil_tabel(f),
        key=tkey,
        hide_index=True,
        width="stretch",
        height=min(364, 39 * len(f) + 41),
        row_height=39,
        selection_mode="single-row-required",
        on_select=partial(dari_tabel, *args),
        column_config={
            "Status": st.column_config.TextColumn(width=100, pinned=True),
            "SKU A": st.column_config.TextColumn(width=83),
            "SKU B": st.column_config.TextColumn(width=83),
            "Faktur": st.column_config.NumberColumn(width=84, help="Faktur bersama saat validasi"),
            "Support": st.column_config.NumberColumn(width=96),
            "A → B": st.column_config.NumberColumn(width=92, help="Confidence A → B"),
            "B → A": st.column_config.NumberColumn(width=92, help="Confidence B → A"),
            "Lift": st.column_config.NumberColumn(width=78),
            "Produk A": st.column_config.TextColumn(width=300),
            "Produk B": st.column_config.TextColumn(width=300),
        },
    )
    opsi = f.set_index("peringkat_latih", drop=False)
    label = (opsi.sku_A + " + " + opsi.sku_B + " · " + opsi.nama_A + " / " + opsi.nama_B).to_dict()
    parts.subjudul("Perbandingan periode")
    pil = st.selectbox(
        "Pasangan yang dibandingkan",
        ids,
        key=skey,
        format_func=label.get,
        required=True,
        on_change=dari_pilihan,
        args=args,
    )
    parts.detail(opsi.loc[pil], periode)
    parts.panduan(periode, lengkap=True)


def kandidat():
    e = baca("evaluasi_seluruh_kandidat")
    periode = baca("periode").set_index("periode")
    parts.judul(
        "Penelusuran Kandidat",
        "Filter memakai nilai validasi dan tidak mengubah status asli pasangan.",
        rentang(periode.loc["validasi"]),
    )
    kondisi = kendali()
    f = kondisi.terapkan(e)
    if f.empty:
        st.html(f"""<div class="empty" role="status">{parts.ikon("cari")}
            <h2>0 pasangan ditemukan</h2><p>Periksa ejaan SKU atau nama produk, turunkan nilai minimum,
            atau pilih Atur ulang untuk melihat semua pasangan.</p></div>""")
        return
    n = int(f.bertahan.sum())
    parts.subjudul(
        f"{angka(len(f))} dari {angka(len(e))} pasangan",
        f"{angka(n)} bertahan · {angka(len(f) - n)} gugur",
    )
    with st.container(key="plot", gap="xsmall"):
        st.html('<h3 class="plot-title">Frekuensi dan kekuatan hubungan</h3>')
        charts.sebaran(f)
        st.caption(
            "Semakin ke kanan, semakin sering kedua produk muncul bersama. Semakin tinggi, semakin kuat hubungan dibandingkan dengan perkiraan jika keduanya independen."
        )
    daftar_pasangan(f, periode)


pages = [
    st.Page(ringkasan, title="Ringkasan Bundel", default=True, icon=":material/space_dashboard:"),
    st.Page(transaksi, title="Eksplorasi Transaksi", url_path="transaksi", icon=":material/bar_chart:"),
    st.Page(
        kandidat, title="Penelusuran Kandidat", url_path="kandidat", icon=":material/manage_search:"
    ),
]
page = st.navigation(pages, position="hidden")
parts.kerangka(pages, page)
page.run()
