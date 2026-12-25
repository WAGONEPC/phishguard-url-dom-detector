# Folder `data/`

Berisi definisi skema dataset ([`schema.json`](schema.json)) dan dokumentasi strategi pembagian data (*split*).

- **Sumber dataset mentah:** `dataset/Training Dataset.arff` (UCI Machine Learning Repository — Phishing Websites, 11.055 baris × 31 kolom).
- **Kebijakan Git:** File mentah berukuran besar (`.arff`, `.zip`, `.csv`, `.parquet`) diabaikan melalui `.gitignore` agar repositori tetap ringan.
- **Strategi split:** 80% data latih (8.844 baris) / 20% data uji (2.211 baris), *stratified* dengan `random_state=42`.
