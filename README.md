# Web Semikondukto – Penganalisis Semikonduktor

**Kelas Fisika B, Universitas Pendidikan Indonesia**

Website: https://dearizkyaulia16-netizen.github.io/web-semikondukto/

## Anggota Kelompok

| No | Nama | NIM |
|----|------|-----|
| 1  | Dea Rizky Aulia | 2607047 |
| 2  | Shella Putri Nur Aini | 2603242 |

## Deskripsi Proyek

Web Semikondukto merupakan aplikasi berbasis web yang dikembangkan untuk membantu menganalisis karakteristik listrik material semikonduktor berdasarkan data suhu dan resistivitas.

Tampilan dashboard interaktif dibuat dengan HTML, CSS, dan JavaScript, sedangkan pengolahan dan analisis data dengan Python tersedia pada `web_app.py` dan `analisis_ml.py`.

## Rumusan Masalah

Bagaimana pengaruh temperatur terhadap resistivitas dan konduktivitas silikon tipe-P, dan berapa energi aktivasi yang dapat diperoleh dari data tersebut?

## Tujuan

1. Memahami hubungan suhu dengan resistivitas semikonduktor.
2. Mengolah dataset secara otomatis.
3. Menghitung nilai konduktivitas bahan.
4. Menampilkan hasil analisis dalam bentuk grafik dan tabel.
5. Memprediksi resistivitas pada suhu yang belum terukur dengan analisis regresi.

## Fitur Utama

- Upload dataset berformat CSV dan Excel (.xlsx).
- Validasi format dan kolom dataset.
- Konversi suhu Celcius ke Kelvin.
- Konversi resistivitas dari Ω·cm ke Ω·m.
- Perhitungan konduktivitas (σ = 1/ρ).
- Statistik data: jumlah data, resistivitas rata-rata, minimum, dan maksimum.
- Grafik temperatur terhadap resistivitas dan konduktivitas.
- Visualisasi dinamis dengan animasi (play, pause, reset).
- Tabel data pengukuran dengan fitur pencarian.
- Analisis lanjut: regresi linear dan Arrhenius, prediksi, validasi, dan interpretasi.
- Learning Center berisi materi dasar fisika semikonduktor.

## Teknologi

| Bagian | Teknologi |
|--------|-----------|
| Tampilan (GUI) | HTML, CSS, JavaScript |
| Grafik | Chart.js |
| Pembacaan file | PapaParse (CSV), SheetJS (Excel) |
| Pengolahan data | Python (`web_app.py`, `analisis_ml.py`) |
| Publikasi | GitHub Pages |

## Struktur Proyek

```
web-semikondukto/
├── index.html                  # halaman utama website
├── app.js                      # logika upload, perhitungan, grafik, dan tabel
├── desktop.js                  # tampilan desktop (jendela dan taskbar)
├── analysis.js                 # regresi, prediksi, validasi, interpretasi
├── analisis_ml.py              # analisis regresi dengan Python
├── web_app.py                  # aplikasi Python
├── dataset_silikon_p_type.csv  # dataset silikon tipe-P
├── requirements.txt            # daftar library Python
└── templat/                    # template halaman
```

## Metode Analisis Lanjut

**Regresi linear**

```
ρ = a · T + b
```

Menunjukkan laju perubahan rata-rata resistivitas terhadap temperatur.

**Regresi Arrhenius**

```
ln ρ = ln ρ₀ + (Ea / k) · (1 / T)
```

Dari grafik ln ρ terhadap 1/T diperoleh garis lurus. Kemiringannya dikalikan konstanta Boltzmann (k = 8,617 × 10⁻⁵ eV/K) menghasilkan **energi aktivasi (Ea)**.

**Ukuran kecocokan model**

Nilai R² digunakan untuk membandingkan kedua model. Model dengan R² lebih tinggi dipakai untuk prediksi.

**Prediksi**

Resistivitas pada temperatur tertentu dihitung dari model terbaik. Konduktivitas diperoleh dari σ = 1/ρ. Prediksi di luar rentang data diberi peringatan karena merupakan ekstrapolasi.

## Validasi dan Interpretasi

**Validasi.** Energi aktivasi hasil regresi dibandingkan dengan nilai literatur:

- Pita energi silikon: Eg ≈ 1,12 eV, sehingga Ea ≈ Eg/2 ≈ 0,56 eV (daerah intrinsik).
- Ionisasi akseptor boron dalam silikon: ≈ 0,045 eV (daerah ekstrinsik).

Selisih relatif dihitung dalam persen. Pembandingan hanya bermakna jika resistivitas turun terhadap kenaikan temperatur.

**Interpretasi.**

- Jika resistivitas naik terhadap temperatur: dopan sudah terionisasi penuh sehingga jumlah pembawa muatan hampir tetap, sedangkan mobilitas turun akibat hamburan fonon.
- Jika resistivitas turun terhadap temperatur: eksitasi termal menambah jumlah pembawa muatan sehingga konduktivitas naik.

## Cara Menjalankan

**Versi website.** Buka https://dearizkyaulia16-netizen.github.io/web-semikondukto/ lalu:

1. Buka menu **Electric Analyzer**, upload file dataset (CSV atau Excel), dan klik **Analisis Data**.
2. Buka menu **Wave Laboratory** untuk melihat grafik, animasi, serta hasil regresi dan prediksi.
3. Buka menu **Material Database** untuk melihat tabel data.

**Versi Python (analisis regresi).**

```bash
pip install -r requirements.txt
python analisis_ml.py dataset_silikon_p_type.csv --prediksi 100 150
```

Program mencetak persamaan regresi, nilai R², energi aktivasi, hasil validasi, dan menyimpan grafik `hasil_regresi.png`.

**Versi Python (aplikasi web lokal).**

```bash
pip install -r requirements.txt
python web_app.py
```

Lalu buka alamat yang tampil di terminal (biasanya http://127.0.0.1:5000).

## Dokumentasi

### 1. Flowchart Pembuatan Website

```mermaid
flowchart TD
    A([MULAI]) --> B[Identifikasi Kebutuhan Website]
    B --> C[Persiapan Dataset Semikonduktor]
    C --> D[Perancangan Antarmuka Website]
    D --> E[Pembuatan Struktur HTML dan Desain CSS]
    E --> F[Pembuatan JavaScript untuk Analisis Data]
    F --> G[Integrasi Grafik, Statistik, dan Tabel]
    G --> H[Pengujian Fitur Website]
    H --> I[Upload File ke Repository GitHub]
    I --> J[Publikasi melalui GitHub Pages]
    J --> K[Website Siap Digunakan]
    K --> L([SELESAI])
```

### 2. Flowchart Alur Sistem

```mermaid
flowchart TD
    A([MULAI]) --> B[Pengguna Membuka Website]
    B --> C[Upload Dataset CSV atau Excel]
    C --> D{Format dan Kolom Dataset Valid?}
    D -- Tidak --> E[Tampilkan Pesan Error]
    E --> C
    D -- Ya --> F[Konversi Temperatur dan Resistivitas]
    F --> G[Perhitungan Konduktivitas]
    G --> H[Perhitungan Statistik Data]
    H --> I[Regresi, Prediksi, dan Validasi]
    I --> J[Menampilkan Grafik dan Tabel]
    J --> K([SELESAI])
```

## Sumber Data

1. Ioffe Institute. *NSM Archive: Silicon (Si), Band structure and carrier concentration.* [https://www.ioffe.ru/SVA/NSM/Semicond/Si/bandstr.html](https://www.ioffe.ru/SVA/NSM/Semicond/Si/bandstr.html)
2. CERN. *General Characteristics of Silicon.* [https://ssd-rd.web.cern.ch/Data/Si-General.html](https://ssd-rd.web.cern.ch/Data/Si-General.html)
3. BYU Cleanroom. *Semiconductor Constants.* [https://www.cleanroom.byu.edu/Semiconductor-Constants](https://www.cleanroom.byu.edu/Semiconductor-Constants)
4. Pearson, G. L. & Bardeen, J. (1949). *Phys. Rev.* 75, 865.
