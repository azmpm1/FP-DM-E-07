# Bundel hadiah · Online Retail UK

Final Project Data Mining, kelas E kelompok 07. Aplikasi ini membantu pemilik toko meninjau pasangan produk yang layak diuji sebagai paket hadiah. Aplikasi membaca tujuh tabel hasil analisis Apriori kelompok. Semua data yang diperlukan untuk menjalankan dasbor sudah ada di dalam paket.

## Menjalankan di komputer

Ekstrak ZIP ke folder baru. Buka terminal di folder yang memuat `app.py`, `requirements.txt` dan `.streamlit/`. Gunakan Python 3.12. Pada Windows, jalankan perintah berikut dari PowerShell atau Command Prompt.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Pada macOS atau Linux, gunakan perintah berikut.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Buka alamat lokal yang ditampilkan terminal, biasanya [localhost:8501](http://localhost:8501). Biarkan terminal aktif. Untuk menghentikan server, tekan **Ctrl+C**. Untuk menjalankan kembali, cukup ulangi perintah terakhir dari direktori yang sama.

## Menelusuri hasil

1. **Ringkasan Bundel** menampilkan usulan toko terlebih dahulu. Pilih Set teh Regency, Jumbo bag dua motif, atau Lunch bag dua motif. Huruf A dan B mengikuti posisi produk dalam data. A → B memakai seluruh faktur berisi A sebagai pembagi. B → A memakai seluruh faktur berisi B. Panah tidak menunjukkan urutan pelanggan berbelanja. Tiga angka di bawah usulan merangkum seluruh kandidat, sehingga tidak berubah saat tema bundel diganti.
2. **Eksplorasi Transaksi** memuat grafik bulan, produk, keranjang, dan negara. Arahkan penunjuk ke batang untuk melihat rinciannya. Opsi peringkat 2–10 pada grafik negara memperjelas perbedaan di luar UK. Penyebut persentase tetap jumlah faktur kandidat global. Desember 2011 hanya mencakup tanggal 1–9.
3. **Penelusuran Kandidat** memfilter berdasarkan status serta SKU atau nama kedua produk. Pencarian berlaku setelah jeda singkat dan mengabaikan kapitalisasi. Batas minimum memakai nilai validasi yang belum dibulatkan. Masukkan 1 untuk support 1%, 30 untuk confidence 30% di setiap arah, dan 2 untuk lift 2. Angka nol menonaktifkan batas terkait. Konfirmasikan isian angka dengan Enter atau pindah ke kolom lain.
4. **Ambang penelitian** mengisi ketiga batas itu sekaligus, dengan status dan pencarian tetap aktif. **Atur ulang** mengosongkan pencarian, memilih Semua, dan menonaktifkan batas numerik. Jika hasil kosong, kurangi batas atau atur ulang.
5. Pilih lingkaran di sisi kiri baris tabel atau gunakan daftar pasangan di bawahnya untuk membandingkan kedua periode. Geser tabel secara horizontal bila perlu. Jika hasil filter berubah, pilihan kembali ke pasangan pertama dalam daftar baru. **Unduh CSV** mengekspor seluruh baris yang lolos filter sesuai urutan sumber. CSV memuat kedua periode, memakai skala 0–1 untuk support dan confidence, dan menyimpan status asli. Pemilihan satu baris hanya mengubah detail.
6. Buka menu **⋮** di kanan atas. Pada Streamlit versi paket ini, pilihan **System**, **Light**, dan **Dark** tersedia langsung di menu tema. Mode System mengikuti perangkat. Gunakan ikon panah di kiri atas untuk membuka atau menutup sidebar. Saat pemilih tema bundel mendapat fokus, gunakan tombol panah untuk berpindah dan Spasi untuk memilih.

### Contoh verifikasi

Dari kondisi awal, tekan **Ambang penelitian**. Hasilnya 137 dari 229 pasangan. Kemudian tekan **Atur ulang**, pilih **Gugur** dan cari `85099C`. Ada dua pasangan. Pilih `85099B + 85099C` untuk memeriksa confidence A → B sebesar 25,67%, di bawah syarat 30%.

## Batas interpretasi

- EDA memakai 17.901 faktur kandidat UK sebelum pemeriksaan akhir barang fisik. Analisis bundel memakai 17.899 faktur, yaitu 12.887 faktur latih pada 1 Desember 2010–30 September 2011 dan 5.012 faktur validasi pada 2 Oktober–9 Desember 2011.
- Satu kandidat adalah satu pasangan dua SKU berbeda. Apriori dijalankan pada tahap pemodelan di notebook. Syarat pada kedua periode adalah support ≥ 1%, confidence ≥ 30% pada masing-masing arah, dan lift ≥ 2. Status selalu dibaca dari kolom `bertahan`. Perubahan filter hanya mengubah daftar yang terlihat.
- Tiga pasangan memiliki SKU yang tidak muncul selama validasi. Grafik sebar hanya menggambar pasangan dengan support dan lift tersedia. Tabel tetap menyimpan kandidat tersebut jika lolos filter. Tanda — pada metrik menandai nilai yang tidak dapat dihitung. Data ini belum menunjukkan dampak bundel terhadap penjualan, harga, ketersediaan barang, atau margin.

## Struktur proyek

| Lokasi | Fungsi |
|---|---|
| `app.py` | Titik masuk, tiga halaman, navigasi, dan interaksi tabel |
| `retail.py` | Pembacaan relatif dengan cache, format angka, filter, dan ekspor |
| `ui/parts.py` | Komponen ringkasan, pasangan, status, dan pembanding periode |
| `ui/charts.py` | Empat grafik EDA dan grafik sebar kandidat |
| `ui/style.css` | Tipografi, tata letak, warna pendukung, dan penyesuaian layar sempit |
| `.streamlit/config.toml` | Tema terang dan gelap, sidebar, serta penyajian fon lokal |
| `static/` | Inter Latin variabel WOFF2 dan lisensi SIL OFL |
| `data/` | Tujuh CSV asli dari ZIP kelompok |
| `tests/` | Tes regresi dan daftar sidik SHA-256 untuk ketujuh CSV |
| `QA.md` | Perubahan desain, hasil pemeriksaan, dan batasan uji |
| `requirements.txt` | Dependensi aplikasi |

Simpan struktur folder tersebut. Streamlit 1.68.0 mendukung profil tema terpisah, pencarian langsung, dan pemilihan satu baris wajib yang digunakan di sini. Altair 6.4.0 menyelaraskan spesifikasi grafik dengan Vega-Lite 6 pada Streamlit. Batas versi pandas tetap mengikuti paket sebelumnya. Fon Inter disertakan secara lokal agar tidak memerlukan layanan fon tambahan.

## Streamlit Community Cloud

1. Gunakan isi ZIP hasil ekstraksi sebagai akar repositori GitHub. Sertakan folder tersembunyi `.streamlit` dan semua berkas pada `ui/`, `data/`, dan `static/`. Jangan unggah direktori virtual `.venv`.
2. Di [Streamlit Community Cloud](https://share.streamlit.io), pilih **Create app**, lalu masukkan repositori, cabang, dan `app.py` sebagai berkas utama.
3. Pilih Python 3.12 pada **Advanced settings** dan jalankan **Deploy**. Setelah selesai, uji halaman, pergantian tema, dan akses melalui jendela privat sebelum mencantumkan tautan di PDF pengumpulan.
4. Bila memakai notebook Fase 6 lama, ingat bahwa sel pembuat ZIP di notebook itu masih memuat antarmuka lama. Gunakan paket ini sebagai sumber antarmuka untuk publikasi. Simpan notebook dan dataset mentah proyek secara terpisah.

Lihat [panduan publikasi](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) dan [konfigurasi tema](https://docs.streamlit.io/develop/concepts/configuration/theming). Proyek ini tidak memerlukan kredensial basis data. Jika tema atau fon tidak terbaca, periksa kembali direktori kerja dan keberadaan `.streamlit/config.toml`, lalu mulai ulang Streamlit.

## Sumber

Data dasar berasal dari Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kelompok E/07 menyiapkan agregat EDA dan hasil aturan asosiasi. Tujuh buah CSV dalam ZIP masukan dipertahankan tanpa perubahan. Berkas transaksi mentah dan notebook tidak disertakan dalam ZIP aplikasi sumber. Fon [Inter](https://github.com/rsms/inter) berasal dari The Inter Project Authors, dengan lisensi di `static/Inter-OFL.txt`.
