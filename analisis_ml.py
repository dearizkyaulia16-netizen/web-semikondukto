"""
analisis_ml.py
Analisis lanjut data silikon tipe-P: regresi, prediksi, validasi, interpretasi.

Dipakai dengan dua cara:
    1. Lewat terminal:
           python analisis_ml.py
           python analisis_ml.py dataset_silikon_p_type.csv --prediksi 100 150
    2. Diimpor oleh web_app.py (Flask).

Model:
    1. Regresi linear   : rho = a * T + b
    2. Regresi Arrhenius: ln(rho) = ln(rho0) + (Ea / k) * (1 / T)
"""

import argparse
import base64
import io
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

KB_EV = 8.617333262e-5  # konstanta Boltzmann (eV/K)
CSV_DEFAULT = "dataset_silikon_p_type.csv"

# Nama kolom sesuai dataset proyek ini
KOLOM_TEMPERATUR = "Temperatur_C"
KOLOM_RESISTIVITAS = "Resistivitas_Ohm_cm"

LITERATUR = {
    "Pita energi Si (Eg/2 = 0,56 eV, daerah intrinsik)": 0.56,
    "Ionisasi akseptor boron (0,045 eV, daerah ekstrinsik)": 0.045,
}


# ---------------------------------------------------------------
# MEMBACA DATA (untuk pemakaian lewat terminal)
# ---------------------------------------------------------------
def baca_data(path):
    """Membaca CSV dan mengembalikan array T (Kelvin) dan rho (ohm cm)."""
    df = pd.read_csv(path, sep=None, engine="python")

    if KOLOM_TEMPERATUR not in df.columns or KOLOM_RESISTIVITAS not in df.columns:
        raise ValueError(
            f"Kolom harus bernama {KOLOM_TEMPERATUR} dan {KOLOM_RESISTIVITAS}. "
            "Kolom yang ada: " + ", ".join(map(str, df.columns))
        )

    t_c = pd.to_numeric(df[KOLOM_TEMPERATUR], errors="coerce")
    rho = pd.to_numeric(df[KOLOM_RESISTIVITAS], errors="coerce")

    data = pd.DataFrame({"T": t_c + 273.15, "rho": rho}).dropna()
    data = data[(data["T"] > 0) & (data["rho"] > 0)].sort_values("T")
    return data["T"].to_numpy(), data["rho"].to_numpy()


# ---------------------------------------------------------------
# REGRESI
# ---------------------------------------------------------------
def r2(y, y_hat):
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    return 1.0 if ss_tot == 0 else float(1 - ss_res / ss_tot)


def hitung_regresi(t_kelvin, rho):
    """
    Menghitung regresi linear dan Arrhenius.
    t_kelvin : temperatur dalam Kelvin
    rho      : resistivitas dalam ohm cm
    """
    t = np.asarray(t_kelvin, dtype=float)
    rho = np.asarray(rho, dtype=float)

    urut = np.argsort(t)
    t, rho = t[urut], rho[urut]

    if len(t) < 3:
        raise ValueError("Regresi membutuhkan minimal 3 data.")
    if np.ptp(t) == 0:
        raise ValueError("Regresi tidak bisa dihitung karena semua temperatur sama.")

    a, b = np.polyfit(t, rho, 1)
    r2_lin = r2(rho, a * t + b)

    m, c = np.polyfit(1 / t, np.log(rho), 1)
    r2_arr = r2(rho, np.exp(c + m / t))
    ea = m * KB_EV

    terbaik = "arrhenius" if r2_arr >= r2_lin else "linear"

    def prediksi(t_celsius):
        tk = t_celsius + 273.15
        if terbaik == "arrhenius":
            return float(np.exp(c + m / tk))
        return float(a * tk + b)

    return {
        "t": t,
        "rho": rho,
        "n": int(len(t)),
        "linear": {"a": float(a), "b": float(b), "r2": r2_lin},
        "arrhenius": {"m": float(m), "c": float(c), "r2": r2_arr, "ea_ev": float(ea)},
        "terbaik": terbaik,
        "prediksi": prediksi,
    }


def analisis(path=CSV_DEFAULT):
    """Membaca CSV lalu menjalankan regresi."""
    t, rho = baca_data(path)
    return hitung_regresi(t, rho)


# ---------------------------------------------------------------
# PREDIKSI, VALIDASI, INTERPRETASI
# ---------------------------------------------------------------
def prediksi_suhu(hasil, t_celsius):
    """Prediksi resistivitas dan konduktivitas pada suhu tertentu (derajat C)."""
    rho = hasil["prediksi"](t_celsius)
    if not np.isfinite(rho) or rho <= 0:
        return None
    tk = t_celsius + 273.15
    return {
        "suhu_c": float(t_celsius),
        "rho_ohm_cm": float(rho),
        "sigma_s_m": float(100 / rho),
        "ekstrapolasi": bool(tk < hasil["t"].min() or tk > hasil["t"].max()),
    }


def validasi(hasil):
    """Membandingkan energi aktivasi dengan nilai literatur."""
    ea = hasil["arrhenius"]["ea_ev"]
    if ea <= 0:
        return []
    return [
        {
            "nama": nama,
            "literatur_ev": nilai,
            "selisih_persen": float(abs(ea - nilai) / nilai * 100),
        }
        for nama, nilai in LITERATUR.items()
    ]


def interpretasi(hasil):
    """Teks penjelasan fisika berdasarkan arah data."""
    a = hasil["linear"]["a"]
    if a > 0:
        teks = (
            f"Resistivitas naik seiring kenaikan temperatur (laju rata-rata {a:.4g} ohm cm per K), "
            "sehingga konduktivitas turun. Ini khas daerah ekstrinsik, saat dopan sudah "
            "terionisasi penuh sehingga jumlah pembawa muatan hampir tetap, sedangkan "
            "mobilitas turun akibat hamburan fonon. "
        )
    else:
        teks = (
            f"Resistivitas turun seiring kenaikan temperatur (laju rata-rata {abs(a):.4g} ohm cm per K), "
            "sehingga konduktivitas naik. Ini khas perilaku semikonduktor: eksitasi termal "
            "menambah jumlah pembawa muatan (ionisasi akseptor atau pasangan elektron-hole). "
        )

    r2_terbaik = (
        hasil["arrhenius"]["r2"] if hasil["terbaik"] == "arrhenius" else hasil["linear"]["r2"]
    )
    if r2_terbaik < 0.8:
        teks += (
            "Kedua model kurang cocok (R2 di bawah 0,8). Kemungkinan data mencakup lebih dari "
            "satu daerah (freeze-out, ekstrinsik, dan intrinsik), sehingga sebaiknya dianalisis "
            "per rentang temperatur."
        )
    else:
        teks += f"Model {hasil['terbaik']} cocok dengan data (R2 = {r2_terbaik:.4f})."
    return teks


def ringkasan(hasil):
    """Hasil regresi dalam bentuk dict sederhana (aman untuk JSON dan template)."""
    return {
        "n": hasil["n"],
        "rentang_c": [float(hasil["t"].min() - 273.15), float(hasil["t"].max() - 273.15)],
        "linear": hasil["linear"],
        "arrhenius": hasil["arrhenius"],
        "terbaik": hasil["terbaik"],
        "validasi": validasi(hasil),
        "interpretasi": interpretasi(hasil),
    }


# ---------------------------------------------------------------
# GRAFIK
# ---------------------------------------------------------------
def simpan_grafik(hasil, target="hasil_regresi.png"):
    """Menyimpan grafik ke file (nama file) atau ke buffer (BytesIO)."""
    t, rho = hasil["t"], hasil["rho"]
    tt = np.linspace(t.min(), t.max(), 200)
    lin = hasil["linear"]
    arr = hasil["arrhenius"]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(t - 273.15, rho, label="Data pengukuran", color="#0369a1")
    ax.plot(tt - 273.15, lin["a"] * tt + lin["b"], label="Regresi linear", color="#16a34a")
    ax.plot(tt - 273.15, np.exp(arr["c"] + arr["m"] / tt), label="Regresi Arrhenius", color="#dc2626")
    ax.set_xlabel("Temperatur (°C)")
    ax.set_ylabel("Resistivitas (Ω·cm)")
    ax.set_title("Regresi Resistivitas Silikon Tipe-P")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(target, dpi=150, format="png")
    plt.close(fig)


def grafik_base64(hasil):
    """Grafik dalam bentuk teks base64, untuk ditampilkan langsung di halaman web."""
    buffer = io.BytesIO()
    simpan_grafik(hasil, buffer)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


# ---------------------------------------------------------------
# TERMINAL
# ---------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Analisis regresi silikon tipe-P")
    parser.add_argument("csv", nargs="?", default=CSV_DEFAULT)
    parser.add_argument("--prediksi", nargs="*", type=float, default=[],
                        help="temperatur (derajat C) yang ingin diprediksi")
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
    daftar = validasi(hasil)
    if daftar:
        for v in daftar:
            print(f"  {v['nama']}: selisih {v['selisih_persen']:.1f} %")
    else:
        print("  Ea tidak dapat dibandingkan (resistivitas naik terhadap temperatur).")

    print("\nInterpretasi:")
    print(" ", interpretasi(hasil))

    for tc in args.prediksi:
        p = prediksi_suhu(hasil, tc)
        if p is None:
            print(f"\nPrediksi pada {tc:g} C: tidak valid")
            continue
        catatan = "  (ekstrapolasi, kurang andal)" if p["ekstrapolasi"] else ""
        print(f"\nPrediksi pada {tc:g} C: rho = {p['rho_ohm_cm']:.4g} ohm cm, "
              f"sigma = {p['sigma_s_m']:.4g} S/m{catatan}")

    simpan_grafik(hasil)
    print("\nGrafik tersimpan: hasil_regresi.png")


if __name__ == "__main__":
    main()
