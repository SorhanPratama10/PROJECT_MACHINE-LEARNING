# Data

Folder ini berisi dataset mentah dan hasil olahan proyek.

## Sumber data

- **Nama:** Seoul Bike Sharing Demand (Easwaramoorthy, 2020)
- **Repositori:** UCI Machine Learning Repository
- **Tautan:** https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand
- **Lisensi:** CC BY 4.0
- **DOI:** 10.24432/C5F62R
- **Tanggal akses:** 4 Desember 2026
- **Isi:** 8.760 baris (24 jam x 365 hari) dan 14 kolom (13 fitur dan 1 target), 1 Desember 2017 sampai 30 November 2018. Data berupa jumlah sewa agregat per jam dan kondisi cuaca, tanpa data pribadi.

Berkas `SeoulBikeData.csv` memakai encoding `latin1` karena memuat simbol derajat, dan tanggal berformat dd/mm/yyyy. Dokumentasi UCI menuliskan nilai Functioning Day sebagai Fun/NoFunc, tetapi berkas data memakai Yes/No.

## Isi folder

| Berkas | Keterangan |
|---|---|
| `SeoulBikeData.csv` | Dataset mentah dari UCI, tidak diubah |
| `results/hasil_model.csv` | Ringkasan metrik semua model (Tahap 3) |
| `results/koefisien_linear.csv` | Koefisien OLS, Ridge, dan Lasso (Tahap 3) |
| `results/prediksi_uji.csv` | Prediksi tiap model pada data uji (Tahap 3) |

## Data dictionary

| Variabel | Satuan / nilai | Peran | Deskripsi |
|---|---|---|---|
| Date | dd/mm/yyyy | Waktu (dipakai sebagai kelompok pembagian data) | Tanggal pencatatan |
| Rented Bike Count | sepeda per jam | Target | Jumlah sepeda yang disewa pada jam tersebut |
| Hour | 0 sampai 23 | Fitur | Jam dalam sehari |
| Temperature | °C | Fitur | Suhu udara |
| Humidity | % | Fitur | Kelembapan relatif udara |
| Wind speed | m/s | Fitur | Kecepatan angin |
| Visibility | satuan 10 m | Fitur | Jarak pandang |
| Dew point temperature | °C | Fitur (kemudian dibuang) | Suhu titik embun |
| Solar Radiation | MJ/m² | Fitur | Intensitas radiasi matahari |
| Rainfall | mm | Fitur | Curah hujan |
| Snowfall | cm | Fitur | Ketebalan salju |
| Seasons | Winter, Spring, Summer, Autumn | Fitur kategorikal | Musim |
| Holiday | Holiday / No Holiday | Fitur kategorikal | Status hari libur |
| Functioning Day | Yes / No | Operasional (dibuang) | Apakah layanan sewa beroperasi |

Sumber tabel: Tabel 3.1 laporan.
