"""
analisis_ml.py
Analisis lanjut data silikon tipe-P: regresi, prediksi, dan validasi.

Cara pakai:
    python analisis_ml.py
    python analisis_ml.py dataset_silikon_p_type.csv --prediksi 100 150 200

Model:
    1. Regresi linear   : rho = a * T + b
    2. Regresi Arrhenius: ln(rho) = ln(rho0) + (Ea / k) * (1 / T)
"""

import argparse
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

KB_EV = 8.617333262e-5  # konstanta Boltzmann (eV/K)
CSV_DEFAULT = "dataset_silikon_p_type.csv"

# Jika nama kolom CSV tidak terdeteksi otomatis, isi manual di sini
KOLOM_TEMPERATUR = None   # contoh: "Temperatur (C)"
KOLOM_RESISTIVITAS = None  # contoh: "Resistivitas (ohm cm)"

LITERATUR = {
    "Pita energi Si (Eg/2 = 0,56 eV, daerah intrinsik)": 0.56,
    "Ionisasi akseptor boron (0,045 eV, daerah ekstrinsik)": 0.045,
}


def cari_kolom(df, kata_kunci):
    for kolom in df.columns:
        nama = str(kolom).lower()
        if any(k in nama for k in kata_kunci):
            return kolom
    return None


def baca_data(path):
    """Membaca CSV dan mengembalikan array T (Kelvin) dan rho (ohm cm)."""
    df = pd.read_csv(path, sep=None, engine="python")

    kol_t = KOLOM_TEMPERATUR or cari_kolom(df, ["temp", "suhu"])
    kol_r = KOLOM_RESISTIVITAS or cari_kolom(df, ["resist", "rho", "ρ"])
    if kol_t is None or kol_r is None:
        raise ValueError(
            "Kolom temperatur/resistivitas tidak ditemukan. "
            "Isi KOLOM_TEMPERATUR dan KOLOM_RESISTIVITAS di bagian atas file. "
            "Kolom yang ada: " + ", ".join(map(str, df.columns))
        )

    t = pd.to_numeric(df[kol_t], errors="coerce")
    rho = pd.to_numeric(df[kol_r], errors="coerce")

    nama_t = str(kol_t).lower()
    if "(k)" in nama_t or nama_t.strip().endswith(" k"):
        t_kelvin = t
    else:
        t_kelvin = t + 273.15  # dianggap Celsius

    nama_r = str(kol_r).lower().replace(" ", "")
    dalam_ohm_m = ("ωm" in nama_r or "ohmm" in nama_r or "ω·m" in nama_r) and "cm" not in nama_r
    rho_ohm_cm = rho * 100 if dalam_ohm_m else rho

    data = pd.DataFrame({"T": t_kelvin, "rho": rho_ohm_cm}).dropna()
    data = data[(data["T"] > 0) & (data["rho"] > 0)].sort_values("T")
    if len(data) < 3:
        raise ValueError("Data valid kurang dari 3 baris.")
    return data["T"].to_numpy(), data["rho"].to_numpy()


def r2(y, y_hat):
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    return 1.0 if ss_tot == 0 else 1 - ss_res / ss_tot


def analisis(path=CSV_DEFAULT):
    """Menjalankan regresi dan mengembalikan hasil dalam bentuk dict."""
    t, rho = baca_data(path)

    a, b = np.polyfit(t, rho, 1)
    r2_lin = r2(rho, a * t + b)

    m, c = np.polyfit(1 / t, np.log(rho), 1)
    rho_arr = np.exp(c + m / t)
    r2_arr = r2(rho, rho_arr)
    ea = m * KB_EV

    terbaik = "arrhenius" if r2_arr >= r2_lin else "linear"

    def prediksi(t_celsius):
        tk = t_celsius + 273.15
        return float(np.exp(c + m / tk)) if terbaik == "arrhenius" else float(a * tk + b)

    return {
        "t": t, "rho": rho,
        "n": len(t),
        "linear": {"a": a, "b": b, "r2": r2_lin},
        "arrhenius": {"m": m, "c": c, "r2": r2_arr, "ea_ev": ea},
        "terbaik": terbaik,
        "prediksi": prediksi,
    }


def simpan_grafik(hasil, nama_file="hasil_regresi.png"):
    t, rho = hasil["t"], hasil["rho"]
    tt = np.linspace(t.min(), t.max(), 200)
    lin = hasil["linear"]
    arr = hasil["arrhenius"]

    plt.figure(figsize=(8, 5))
    plt.scatter(t - 273.15, rho, label="Data pengukuran", color="#0369a1")
    plt.plot(tt - 273.15, lin["a"] * tt + lin["b"], label="Regresi linear", color="#16a34a")
    plt.plot(tt - 273.15, np.exp(arr["c"] + arr["m"] / tt), label="Regresi Arrhenius", color="#dc2626")
    plt.xlabel("Temperatur (°C)")
    plt.ylabel("Resistivitas (Ω·cm)")
    plt.title("Regresi Resistivitas Silikon Tipe-P")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(nama_file, dpi=150)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Analisis regresi silikon tipe-P")
    parser.add_argument("csv", nargs="?", default=CSV_DEFAULT)
    parser.add_argument("--prediksi", nargs="*", type=float, default=[],
                        help="temperatur (°C) yang ingin diprediksi")
    args = parser.parse_args()

    try:
        hasil = analisis(args.csv)
    except Exception as err:  # noqa: BLE001
        print("Gagal:", err)
        sys.exit(1)

    lin, arr = hasil["linear"], hasil["arrhenius"]
    print(f"Jumlah data        : {hasil['n']}")
    print(f"Linear             : rho = {lin['a']:.4g} T + {lin['b']:.4g}   (R2 = {lin['r2']:.4f})")
    print(f"Arrhenius          : ln rho = {arr['c']:.4g} + {arr['m']:.4g}/T   (R2 = {arr['r2']:.4f})")
    print(f"Energi aktivasi Ea : {arr['ea_ev']:.4f} eV")
    print(f"Model terbaik      : {hasil['terbaik']}")

    print("\nValidasi dengan literatur:")
    if arr["ea_ev"] > 0:
        for nama, nilai in LITERATUR.items():
            selisih = abs(arr["ea_ev"] - nilai) / nilai * 100
            print(f"  {nama}: selisih {selisih:.1f} %")
    else:
        print("  Ea tidak dapat dibandingkan (resistivitas naik terhadap temperatur).")

    for tc in args.prediksi:
        rho_pred = hasil["prediksi"](tc)
        print(f"\nPrediksi pada {tc:g} °C: rho = {rho_pred:.4g} Ω·cm, sigma = {100 / rho_pred:.4g} S/m")

    simpan_grafik(hasil)
    print("\nGrafik tersimpan: hasil_regresi.png")


if __name__ == "__main__":
    main()
