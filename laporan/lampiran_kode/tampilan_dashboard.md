# Lampiran Tampilan Aplikasi Dashboard

Aplikasi dashboard dibuat dengan Streamlit dan berfungsi sebagai visualisasi pendukung serta demonstrasi model berjalan langsung. Sumber angka tetap notebook Colab dengan random_state = 42.

## Cara Menjalankan

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Aplikasi membaca:
- `data/SeoulBikeData.csv`
- `data/results/hasil_model.csv` (jika ada; jika belum, memakai nilai acuan yang sama)
- `data/results/koefisien_linear.csv` (jika ada)

## Daftar Tampilan

1. `dashboard/screenshots/01_dashboard_data.png` - kartu ringkasan 8.465 jam, total 6.172.314, rata-rata 729, jam tersibuk 18:00; grafik pola jam, suhu, hujan/salju, total harian.
2. `dashboard/screenshots/02_coba_prediksi.png` - form prediksi Random Forest/OLS, slider jam, musim, hari, hari libur, suhu, kelembapan, angin, jarak pandang, radiasi, hujan, salju; hasil prediksi dan perkiraan 24 jam.
3. `dashboard/screenshots/03_temuan_praproses.png` - lima temuan EDA, korelasi, VIF 116,5 dan 87,6, tabel keputusan pra-pemrosesan.
4. `dashboard/screenshots/04_hasil_model.png` - grafik RMSE uji, ringkasan hasil, dan 15 koefisien OLS terbesar.
5. `dashboard/screenshots/05_tabel_model.png` - tabel lengkap semua model (CV RMSE, MAE uji, RMSE uji, R² uji, prediksi negatif).

## Kesesuaian dengan Colab

- Jam tercatat 8.465; total sewa 6.172.314; rata-rata 729; jam tersibuk 18:00.
- VIF sebelum buang dew point 116,5 dan 87,6; setelah dibuang semua di bawah 3.
- RMSE uji OLS 376,4 (376,3779); Random Forest 209,5 (209,546).
- R² uji OLS 0,593; Random Forest 0,874.
- Prediksi negatif OLS 158; Random Forest 0.
- Target log: MAE 231,9; prediksi negatif 1; RMSE uji 372,2.