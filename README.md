# Quran Database Generator

Skrip Python untuk memproses data Al-Quran dari Tanzil (XML) dan equran.id (API) ke berbagai format (SQLite, CSV, JSON). Project ini dirancang agar kamu bisa mendapatkan database Quran yang **lengkap, rapi, dan siap digunakan** untuk aplikasi kamu.

---

## 📂 Download Datanya Saja (Data Siap Pakai)

Jika kamu hanya butuh datanya saja tanpa perlu menjalankan skrip Python, silakan langsung ambil dari folder **[`output/`](./output/)**. Folder ini berisi hasil akhir yang sudah diproses:

- **SQLite Database**: [`output/sql/quran.db`](./output/sql/quran.db) (Cocok untuk aplikasi Android/Desktop).
- **CSV Full**: [`output/csv/quran_full.csv`](./output/csv/quran_full.csv) (Cocok untuk Excel/Data Analysis).
- **JSON Full**: [`output/json/quran_full.json`](./output/json/quran_full.json) (Data lengkap Arab, Latin, & Indo).
- **JSON Terpisah**: 
  - [`output/json/quran_arabic.json`](./output/json/quran_arabic.json) (Hanya Arab).
  - [`output/json/quran_translation_id.json`](./output/json/quran_translation_id.json) (Hanya Terjemahan).

---

## 🛠️ Struktur Project

- `src/process.py`: Skrip utama untuk konversi.
- `data/raw/`: Data mentah masukan (Source data dari Tanzil/API).
- `output/`: **(HASIL AKHIR - Gunakan folder ini)**.
  - `sql/quran.db`: Database SQLite.
  - `csv/quran_full.csv`: File CSV.
  - `json/`: File JSON (lengkap dan terpisah).

## 🚀 Cara Penggunaan (Jika ingin Update)

Pastikan kamu sudah memiliki file XML (contoh: `quran-simple.xml`) di `data/raw/`, lalu jalankan:

```bash
python3 src/process.py
```

## 📜 Kredit
- **Teks Arab**: [Tanzil Project](https://tanzil.net) (Uthmani/Simple Text).
- **Terjemahan Indonesia & Latin**: [API equran.id](https://equran.id/api/v2).

## 📄 Lisensi
[MIT License](./LICENSE)
