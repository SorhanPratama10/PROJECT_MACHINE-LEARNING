\# Catatan Uji Reproduksibilitas



Dokumen ini mencatat hasil menjalankan ulang notebook dari awal sampai akhir serta daftar angka yang dikoreksi agar laporan sinkron dengan keluaran kode.



\## 1. Lingkungan Pengujian



\- Platform: Google Colab (Python 3)

\- pandas 2.2.3

\- numpy 2.4.6

\- scikit-learn 1.6.1

\- statsmodels 0.15.0

\- random\_state = 42

\- Validasi silang: GroupKFold(n\_splits=5) dengan kelompok tanggal



\## 2. Pemeriksaan Data



\- Dataset mentah: SeoulBikeData.csv, 8.760 baris x 14 kolom

\- Total target: 6.172.314

\- Baris Functioning Day = No: 295 baris

\- Nilai hilang: tidak ada

\- Data beroperasi: 8.465 baris

\- Pembagian per hari:

&#x20; - Data latih: 6.768 baris (282 hari)

&#x20; - Data uji: 1.697 baris (71 hari)

&#x20; - Tidak ada tanggal yang tumpang tindih

\- Fitur setelah encoding: 35 kolom

\- Scaler dan encoder di-fit pada data latih; data uji hanya di-transform



\## 3. Hasil Jalan Ulang Tahap 2 dan Tahap 3



Tahap 2 menghasilkan folder data/processed/ dan Tahap 3 menghasilkan folder data/results/ berisi:

\- hasil\_model.csv

\- koefisien\_linear.csv

\- prediksi\_uji.csv



Angka acuan yang dihasilkan ulang:



| Model | CV RMSE | CV std | RMSE latih | MAE uji | RMSE uji | R2 uji | Prediksi negatif |

|---|---:|---:|---:|---:|---:|---:|---:|

| Rata-rata | 653,0108 | 14,3324 | 652,92 | 502,4989 | 600,1569 | -0,0346 | 0 |

| OLS | 376,7206 | 4,2019 | 372,4415 | 284,7823 | 376,3779 | 0,5931 | 158 |

| Ridge | 376,7172 | 4,1317 | 372,4438 | 284,6354 | 376,1589 | 0,5936 | 158 |

| Lasso | 376,7206 | 4,2018 | 372,4415 | 284,7821 | 376,3777 | 0,5931 | 158 |

| Random Forest | 203,8104 | 10,7367 | 70,1871 | 135,2985 | 209,5460 | 0,8739 | 0 |

| OLS target log | 381,4273 | 15,0956 | 377,4876 | 231,8509 | 372,2403 | 0,6020 | 1 |



Parameter terbaik:

\- Ridge: alpha = 0,788

\- Lasso: alpha = 0,0001

\- Random Forest: max\_depth=None, min\_samples\_leaf=1, max\_features=0,5



OLS dari nol:

\- Normal equation: selisih maks koefisien 3,58e-12, RMSE uji 376,378

\- Gradient descent 5.000 iterasi: selisih maks koefisien 27,28, RMSE uji 376,235



Uji asumsi OLS:

\- Breusch-Pagan LM: 1.867,3 data latih; 480,9 data uji

\- Durbin-Watson: 0,349 latih; 0,371 uji

\- D'Agostino-Pearson: statistik 34,3; p = 3,5e-8

\- Skewness: -0,09; kurtosis berlebih: 0,95

\- R2 latih: 0,675; R2 terkoreksi: 0,673



\## 4. Daftar Koreksi Angka Laporan



| Bagian | Angka lama / tidak sinkron | Angka benar dari Colab |

|---|---|---|

| Jumlah data latih / uji | 6.761 / 1.704 | 6.768 / 1.697 |

| RMSE uji OLS | 389,4 | 376,4 (376,378) |

| R2 uji OLS | 0,640 | 0,593 |

| RMSE uji Random Forest | 213,2 | 209,5 (209,546) |

| R2 uji Random Forest | 0,892 | 0,874 |

| Prediksi negatif OLS | 134 | 158 |

| Alpha Ridge | 0,53 | 0,788 |

| Koefisien temperature | +303,5 | +285,6 |

| Koefisien humidity | -124,0 | -131,6 |

| Koefisien seasons\_Winter | -335,3 | -373,5 |

| Koefisien holiday | -145,4 | +60,6 (No Holiday) |

| Koefisien hour\_18 | +793,4 | +841,5 |

| VIF sebelum buang dew point | 133,8 dan 100,3 | 116,5 dan 87,6 |

| Visibility = 2000 | 2.245 (25,6%) | 2.150 (25,4%) |

| R2 encoding jam (Tabel 4.1) | 0,66 vs 0,53-0,54 | 0,666 vs 0,539 dan 0,534 |

| P-value snowfall | p = 0,11 (tidak signifikan) | p = 0,0001 (signifikan) |

| P-value visibility | p = 0,028 (signifikan) | p = 0,6215 (tidak signifikan) |

| P-value wind speed | p = 0,127 (tidak signifikan) | p = 0,0443 (signifikan) |

| Kasus error OLS | 19 Juni, 5 Oktober, 22 April | 12 Juni jam 18 dan 9 Juli jam 18 |

| Breusch-Pagan | 1.823,0 | 1.867,3 (latih); 480,9 (uji) |

| Durbin-Watson | 0,352 / 0,319 | 0,349 / 0,371 |

| D'Agostino-Pearson | 83,4 | 34,3 |

| Skewness / kurtosis | 0,36 / 1,30 | -0,09 / 0,95 |



\## 5. Catatan Penggunaan AI



Bantuan AI digunakan untuk menyusun daftar kekurangan laporan. Seluruh angka yang disarankan AI diverifikasi ulang dengan menjalankan notebook dan mencocokkannya dengan output Colab sebelum dimasukkan ke laporan final.

