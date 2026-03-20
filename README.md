# Quran Database Generator

Skrip Python untuk memproses data Al-Quran dari Tanzil (XML) dan equran.id (API) ke berbagai format (SQLite, CSV, JSON).

## Struktur Project

- `src/process.py`: Skrip utama untuk konversi.
- `data/raw/`: Data mentah masukan.
  - `quran-simple.xml`: Teks Arab dari Tanzil.
  - `translation_id.json`: Cache terjemahan Bahasa Indonesia.
  - `surah_info.json`: Cache informasi surah.
- `output/`: Hasil generate data.
  - `sql/quran.db`: Database SQLite.
  - `csv/quran_full.csv`: File CSV.
  - `json/`:
    - `quran_full.json`: Gabungan lengkap (Arab + Latin + Terjemahan).
    - `quran_arabic.json`: Khusus teks Arab saja (dari XML).
    - `quran_translation_id.json`: Khusus Terjemahan saja (dari API).

## Cara Penggunaan

Pastikan kamu sudah memiliki file XML di `data/raw/`, lalu jalankan:

```bash
python3 src/process.py
```

## Kredit

- Teks Arab: Tanzil Project (https://tanzil.net)
- Terjemahan Indonesia: API equran.id (https://equran.id/api/v2)
