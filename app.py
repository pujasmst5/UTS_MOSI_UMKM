import os
from flask import Flask, jsonify, render_template, request
from model import load_data, jalankan, sensitivitas

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = load_data(os.path.join(BASE, "data", "umkm_jabar.csv"))
WILAYAH = sorted(DATA.columns)
DEFAULT = ["KABUPATEN BOGOR", "KABUPATEN CIAMIS", "KABUPATEN PANGANDARAN"]

app = Flask(__name__)


def angka(nama, default, lo, hi):
    try:
        v = float(request.args.get(nama, default))
    except (TypeError, ValueError):
        v = default
    return min(max(v, lo), hi)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/wilayah")
def api_wilayah():
    utama = [w for w in DEFAULT if w in WILAYAH]
    lainnya = [w for w in WILAYAH if w not in utama]
    return jsonify(utama=utama, lainnya=lainnya,
                   tahun=[int(t) for t in DATA.index])


@app.route("/api/simulasi")
def api_simulasi():
    wilayah = request.args.get("wilayah", DEFAULT[0])
    if wilayah not in WILAYAH:
        return jsonify(error="Wilayah tidak dikenal"), 400
    d = angka("d", 0.06, 0.0, 0.30)
    km = angka("km", 3.0, 1.2, 10.0)
    fr = angka("fr", 1.0, 0.5, 1.5)
    fd = angka("fd", 1.0, 0.5, 2.0)
    akhir = int(angka("akhir", 2030, 2025, 2045))
    hasil = jalankan(DATA, wilayah, d, km, fr, fd, akhir)
    hasil["sensitivitas"] = sensitivitas(DATA, wilayah, akhir)
    hasil["param"] = dict(d=d, km=km, fr=fr, fd=fd, akhir=akhir)
    return jsonify(hasil)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
