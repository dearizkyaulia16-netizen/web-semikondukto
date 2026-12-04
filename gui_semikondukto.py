"""GUI Desktop - Web Semikondukto (Penganalisis Semikonduktor)
Kelas Fisika B, Universitas Pendidikan Indonesia
Jalankan: python gui_semikondukto.py
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

KB = 8.617333262e-5      # konstanta Boltzmann (eV/K)
EG_HALF = 0.56           # Eg(Si)/2 = 1,12/2 eV


def muat_data(path):
    """Baca CSV/XLSX, kembalikan (suhu_C, resistivitas_ohm_cm)."""
    if path.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    kol = {c.lower(): c for c in df.columns}
    ct = next((kol[k] for k in kol if "temp" in k), None)
    cr = next((kol[k] for k in kol if "resist" in k), None)
    if ct is None or cr is None:
        raise ValueError("Kolom 'Temperatur' dan 'Resistivitas' tidak ditemukan.")
    d = df[[ct, cr]].apply(pd.to_numeric, errors="coerce").dropna()
    d = d[d[cr] > 0]
    if len(d) < 10:
        raise ValueError("Data valid kurang dari 10 baris.")
    return d[ct].to_numpy(float), d[cr].to_numpy(float)


def r2(y, p):
    return 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def latih(T, rho):
    """Regresi linear (rho vs T) dan Arrhenius (ln rho vs 1/T)."""
    a, b = np.polyfit(T, rho, 1)
    m, c = np.polyfit(1 / T, np.log(rho), 1)
    return {"lin": (a, b), "arr": (m, c),
            "p_lin": lambda t: a * np.asarray(t) + b,
            "p_arr": lambda t: np.exp(c + m / np.asarray(t))}


def analisis(t_c, rho):
    T = t_c + 273.15
    idx = np.random.default_rng(42).permutation(len(T))
    n = int(len(T) * 0.8)
    tr, te = idx[:n], idx[n:]
    mt = latih(T[tr], rho[tr])
    hasil = {
        "lin_tr": r2(rho[tr], mt["p_lin"](T[tr])), "lin_te": r2(rho[te], mt["p_lin"](T[te])),
        "arr_tr": r2(rho[tr], mt["p_arr"](T[tr])), "arr_te": r2(rho[te], mt["p_arr"](T[te])),
        "n_tr": n, "n_te": len(te),
    }
    semua = latih(T, rho)
    hasil["model"] = semua
    hasil["Ea"] = semua["arr"][0] * KB
    hasil["selisih"] = abs(hasil["Ea"] - EG_HALF) / EG_HALF * 100
    hasil["T"], hasil["rho"] = T, rho
    return hasil


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Web Semikondukto - GUI Desktop")
        self.geometry("1100x700")
        self.hasil = None

        kiri = ttk.Frame(self, padding=10)
        kiri.pack(side="left", fill="y")
        ttk.Label(kiri, text="Penganalisis Semikonduktor", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(kiri, text="Silikon tipe-P: suhu vs resistivitas").pack(anchor="w", pady=(0, 10))
        ttk.Button(kiri, text="Buka Dataset (CSV / Excel)", command=self.buka).pack(fill="x", pady=3)
        self.lbl_file = ttk.Label(kiri, text="Belum ada file", wraplength=300)
        self.lbl_file.pack(anchor="w", pady=3)

        self.teks = tk.Text(kiri, width=42, height=22, wrap="word", font=("Consolas", 10))
        self.teks.pack(pady=8)

        ttk.Label(kiri, text="Prediksi resistivitas pada suhu (C):").pack(anchor="w")
        baris = ttk.Frame(kiri)
        baris.pack(fill="x")
        self.ent = ttk.Entry(baris, width=10)
        self.ent.insert(0, "99")
        self.ent.pack(side="left")
        ttk.Button(baris, text="Prediksi", command=self.prediksi).pack(side="left", padx=6)
        self.lbl_pred = ttk.Label(kiri, text="", wraplength=300, justify="left")
        self.lbl_pred.pack(anchor="w", pady=6)

        kanan = ttk.Frame(self, padding=10)
        kanan.pack(side="right", fill="both", expand=True)
        self.fig = Figure(figsize=(7, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title("Muat dataset untuk menampilkan grafik")
        self.canvas = FigureCanvasTkAgg(self.fig, master=kanan)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def buka(self):
        path = filedialog.askopenfilename(filetypes=[("Dataset", "*.csv *.xlsx *.xls")])
        if not path:
            return
        try:
            t_c, rho = muat_data(path)
            self.hasil = analisis(t_c, rho)
        except Exception as e:
            messagebox.showerror("Gagal memuat data", str(e))
            return
        self.lbl_file.config(text=path.split("/")[-1].split("\\")[-1])
        self.tampil(t_c, rho)

    def tampil(self, t_c, rho):
        h = self.hasil
        terbaik = "Arrhenius" if h["arr_te"] >= h["lin_te"] else "linear"
        self.teks.delete("1.0", "end")
        self.teks.insert("end",
            f"Jumlah data   : {len(rho):,}\n"
            f"Rentang suhu  : {t_c.min():.1f} s.d. {t_c.max():.1f} C\n"
            f"Resistivitas  : {rho.min():.4g} s.d. {rho.max():.4g} ohm.cm\n\n"
            f"DATA LATIH {h['n_tr']:,} | DATA UJI {h['n_te']:,}\n"
            f"R2 linear     : latih {h['lin_tr']:.4f} | uji {h['lin_te']:.4f}\n"
            f"R2 Arrhenius  : latih {h['arr_tr']:.4f} | uji {h['arr_te']:.4f}\n\n"
            f"Model terbaik : regresi {terbaik}\n"
            f"Energi aktivasi Ea = {h['Ea']:.4f} eV\n"
            f"Literatur Eg/2     = {EG_HALF:.2f} eV\n"
            f"Selisih            = {h['selisih']:.1f} %\n")
        T = h["T"]
        xs = np.linspace(T.min(), T.max(), 200)
        m = h["model"]
        step = max(1, len(T) // 1500)
        self.ax.clear()
        self.ax.scatter(t_c[::step], rho[::step], s=6, alpha=0.4, label="Data")
        self.ax.plot(xs - 273.15, m["p_lin"](xs), color="green", lw=2, label="Regresi linear")
        self.ax.plot(xs - 273.15, m["p_arr"](xs), "r--", lw=2, label="Regresi Arrhenius")
        self.ax.set_ylim(-0.1 * rho.max(), rho.max() * 1.05)
        self.ax.set_xlabel("Temperatur (C)")
        self.ax.set_ylabel("Resistivitas (ohm.cm)")
        self.ax.set_title("Data dan kurva model")
        self.ax.legend()
        self.fig.tight_layout()
        self.canvas.draw()

    def prediksi(self):
        if not self.hasil:
            messagebox.showinfo("Info", "Muat dataset terlebih dahulu.")
            return
        try:
            tc = float(self.ent.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Salah", "Masukkan angka suhu yang valid.")
            return
        tk_ = tc + 273.15
        if tk_ <= 0:
            messagebox.showerror("Salah", "Suhu harus di atas 0 K.")
            return
        p = float(self.hasil["model"]["p_arr"](tk_))
        sigma = 1 / (p * 0.01)
        T = self.hasil["T"] - 273.15
        peringatan = ""
        if tc < T.min() or tc > T.max():
            peringatan = "\nPeringatan: di luar rentang data (ekstrapolasi)."
        self.lbl_pred.config(text=f"Arrhenius: rho = {p:,.2f} ohm.cm\nsigma = {sigma:.6f} S/m{peringatan}")


if __name__ == "__main__":
    App().mainloop()
