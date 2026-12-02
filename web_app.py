from flask import Flask, jsonify, render_template, render_template_string, request
import csv
from io import StringIO
from openpyxl import load_workbook

from analisis_ml import (
    grafik_base64,
    hitung_regresi,
    prediksi_suhu,
    ringkasan,
)

app = Flask(__name__)


class DataError(Exception):
    """Kesalahan pada dataset yang pesannya langsung ditampilkan ke pengguna."""


# ---------------------------------------------------------------
# FUNGSI BANTU: MEMBACA DAN MENGOLAH DATASET
# ---------------------------------------------------------------
def baca_baris_data(file):
    """Membaca file CSV atau Excel menjadi daftar baris (dictionary)."""
    nama_file = file.filename.lower()

    # MEMBACA FILE CSV
    if nama_file.endswith(".csv"):
        isi_file = file.stream.read().decode("utf-8-sig")
        pembaca = csv.DictReader(StringIO(isi_file))
        return list(pembaca)

    # MEMBACA FILE EXCEL
    if nama_file.endswith(".xlsx"):
        workbook = load_workbook(file, data_only=True)
        sheet = workbook.active

        baris = list(sheet.values)

        if not baris:
            raise DataError("Dataset kosong.")

        header = [
            str(nama).strip() if nama is not None else ""
            for nama in baris[0]
        ]

        return [dict(zip(header, row)) for row in baris[1:]]

    raise DataError("Format file harus CSV atau Excel (.xlsx).")


def olah_data(baris_data):
    """Memeriksa kolom lalu menghitung konversi satuan dan konduktivitas."""
    if not baris_data:
        raise DataError("Dataset tidak memiliki data.")

    kolom = list(baris_data[0].keys())

    if "Temperatur_C" not in kolom or "Resistivitas_Ohm_cm" not in kolom:
        raise DataError("Kolom harus bernama Temperatur_C dan Resistivitas_Ohm_cm.")

    data = []

    for row in baris_data:
        temperatur = float(row["Temperatur_C"])
        resistivitas = float(row["Resistivitas_Ohm_cm"])

        if resistivitas <= 0:
            raise ValueError("Resistivitas harus lebih besar dari nol.")

        temperatur_k = temperatur + 273.15
        resistivitas_ohm_m = resistivitas * 0.01
        konduktivitas = 1 / resistivitas_ohm_m

        data.append({
            "Temperatur_C": temperatur,
            "Temperatur_K": temperatur_k,
            "Resistivitas_Ohm_cm": resistivitas,
            "Resistivitas_Ohm_m": resistivitas_ohm_m,
            "Konduktivitas_S_m": konduktivitas
        })

    return data


def ambil_data_dari_request():
    """Mengambil file dari form lalu mengolahnya."""
    file = request.files.get("file")

    if file is None or file.filename == "":
        raise DataError("Silakan pilih file dataset terlebih dahulu.")

    return olah_data(baca_baris_data(file))


def regresi_dari_data(data):
    """Menjalankan regresi dari data yang sudah diolah."""
    return hitung_regresi(
        [row["Temperatur_K"] for row in data],
        [row["Resistivitas_Ohm_cm"] for row in data],
    )


# ---------------------------------------------------------------
# HALAMAN UTAMA DAN ANALISIS (SAMA SEPERTI SEBELUMNYA)
# ---------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analisis", methods=["POST"])
def analisis():
    try:
        data = ambil_data_dari_request()

        # STATISTIK
        nilai_resistivitas = [
            row["Resistivitas_Ohm_cm"] for row in data
        ]

        rata_rata = sum(nilai_resistivitas) / len(nilai_resistivitas)
        minimum = min(nilai_resistivitas)
        maksimum = max(nilai_resistivitas)

        # REGRESI (tambahan; jika gagal, halaman tetap tampil seperti biasa)
        try:
            regresi = ringkasan(regresi_dari_data(data))
        except Exception:
            regresi = None

        return render_template(
            "index.html",
            data=data,
            rata_rata=rata_rata,
            minimum=minimum,
            maksimum=maksimum,
            jumlah=len(data),
            regresi=regresi,
            hasil=True
        )

    except DataError as e:
        return render_template("index.html", error=str(e))

    except Exception as e:
        return render_template(
            "index.html",
            error=f"Data gagal dianalisis: {e}"
        )


# ---------------------------------------------------------------
# HALAMAN BARU: ANALISIS LANJUT (REGRESI, PREDIKSI, VALIDASI)
# Buka di http://127.0.0.1:5000/regresi
# ---------------------------------------------------------------
HALAMAN_REGRESI = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analisis Lanjut - Regresi</title>
<style>
    body {
        font-family: "Segoe UI", Arial, sans-serif;
        background: #f4f7fb;
        color: #1e293b;
        margin: 0;
        padding: 30px;
    }
    .kotak {
        max-width: 950px;
        margin: 0 auto;
        background: #ffffff;
        border: 1px solid #dbe3ed;
        border-radius: 12px;
        padding: 28px;
    }
    h1 {
        margin-top: 0;
        font-size: 24px;
    }
    h2 {
        margin-top: 28px;
        font-size: 18px;
        color: #0369a1;
    }
    form {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        align-items: center;
        margin: 18px 0;
    }
    input {
        padding: 10px;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
    }
    button {
        background: #0369a1;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 11px 20px;
        font-weight: bold;
        cursor: pointer;
    }
    button:hover {
        background: #075985;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
    }
    th {
        background: #eaf2fa;
        color: #075985;
        padding: 10px;
        text-align: left;
        border: 1px solid #dbe3ed;
    }
    td {
        padding: 10px;
        border: 1px solid #e2e8f0;
    }
    .error {
        background: #fee2e2;
        color: #b91c1c;
        padding: 12px;
        border-radius: 8px;
        margin-top: 12px;
    }
    img {
        max-width: 100%;
        margin-top: 10px;
        border: 1px solid #dbe3ed;
        border-radius: 8px;
    }
    a {
        color: #0369a1;
    }
</style>
</head>
<body>
<div class="kotak">
    <h1>🤖 Analisis Lanjut: Regresi dan Prediksi</h1>
    <p>Upload dataset (kolom <b>Temperatur_C</b> dan <b>Resistivitas_Ohm_cm</b>). Suhu prediksi boleh dikosongkan.</p>

    <form method="post" enctype="multipart/form-data">
        <input type="file" name="file" accept=".csv,.xlsx" required>
        <input type="number" name="suhu" step="any" placeholder="Prediksi pada suhu (°C)" value="{{ suhu }}">
        <button type="submit">Analisis</button>
    </form>

    {% if error %}
    <div class="error">{{ error }}</div>
    {% endif %}

    {% if r %}
    <p>Jumlah data: <b>{{ r.n }}</b> titik, rentang {{ "%.1f"|format(r.rentang_c[0]) }} sampai {{ "%.1f"|format(r.rentang_c[1]) }} °C.
       Model terbaik: <b>{{ r.terbaik }}</b>.</p>

    <h2>Grafik</h2>
    <img src="data:image/png;base64,{{ grafik }}" alt="Grafik regresi">

    <h2>Hasil Model</h2>
    <table>
        <tr><th>Model</th><th>Persamaan</th><th>R²</th></tr>
        <tr>
            <td>Linear (ρ terhadap T)</td>
            <td>ρ = {{ "%.5g"|format(r.linear.a) }} · T + {{ "%.5g"|format(r.linear.b) }}</td>
            <td>{{ "%.4f"|format(r.linear.r2) }}</td>
        </tr>
        <tr>
            <td>Arrhenius (ln ρ terhadap 1/T)</td>
            <td>ln ρ = {{ "%.5g"|format(r.arrhenius.c) }} + {{ "%.5g"|format(r.arrhenius.m) }} / T</td>
            <td>{{ "%.4f"|format(r.arrhenius.r2) }}</td>
        </tr>
    </table>
    <p>Energi aktivasi: <b>Ea = {{ "%.4f"|format(r.arrhenius.ea_ev) }} eV</b></p>

    {% if suhu %}
    <h2>Prediksi</h2>
    {% if pred %}
    <p>Pada {{ pred.suhu_c }} °C: ρ ≈ <b>{{ "%.5g"|format(pred.rho_ohm_cm) }} Ω·cm</b>
       dan σ ≈ <b>{{ "%.5g"|format(pred.sigma_s_m) }} S/m</b>.
       {% if pred.ekstrapolasi %}<br><i>Perhatian: suhu ini di luar rentang data (ekstrapolasi), hasilnya kurang andal.</i>{% endif %}</p>
    {% else %}
    <p>Model tidak menghasilkan nilai yang valid pada suhu ini.</p>
    {% endif %}
    {% endif %}

    <h2>Validasi dengan Literatur</h2>
    {% if r.validasi %}
    <table>
        <tr><th>Literatur</th><th>Nilai (eV)</th><th>Selisih relatif</th></tr>
        {% for v in r.validasi %}
        <tr>
            <td>{{ v.nama }}</td>
            <td>{{ v.literatur_ev }}</td>
            <td>{{ "%.1f"|format(v.selisih_persen) }} %</td>
        </tr>
        {% endfor %}
    </table>
    {% else %}
    <p>Energi aktivasi tidak dapat dibandingkan karena resistivitas naik terhadap temperatur.</p>
    {% endif %}

    <h2>Interpretasi</h2>
    <p>{{ r.interpretasi }}</p>
    {% endif %}

    <p style="margin-top:30px;"><a href="/">← Kembali ke halaman utama</a></p>
</div>
</body>
</html>
"""


@app.route("/regresi", methods=["GET", "POST"])
def halaman_regresi():
    error = None
    ringkas = None
    grafik = None
    pred = None
    suhu = ""

    if request.method == "POST":
        suhu = request.form.get("suhu", "").strip()

        try:
            data = ambil_data_dari_request()
            hasil = regresi_dari_data(data)
            ringkas = ringkasan(hasil)
            grafik = grafik_base64(hasil)

            if suhu:
                pred = prediksi_suhu(hasil, float(suhu))

        except DataError as e:
            error = str(e)
        except Exception as e:
            error = f"Data gagal dianalisis: {e}"

    return render_template_string(
        HALAMAN_REGRESI,
        error=error,
        r=ringkas,
        grafik=grafik,
        pred=pred,
        suhu=suhu
    )


# ---------------------------------------------------------------
# API JSON (opsional, untuk dipanggil dari JavaScript)
# POST /api/regresi dengan field "file" (dan "suhu" jika perlu)
# ---------------------------------------------------------------
@app.route("/api/regresi", methods=["POST"])
def api_regresi():
    try:
        data = ambil_data_dari_request()
        hasil = regresi_dari_data(data)
        keluaran = ringkasan(hasil)

        suhu = request.form.get("suhu", "").strip()
        if suhu:
            keluaran["prediksi"] = prediksi_suhu(hasil, float(suhu))

        return jsonify(keluaran)

    except DataError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Data gagal dianalisis: {e}"}), 400


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
