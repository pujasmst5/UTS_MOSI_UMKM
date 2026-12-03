# Simulasi Sistem Dinamik UMKM Jawa Barat

Aplikasi web Flask untuk UTS Pemodelan dan Simulasi.
Model: `dU/dt = r·U·(1 − U/K) − d·U` (stock jumlah UMKM, inflow pendirian baru, outflow UMKM berhenti).

## Struktur
- `app.py` – server Flask dan API (`/`, `/api/wilayah`, `/api/simulasi`, `/health`)
- `model.py` – model, estimasi r, MAPE/RMSE/E1/E2, skenario, sensitivitas
- `templates/index.html` – antarmuka (slider dan grafik Chart.js)
- `data/umkm_jabar.csv` – dataset Open Data Jabar
- `Procfile`, `requirements.txt`, `.python-version` – konfigurasi deploy

## Jalankan lokal
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                  # buka http://127.0.0.1:5000
```

## Deploy ke Railway
1. Buat repository GitHub dan unggah seluruh isi folder ini (`git init`, `git add .`, `git commit`, `git push`).
2. Di Railway: **New Project → Deploy from GitHub repo**, pilih repository tersebut.
3. Railway membaca `requirements.txt` dan `Procfile` (`gunicorn app:app`) secara otomatis.
4. Buka **Settings → Networking → Generate Domain** untuk mendapat URL publik.
5. Cek `https://<domain>/health`; harus menjawab `{"status":"ok"}`.

Jika gagal: lihat tab **Deploy Logs**. Penyebab umum: `gunicorn` tidak ada di `requirements.txt`, atau nama modul di `Procfile` tidak cocok dengan `app.py`.

## Catatan
Data adalah proyeksi dengan laju tumbuh hampir seragam (sekitar 6,19% per tahun). Parameter d dan K adalah asumsi; r diestimasi dari data.
