# Web Semikondukto – Semiconductor Analyzer

## Anggota Kelompok

**Kelas Fisika B, Universitas Pendidikan Indonesia**

1. Dea Rizky Aulia (2607047)
2. Shella Putri Nur Aini (2603242)

## Deskripsi Proyek
## Rumusan Masalah

Bagaimana pengaruh temperatur terhadap resistivitas dan konduktivitas silikon tipe-P, dan berapa energi aktivasi yang dapat diperoleh dari data tersebut?

## Metode Analisis Lanjut

- **Regresi linear:** ρ = a·T + b
- **Regresi Arrhenius:** ln ρ = ln ρ₀ + (Ea/k)(1/T). Dari kemiringan grafik diperoleh energi aktivasi (Ea).
- **Prediksi:** menghitung resistivitas dan konduktivitas pada temperatur yang belum terukur.
- **Validasi:** Ea hasil regresi dibandingkan dengan nilai literatur (celah pita Si dan energi ionisasi boron), lengkap dengan selisih relatif.

## Cara Menjalankan Program Python

```bash
pip install -r requirements.txt
python analisis_ml.py dataset_silikon_p_type.csv --prediksi 100 150
```

Program akan mencetak persamaan regresi, nilai R², energi aktivasi, hasil validasi, dan menyimpan grafik `hasil_regresi.png`.
Web Semikondukto merupakan aplikasi berbasis web yang dikembangkan untuk membantu menganalisis karakteristik listrik material semikonduktor berdasarkan data temperatur dan resistivitas.

Aplikasi ini dibuat menggunakan Python dan Flask dengan tampilan dashboard interaktif.

## Tujuan
1. Memahami hubungan temperatur dengan resistivitas semikonduktor.
2. Mengolah dataset secara otomatis.
3. Menghitung nilai konduktivitas material.
4. Menampilkan hasil analisis dalam bentuk grafik dan tabel.

## Fitur Utama
- Upload dataset berformat CSV dan Excel (.xlsx).
- Validasi format dan kolom dataset.
- Konversi temperatur Celsius ke Kelvin.
- Konversi resistivitas Ω·cm ke Ω·m.
- Perhitungan konduktivitas listrik.
- Perhitungan statistik data.
- Visualisasi grafik dan tabel hasil analisis.

## Teknologi yang Digunakan
- Python
- Flask
- HTML
- CSS
- JavaScript
- Chart.js
- OpenPyXL

## Format Dataset
Dataset harus memiliki kolom:
- `Temperatur_C`
- `Resistivitas_Ohm_cm`

## Rumus Perhitungan

Konversi temperatur:

T(K) = T(°C) + 273,15

Konversi resistivitas:

ρ(Ω·m) = ρ(Ω·cm) × 0,01

Konduktivitas:

σ = 1/ρ

## Struktur Proyek
- `web_app.py` – Program backend Flask.
- `templates/` – Folder halaman HTML.
- `requirements.txt` – Daftar dependensi Python.
- `dataset_silikon_p_type.csv` – Dataset analisis.

## Sumber Data

1. Ioffe Institute. *NSM Archive: Silicon (Si), Band structure and carrier concentration.* [https://www.ioffe.ru/SVA/NSM/Semicond/Si/bandstr.html](https://www.ioffe.ru/SVA/NSM/Semicond/Si/bandstr.html)
2. CERN. *General Characteristics of Silicon.* [https://ssd-rd.web.cern.ch/Data/Si-General.html](https://ssd-rd.web.cern.ch/Data/Si-General.html)
3. BYU Cleanroom. *Semiconductor Constants.* [https://www.cleanroom.byu.edu/Semiconductor-Constants](https://www.cleanroom.byu.edu/Semiconductor-Constants)
4. Pearson, G. L. & Bardeen, J. (1949). *Phys. Rev.* 75, 865.

## Pengembang
Proyek ini dikembangkan sebagai bagian dari tugas UAS kelompok pada bidang Fisika.

**Nama Proyek:** Web Semikondukto  
**Nama Aplikasi:** Semiconductor Analyzer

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
    H --> I[Menampilkan Grafik dan Tabel]
    I --> J([SELESAI])
```
