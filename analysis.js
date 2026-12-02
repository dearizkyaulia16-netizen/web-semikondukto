/* =====================================================
   analysis.js - Analisis lanjut (regresi, prediksi,
   validasi, interpretasi) untuk Web Semikondukto.

   File ini membaca tabel #dataTableBody yang sudah
   diisi oleh app.js, jadi tidak perlu mengubah app.js.
   Kolom tabel: 0 = Temperatur (C), 1 = Temperatur (K),
   2 = Resistivitas (ohm cm), 3 = (ohm m), 4 = (S/m)
===================================================== */
(function () {
    "use strict";

    var KB_EV = 8.617333262e-5; // konstanta Boltzmann (eV/K)

    var LITERATUR = {
        gap: {
            nama: "Pita energi Si (Eg ≈ 1,12 eV, sehingga Ea ≈ Eg/2 ≈ 0,56 eV, daerah intrinsik)",
            nilai: 0.56
        },
        acceptor: {
            nama: "Ionisasi akseptor boron dalam Si (≈ 0,045 eV, daerah ekstrinsik)",
            nilai: 0.045
        }
    };

    var model = null;
    var chart = null;
    var timer = null;

    function $(id) {
        return document.getElementById(id);
    }

    /* ---------- Util angka ---------- */

    function parseAngka(teks) {
        var s = String(teks).replace(/\s/g, "");
        if (s.indexOf(",") !== -1 && s.indexOf(".") !== -1) {
            s = s.replace(/,/g, "");
        } else if (s.indexOf(",") !== -1) {
            s = s.replace(",", ".");
        }
        return parseFloat(s);
    }

    function fmt(v) {
        if (!isFinite(v)) return "-";
        var a = Math.abs(v);
        if (a !== 0 && (a >= 1e5 || a < 1e-3)) return v.toExponential(3);
        return Number(v.toPrecision(5)).toString();
    }

    function tanda(v) {
        return v >= 0 ? "+" : "−";
    }

    function rata(arr) {
        var s = 0;
        for (var i = 0; i < arr.length; i++) s += arr[i];
        return s / arr.length;
    }

    /* ---------- Regresi ---------- */

    function linreg(x, y) {
        var n = x.length;
        var mx = rata(x);
        var my = rata(y);
        var sxx = 0, sxy = 0, syy = 0;
        for (var i = 0; i < n; i++) {
            sxx += (x[i] - mx) * (x[i] - mx);
            sxy += (x[i] - mx) * (y[i] - my);
            syy += (y[i] - my) * (y[i] - my);
        }
        if (sxx === 0) return null;
        var slope = sxy / sxx;
        return {
            slope: slope,
            intercept: my - slope * mx,
            r2: syy === 0 ? 1 : (sxy * sxy) / (sxx * syy)
        };
    }

    function r2Dari(yAsli, yPrediksi) {
        var my = rata(yAsli);
        var ssRes = 0, ssTot = 0;
        for (var i = 0; i < yAsli.length; i++) {
            ssRes += Math.pow(yAsli[i] - yPrediksi[i], 2);
            ssTot += Math.pow(yAsli[i] - my, 2);
        }
        return ssTot === 0 ? 1 : 1 - ssRes / ssTot;
    }

    /* ---------- Baca data dari tabel ---------- */

    function bacaTabel() {
        var body = $("dataTableBody");
        if (!body) return [];

        // Jika sedang memakai kotak pencarian, jangan hitung ulang
        var cari = $("searchInput");
        if (cari && cari.value.trim() !== "") return null;

        var titik = [];
        var baris = body.querySelectorAll("tr");
        for (var i = 0; i < baris.length; i++) {
            var sel = baris[i].querySelectorAll("td");
            if (sel.length < 3) continue;
            var c = parseAngka(sel[0].textContent);
            var k = parseAngka(sel[1].textContent);
            var rho = parseAngka(sel[2].textContent);
            if (!isFinite(c) || !isFinite(k) || !isFinite(rho)) continue;
            if (k <= 0 || rho <= 0) continue;
            titik.push({ c: c, k: k, rho: rho });
        }
        titik.sort(function (a, b) { return a.k - b.k; });
        return titik;
    }

    /* ---------- Hitung model ---------- */

    function hitung(titik) {
        var T = titik.map(function (p) { return p.k; });
        var rho = titik.map(function (p) { return p.rho; });

        var lin = linreg(T, rho);
        var arr = linreg(
            T.map(function (t) { return 1 / t; }),
            rho.map(function (r) { return Math.log(r); })
        );
        if (!lin || !arr) return null;

        var prediksiLin = T.map(function (t) { return lin.slope * t + lin.intercept; });
        var prediksiArr = T.map(function (t) { return Math.exp(arr.intercept + arr.slope / t); });

        var r2Lin = r2Dari(rho, prediksiLin);
        var r2Arr = r2Dari(rho, prediksiArr);

        return {
            titik: titik,
            lin: { a: lin.slope, b: lin.intercept, r2: r2Lin },
            arr: { m: arr.slope, b: arr.intercept, r2: r2Arr, r2ln: arr.r2, ea: arr.slope * KB_EV },
            terbaik: r2Arr >= r2Lin ? "arrhenius" : "linear",
            minK: T[0],
            maxK: T[T.length - 1]
        };
    }

    function prediksiLin(t) {
        return model.lin.a * t + model.lin.b;
    }

    function prediksiArr(t) {
        return Math.exp(model.arr.b + model.arr.m / t);
    }

    /* ---------- Tampilan ---------- */

    function kosongkan(pesan) {
        model = null;
        if ($("mlStatus")) $("mlStatus").textContent = pesan;
        if ($("mlResultBody")) $("mlResultBody").innerHTML = "";
        if ($("mlPredOut")) $("mlPredOut").textContent = "";
        if ($("mlValidation")) $("mlValidation").textContent = "";
        if ($("mlInterpretation")) $("mlInterpretation").textContent = "";
        if (chart) {
            chart.destroy();
            chart = null;
        }
    }

    function tampilkanTabelModel() {
        var m = model;
        var namaTerbaik = m.terbaik === "arrhenius" ? "Arrhenius" : "Linear";
        var html = "";
        html += "<tr><td>Linear (ρ terhadap T)</td><td>ρ = " + fmt(m.lin.a) + " · T " +
            tanda(m.lin.b) + " " + fmt(Math.abs(m.lin.b)) + "</td><td>" + m.lin.r2.toFixed(4) + "</td></tr>";
        html += "<tr><td>Arrhenius (ln ρ terhadap 1/T)</td><td>ln ρ = " + fmt(m.arr.b) + " " +
            tanda(m.arr.m) + " " + fmt(Math.abs(m.arr.m)) + " / T</td><td>" + m.arr.r2.toFixed(4) + "</td></tr>";
        $("mlResultBody").innerHTML = html;

        $("mlStatus").textContent = "Jumlah data: " + m.titik.length +
            " titik. Model terbaik: " + namaTerbaik +
            " (R² = " + (m.terbaik === "arrhenius" ? m.arr.r2 : m.lin.r2).toFixed(4) + ").";
    }

    function gambarGrafik() {
        var kanvas = $("chartRegression");
        if (!kanvas || typeof Chart === "undefined") return;

        var m = model;
        var jumlah = 60;
        var langkah = (m.maxK - m.minK) / (jumlah - 1);
        var kurvaLin = [];
        var kurvaArr = [];
        for (var i = 0; i < jumlah; i++) {
            var t = m.minK + i * langkah;
            kurvaLin.push({ x: t - 273.15, y: prediksiLin(t) });
            kurvaArr.push({ x: t - 273.15, y: prediksiArr(t) });
        }

        if (chart) chart.destroy();
        chart = new Chart(kanvas, {
            type: "scatter",
            data: {
                datasets: [
                    {
                        label: "Data pengukuran",
                        data: m.titik.map(function (p) { return { x: p.c, y: p.rho }; }),
                        backgroundColor: "#0369a1",
                        pointRadius: 4,
                        showLine: false
                    },
                    {
                        label: "Regresi linear",
                        data: kurvaLin,
                        borderColor: "#16a34a",
                        borderWidth: 2,
                        pointRadius: 0,
                        showLine: true,
                        fill: false
                    },
                    {
                        label: "Regresi Arrhenius",
                        data: kurvaArr,
                        borderColor: "#dc2626",
                        borderWidth: 2,
                        pointRadius: 0,
                        showLine: true,
                        fill: false
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { title: { display: true, text: "Temperatur (°C)" } },
                    y: { title: { display: true, text: "Resistivitas (Ω·cm)" } }
                }
            }
        });
    }

    function tampilkanValidasi() {
        var pilih = $("mlLitSelect");
        var out = $("mlValidation");
        if (!model || !pilih || !out) return;

        var lit = LITERATUR[pilih.value];
        var ea = model.arr.ea;

        if (ea <= 0) {
            out.textContent = "Energi aktivasi tidak dapat dibandingkan dengan literatur karena " +
                "resistivitas pada data ini naik terhadap temperatur (kemiringan Arrhenius negatif). " +
                "Pada kondisi ini tidak ada proses aktivasi termal yang dominan di rentang data.";
            return;
        }

        var selisih = Math.abs(ea - lit.nilai) / lit.nilai * 100;
        out.textContent = "Energi aktivasi hasil regresi Ea = " + ea.toFixed(4) + " eV. " +
            "Literatur: " + lit.nama + " = " + lit.nilai + " eV. " +
            "Selisih relatif = " + selisih.toFixed(1) + " %. " +
            "Pilih nilai literatur yang sesuai dengan rentang temperatur datamu.";
    }

    function tampilkanInterpretasi() {
        var out = $("mlInterpretation");
        if (!model || !out) return;

        var teks = "";
        if (model.lin.a > 0) {
            teks += "Resistivitas naik seiring kenaikan temperatur (laju rata-rata " + fmt(model.lin.a) +
                " Ω·cm per K), sehingga konduktivitas turun. Ini khas daerah ekstrinsik, saat dopan " +
                "sudah terionisasi penuh sehingga jumlah pembawa muatan hampir tetap, sedangkan " +
                "mobilitas turun akibat hamburan fonon. ";
        } else {
            teks += "Resistivitas turun seiring kenaikan temperatur (laju rata-rata " + fmt(Math.abs(model.lin.a)) +
                " Ω·cm per K), sehingga konduktivitas naik. Ini khas perilaku semikonduktor: " +
                "eksitasi termal menambah jumlah pembawa muatan (ionisasi akseptor atau pasangan elektron-hole). ";
        }

        var r2Terbaik = model.terbaik === "arrhenius" ? model.arr.r2 : model.lin.r2;
        if (r2Terbaik < 0.8) {
            teks += "Kedua model kurang cocok (R² di bawah 0,8). Kemungkinan data mencakup lebih dari " +
                "satu daerah (freeze-out, ekstrinsik, dan intrinsik), sehingga sebaiknya dianalisis per rentang temperatur.";
        } else {
            teks += "Model " + (model.terbaik === "arrhenius" ? "Arrhenius" : "linear") +
                " cocok dengan data (R² = " + r2Terbaik.toFixed(4) + ").";
        }
        out.textContent = teks;
    }

    function prediksi() {
        var out = $("mlPredOut");
        var input = $("mlPredTemp");
        if (!out || !input) return;
        if (!model) {
            out.textContent = "Upload dan analisis dataset terlebih dahulu.";
            return;
        }

        var tc = parseFloat(input.value);
        if (!isFinite(tc)) {
            out.textContent = "Isi temperatur dalam °C.";
            return;
        }
        var t = tc + 273.15;
        if (t <= 0) {
            out.textContent = "Temperatur harus di atas 0 K.";
            return;
        }

        var rho = model.terbaik === "arrhenius" ? prediksiArr(t) : prediksiLin(t);
        if (!isFinite(rho) || rho <= 0) {
            out.textContent = "Model linear menghasilkan nilai tidak valid pada temperatur ini. " +
                "Coba temperatur yang lebih dekat dengan rentang data.";
            return;
        }

        var sigma = 100 / rho; // S/m, dari rho dalam ohm cm
        var teks = "Pada " + tc + " °C (model " +
            (model.terbaik === "arrhenius" ? "Arrhenius" : "linear") + "): ρ ≈ " + fmt(rho) +
            " Ω·cm dan σ ≈ " + fmt(sigma) + " S/m.";
        if (t < model.minK || t > model.maxK) {
            teks += " Perhatian: temperatur ini di luar rentang data (ekstrapolasi), hasilnya kurang andal.";
        }
        out.textContent = teks;
    }

    /* ---------- Jalankan ---------- */

    function jalankan() {
        if (!$("analisisLanjut")) return;

        var titik = bacaTabel();
        if (titik === null) return;

        if (titik.length < 3) {
            kosongkan("Data belum cukup. Upload dataset (minimal 3 titik) lalu klik Analisis Data.");
            return;
        }

        var hasil = hitung(titik);
        if (!hasil) {
            kosongkan("Data tidak bisa diregresi (temperatur semua sama).");
            return;
        }

        model = hasil;
        tampilkanTabelModel();
        gambarGrafik();
        tampilkanValidasi();
        tampilkanInterpretasi();
        prediksi();
    }

    function jadwalkan() {
        clearTimeout(timer);
        timer = setTimeout(jalankan, 300);
    }

    function mulai() {
        var body = $("dataTableBody");
        if (body && typeof MutationObserver !== "undefined") {
            new MutationObserver(jadwalkan).observe(body, { childList: true, subtree: true });
        }

        var tombol = $("mlPredBtn");
        if (tombol) tombol.addEventListener("click", prediksi);

        var pilih = $("mlLitSelect");
        if (pilih) pilih.addEventListener("change", tampilkanValidasi);

        var cari = $("searchInput");
        if (cari) cari.addEventListener("input", jadwalkan);

        jalankan();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", mulai);
    } else {
        mulai();
    }
})();
