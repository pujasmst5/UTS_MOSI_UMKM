"""Model sistem dinamik UMKM: dU/dt = r*U*(1-U/K) - d*U"""
import numpy as np
import pandas as pd
from scipy.integrate import odeint
from scipy.optimize import least_squares

TAHUN_AWAL = 2016
SKENARIO_TETAP = {
    "Dasar": (1.00, 1.00),
    "Kemudahan kredit": (1.15, 0.90),
    "Tekanan ekonomi": (0.90, 1.25),
}


def load_data(path):
    df = pd.read_csv(path)
    return df.pivot(index="tahun", columns="nama_kabupaten_kota",
                    values="proyeksi_jumlah_umkm").sort_index()


def simulasi(r, d, K, U0, t):
    f = lambda U, _t: r * U * (1 - U / K) - d * U
    return odeint(f, U0, t).ravel()


def estimasi_r(y, d, K):
    t = np.arange(len(y))
    hasil = least_squares(lambda p: (simulasi(p[0], d, K, y[0], t) - y) / y,
                          [0.12], bounds=(0, 1))
    return float(hasil.x[0])


def metrik(y, pred):
    mape = float(np.mean(np.abs(pred - y) / y) * 100)
    rmse = float(np.sqrt(np.mean((pred - y) ** 2)))
    e1 = float((pred.mean() - y.mean()) / y.mean() * 100)
    e2 = float((pred.std() - y.std()) / y.std() * 100)
    return dict(mape=mape, rmse=rmse, e1=e1, e2=e2)


def jalankan(data, wilayah, d, km, fr, fd, tahun_akhir):
    y = data[wilayah].values.astype(float)
    tahun_obs = [int(t) for t in data.index]
    K = km * y[-1]
    r = estimasi_r(y, d, K)
    t_obs = np.arange(len(y))
    pred = simulasi(r, d, K, y[0], t_obs)
    tahun_all = list(range(TAHUN_AWAL, tahun_akhir + 1))
    t_all = np.arange(len(tahun_all))

    seri = {}
    for nama, (a, b) in SKENARIO_TETAP.items():
        seri[nama] = simulasi(r * a, d * b, K, y[0], t_all).round().tolist()
    seri["Skenario kustom"] = simulasi(r * fr, d * fd, K, y[0], t_all).round().tolist()

    g = (y[-1] / y[0]) ** (1 / (len(y) - 1)) - 1
    eksp = [None] * (len(y) - 1) + [float(y[-1] * (1 + g) ** k)
                                    for k in range(len(tahun_all) - len(y) + 1)]
    eksp = [None if v is None else round(v) for v in eksp]

    return dict(
        wilayah=wilayah, r=r, K=K, d=d, laju_data=float(g),
        tahun_obs=tahun_obs, data=y.tolist(), model=pred.round().tolist(),
        tahun_all=tahun_all, seri=seri, eksponensial=eksp,
        validasi=metrik(y, pred),
    )


def sensitivitas(data, wilayah, tahun_akhir, kms=(2, 3, 5), ds=(0.04, 0.06, 0.08)):
    y = data[wilayah].values.astype(float)
    t_obs = np.arange(len(y))
    t_all = np.arange(tahun_akhir - TAHUN_AWAL + 1)
    baris = []
    for km in kms:
        K = km * y[-1]
        nilai = []
        for d in ds:
            r = estimasi_r(y, d, K)
            nilai.append(int(round(simulasi(r, d, K, y[0], t_all)[-1])))
        baris.append(dict(km=km, nilai=nilai))
    return dict(ds=list(ds), baris=baris)
