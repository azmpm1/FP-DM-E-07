# Pemeriksaan aplikasi · Kelas E / 07

## Perubahan antarmuka

| Temuan pada versi awal | Perubahan dan manfaat |
|---|---|
| Angka keseluruhan mendahului produk yang dapat diuji. | Usulan toko, dua nama produk, SKU, dan bukti validasi tampil lebih dahulu. Dua batang menunjukkan persentase beserta pembagi masing-masing. |
| Nama produk bercampur dalam satu baris panjang. | Label A dan B konsisten di ringkasan, tabel, dan detail. Pada layar sempit, produk dan metrik tersusun vertikal. |
| Makna istilah teknis tersebar. | Penjelasan satuan, dua arah pembelian, kriteria, periode, dan batas kesimpulan dapat dibuka saat diperlukan. |
| Pilihan grafik tersembunyi di daftar. Dominasi UK menyulitkan perbandingan antarnegara lain. | Empat pilihan terlihat di satu tempat. Grafik negara menyediakan skala untuk peringkat 2–10. Nama produk berada di atas batang dan tersedia juga di daftar teks. |
| Filter harus dikembalikan satu per satu. | Indikator filter aktif, tombol Ambang penelitian, Atur ulang, pencarian langsung, pesan hasil kosong, serta rincian jumlah bertahan dan gugur. |
| Tabel dan pilihan pasangan terpisah. | Pemilihan baris dan daftar detail saling mengikuti. Nilai di bawah syarat ditandai dengan teks dan warna. Bentuk titik serta label membedakan status pada grafik. |
| Tema awal ditetapkan terang. | Dua profil tema bawaan, pilihan otomatis perangkat, sidebar yang bisa dilipat, dan teks angka dengan lebar digit konsisten. |

## Hasil pengujian

Pengujian menggunakan Python 3.12, Streamlit 1.68.0, Altair 6.4.0, pandas 2.3.3, dan Chromium 158 dalam mode tanpa antarmuka. Aplikasi dijalankan melalui server Streamlit lokal. Pengujian interaksi menggunakan Playwright, terpisah dari dependensi aplikasi.

| Pemeriksaan | Hasil |
|---|---|
| Integritas data | Tujuh CSV cocok byte demi byte dengan ZIP masukan. Sidik SHA-256 sumber disimpan di `tests/data.sha256`. |
| Periode dan metrik | Hitungan faktur, support, confidence dua arah, dan lift diperiksa untuk 229 pasangan di kedua periode. Angka yang tidak terdefinisi tetap kosong. Ketiga contoh cocok dengan tabel kandidat. |
| Status asli | 229 kandidat, 137 bertahan, 92 gugur, tingkat bertahan 59,83%. Daftar 137 pasangan cocok hingga identitas peringkat dengan penerapan ambang utama. |
| Halaman dan tema | Navigasi ketiga halaman, lipat dan buka sidebar, perpindahan melalui menu Light/Dark, label grafik, serta dua bagian penjelasan diuji. Pemilihan tema bundel melalui tombol panah dan Spasi berhasil. |
| Ringkasan | Ketiga pilihan menampilkan usulan, nama, serta kelima metrik untuk setiap periode sesuai CSV, dalam kedua tema. |
| EDA | Grafik bulan, produk, keranjang, negara masing-masing menampilkan 13, 10, 6, dan 10 batang. Saat opsi peringkat 2–10 aktif, grafik negara menampilkan 9 batang. Tooltip bulan menampilkan angka Indonesia. |
| Penelusuran | Pencarian SKU dan nama tanpa membedakan huruf besar atau kecil, ketiga status, batas support, confidence dan lift, pengisian otomatis ambang, reset, serta hasil kosong berhasil diuji. |
| Grafik sebar | 226 pasangan dapat digambar dalam kondisi awal. Tiga pasangan tanpa lift tetap berada di tabel. Pencarian `22502` menguji kondisi satu pasangan tanpa lift dan pesan penjelas. |
| Tabel dan detail | Pemilihan baris kedua menampilkan kandidat peringkat 2. Pemilihan kandidat peringkat 4 dari daftar mengubah detail kembali. Kandidat peringkat 7 menampilkan alasan gugur pada confidence A → B. |
| Unduhan | Unduhan browser diuji untuk 229, 137, 2, dan 1 baris. Urutan ID, nama kolom, status, serta nilai dibandingkan dengan sumber. Toleransi perbedaan numerik akibat representasi desimal sebesar 10⁻¹². |
| Responsivitas | Tiga halaman diuji pada lebar 320, 390, 768, 1.024, 1.280, dan 1.440 piksel CSS. Lebar konten utama tidak melampaui area tampilan. Tabel kandidat dapat digeser di dalam komponennya. |
| Kontras | Sepuluh kombinasi warna utama diuji secara numerik, termasuk label aktif dan kedua status. Rasio terkecil pada sampel tersebut 4,83 banding 1. |

## Menjalankan tes data

Dari direktori proyek dengan dependensi terpasang, jalankan salah satu perintah berikut.

**Windows**

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS atau Linux**

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Tujuh pengujian mencakup berkas, EDA, periode dan metrik, tiga contoh, status, pencarian, dan ekspor. Hasil akhir yang diharapkan adalah `OK`. Peringatan cache tanpa runtime Streamlit dapat muncul ketika pengujian berjalan dari terminal. Uji ini tidak membuka peramban. Untuk mengulangi pemeriksaan antarmuka, ikuti langkah di README dan cocokkan hasil dengan tabel di atas.

## Batas pengujian

- Pemeriksaan menguji tabel yang tersedia dalam paket. Pelatihan Apriori dari dataset mentah berada di notebook terpisah dan tidak diulang dalam pekerjaan antarmuka ini.
- Lebar ponsel dan tablet disimulasikan di Chromium. Perangkat fisik, Safari, Firefox, pembaca layar, dan kepatuhan WCAG secara menyeluruh belum diuji. Gunakan peramban modern yang mendukung CSS `light-dark()` dan container queries.
- Belum ada publikasi, pengujian beban banyak pengguna, atau pengujian di Streamlit Community Cloud. Uji akses dari jendela privat sesudah publikasi.
