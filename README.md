# Control konsentrasi obat satu kompartemen

**Proyek akhir Sistem Otomasi Biomedis - Teknik Biomedis - Universitas Gadjah Mada**

Proyek ini membandingkan PI, Q-learning tabular, dan kendali adaptif berbasis *Recursive Least Squares* (RLS) pada plant `drug`. Pertanyaan utamanya adalah seberapa baik setiap pengendali mengikuti target ketika efektivitas input berubah, proses terganggu, atau pengukuran sensor bermasalah.

**Hasil utama.** Seluruh 125 episode evaluasi selesai. Pengendali adaptif menghasilkan RMSE rata-rata terendah pada kelima skenario. PI menggunakan biaya input rata-rata terendah pada kelima skenario. Sebanyak 16 dari 75 episode Q-learning mengalami setidaknya satu pelanggaran batas operasi.

[Implementasi pengendali](student_controllers.py) · [Ringkasan hasil](results/final/comparison.md) · [Data per episode](results/final/metrics.csv) · [Verifikasi protokol](results/final/analysis_a4/verification.json)

## Anggota dan kontribusi

| Anggota | Nama | Kontribusi |
|---|---|---|
| 1 | Hanan Zhafirah Atsir | Kendali PI (C1), kompensasi eliminasi nominal, dan analisis *anti-windup*. |
| 2 | Mutiara Depuspa | Q-learning (Q1), pelatihan tabel Q, dan evaluasi variasi hasil antar-seed. |
| 3 | Farida Yeni Asih | Kendali adaptif, estimasi gain RLS (A1), dan perhitungan perintah kendali (A2). |
| 4 | Riris Windu Larasati | Verifikasi protokol, rekap metrik, analisis pelanggaran batas, dan visualisasi hasil melalui [analysis_anggota4.py](analysis_anggota4.py). |

## Menjalankan eksperimen

Gunakan **Python 3.10 atau lebih baru**. Jalankan perintah dari direktori yang memuat `run_project.py` dan `locked_files.json`. Dependensi inti tercantum di [requirements.txt](requirements.txt). Reproduksi hasil di bawah telah diuji dengan Python 3.12.16, NumPy 2.3.5, dan Matplotlib 3.10.8.

### Instalasi

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Linux atau macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Perintah selanjutnya menggunakan PowerShell. Di Linux atau macOS, gunakan `python` sebagai pengganti `.\.venv\Scripts\python.exe` setelah aktivasi.

### Memeriksa hasil yang tersedia

Untuk memeriksa data yang sudah disertakan, jalankan skrip analisis berikut. Skrip membaca metadata dan CSV, memeriksa kombinasi pengendali, skenario, serta seed, lalu membuat ulang tabel dan grafik di `results/final/analysis_a4/`.

```powershell
.\.venv\Scripts\python.exe analysis_anggota4.py results/final --final
```

### Menguji kode dan mereproduksi hasil final

Uji singkat menggunakan seed pengembangan 9001 dan 9002. Opsi `--episodes 10` membatasi pelatihan Q-learning untuk pemeriksaan awal. Untuk menjalankan satu metode, ganti `all` dengan `classical`, `qlearning`, atau `adaptive`.

```powershell
.\.venv\Scripts\python.exe run_project.py --plant drug --controllers all --development --episodes 10 --output results/smoke
```

Untuk mereproduksi evaluasi lengkap, jalankan dua perintah berikut. Folder `results/reproduksi/` menyimpan hasil baru agar dapat dibandingkan dengan [hasil final kelompok](results/final/).

```powershell
.\.venv\Scripts\python.exe run_project.py --plant drug --suite --output results/reproduksi
.\.venv\Scripts\python.exe analysis_anggota4.py results/reproduksi --final
```

Periksa `run-metadata.json` dan `analysis_a4/verification.json` di folder hasil baru. Pada hasil kelompok, `complete_final_protocol` dan `protocol_checked` bernilai `true`, jumlah evaluasi 125, dan `failed_runs` bernilai 0. Pelanggaran batas operasi dicatat terpisah dari kegagalan episode.

## Model dan implementasi pengendali

Model satu kompartemen mengikuti persamaan berikut.

$$
\dot y(t)=-0.22y(t)+b(t)u(t)+d(t)
$$

Konsentrasi $y$ berkurang melalui eliminasi dan bertambah sesuai input aktual $u$, gain $b$, serta gangguan proses $d$. Gain nominal sebesar 0,70. Referensi berubah dari 0,65 ke 0,95 pada langkah 80, lalu ke 0,75 pada langkah 160. Setiap episode memiliki 240 langkah dengan interval 0,1 dan lima sublangkah Euler per interval.

Simulator membatasi input pada rentang 0–1 dengan perubahan maksimum 0,08 per sampel. Pengendali menerima pengukuran sensor, referensi, input aktual sebelumnya, dan waktu. Ketika pengukuran hilang, ketiganya menahan input aktual terakhir. Evaluator menggunakan keluaran sebenarnya untuk menghitung metrik.

### Empat fungsi dalam `student_controllers.py`

| Fungsi | Peran dalam satu langkah simulasi |
|---|---|
| [C1 · ClassicalController.feedback_effort](student_controllers.py#L94) | Menjumlahkan koreksi proporsional dan integral tersimpan. Fungsi `act()` menambahkan *feedforward* untuk mengimbangi eliminasi serta membatasi penumpukan integral ketika aktuator terkena batas. |
| [Q1 · QLearningController.updated_q](student_controllers.py#L201) | Memperbarui nilai aksi dari reward dan estimasi nilai terbaik berikutnya. Pada kegagalan terminal, nilai lanjutan menjadi nol. Saat episode berakhir karena batas waktu, nilai lanjutan tetap digunakan. |
| [A1 · AdaptiveController.rls_update](student_controllers.py#L257) | Memperbarui rasio gain terhadap gain nominal dan kovarians menggunakan residual prediksi. RLS memakai dua pengukuran valid berurutan dan input aktual sebelumnya minimal 0,025. |
| [A2 · AdaptiveController.desired_feature](student_controllers.py#L268) | Menjumlahkan kompensasi eliminasi dan koreksi tracking, kemudian membaginya dengan estimasi gain terbaru untuk menentukan permintaan input. |

PI menggunakan $K_p\approx0.62857$ dan $K_i\approx0.13829$. Integral tersimpan telah menyertakan $K_i$ dan direset pada awal episode. Kelas `DemoP` digunakan untuk memeriksa antarmuka simulator dan berada di luar perbandingan final.

Q-learning memilih satu dari tujuh aksi berdasarkan kategori error, tren pengukuran, input sebelumnya, dan referensi. Tabel Q diinisialisasi nol. Pelatihan menggunakan $\alpha=0.12$, $\gamma=0.97$, dan eksplorasi yang turun dari 1 dengan faktor 0,985 per episode hingga batas 0,05. Saat evaluasi, pengendali memilih aksi secara *greedy* dengan tabel Q beku.

Pengendali adaptif memulai setiap episode dengan estimasi gain 0,70 dan kovarians 10. RLS tetap memperbarui estimasi selama evaluasi dengan faktor pelupaan 0,995. Estimasi dibatasi pada 0,105–1,40 dengan perubahan maksimum 0,0175 per sampel. Saat sensor pulih, RLS menunggu dua pengukuran valid berurutan sebelum melanjutkan pembaruan.

## Protokol dan hasil final

Untuk skenario dan seed lingkungan yang sama, setiap metode menerima kondisi awal, noise sensor, dan gangguan acak yang sama. Pelatihan Q-learning menggunakan 300 episode untuk masing-masing seed 11, 22, dan 33, dengan empat skenario pertama pada tabel. Skenario `sensor_dropout` hanya digunakan dalam pengembangan dan evaluasi.

Evaluasi menggunakan seed **10000–10004**. PI dan adaptif masing-masing menjalani 5 skenario × 5 seed = **25 episode**. Tiga tabel Q menjalani masing-masing 25 episode, sehingga totalnya **75 episode Q-learning**. Sebanyak 900 episode pelatihan Q dihitung terpisah dari 125 episode evaluasi.

### RMSE per skenario

Nilai berikut merupakan rata-rata ± simpangan baku deskriptif untuk 5 episode PI, 5 episode adaptif, dan 15 episode Q-learning per skenario. Hasil Q-learning mencakup variasi seed pelatihan dan lingkungan.

| Skenario | Kondisi uji | PI | Q-learning | Adaptif RLS |
|---|---|---:|---:|---:|
| [Nominal](results/final/drug-nominal.png) | Referensi bertahap dan noise dasar | 0,0887 ± 0,0021 | 0,4526 ± 0,6260 | 0,0769 ± 0,0016 |
| [Disturbance](results/final/drug-disturbance.png) | Beban +0,12 pada langkah 100–159 | 0,1091 ± 0,0016 | 0,4914 ± 0,6796 | 0,1039 ± 0,0011 |
| [Gain shift](results/final/drug-gain_shift.png) | Gain turun dari 0,70 ke 0,385 mulai langkah 120 | 0,0988 ± 0,0018 | 0,3462 ± 0,3669 | 0,0867 ± 0,0016 |
| [Noisy](results/final/drug-noisy.png) | Simpangan baku noise sensor naik dari 0,005 ke 0,04 | 0,0900 ± 0,0038 | 0,1973 ± 0,1520 | 0,0787 ± 0,0062 |
| [Sensor dropout](results/final/drug-sensor_dropout.png) | Pengukuran hilang pada langkah 100–119 | 0,0865 ± 0,0022 | 0,4766 ± 0,6168 | 0,0766 ± 0,0016 |

### Interpretasi dan keterbatasan

- **Batas operasi.** PI dan adaptif masing-masing mencatat 0 dari 25 episode dengan pelanggaran. Pada Q-learning, 16 dari 75 episode keluar dari rentang 0,20–1,50 setidaknya sekali. Sebanyak 14 di antaranya berasal dari seed pelatihan 22 dan 2 dari seed 33. Seluruh seed tetap disertakan. [Rekap pelanggaran](results/final/analysis_a4/safety_summary.csv) · [Hasil per seed](results/final/per-training-seed.csv)
- **Tracking dan biaya input.** Saat gain turun, adaptif berada dalam toleransi ±0,05 selama 42,2% waktu, dibandingkan 32,8% untuk PI. Biaya input adaptif mencapai 2,7452 dan PI 2,6347. Pada kasus ini, ketepatan tracking yang lebih tinggi disertai penggunaan input yang lebih besar. [Metrik lengkap](results/final/summary.csv)
- **Kehalusan input.** Pada metode adaptif, total variasi input naik dari 1,9952 pada kondisi nominal menjadi 8,1475 saat sensor lebih bising. Kenaikan RMSE dari 0,0769 menjadi 0,0787 hanya menunjukkan sebagian dampak noise. [Grafik variasi input](results/final/analysis_a4/total_variation.png)

![Perbandingan keluaran, input aktual, dan estimasi gain pada skenario gain shift](results/final/drug-gain_shift.png)

Grafik menggunakan seed evaluasi 10000 dan tabel Q dari seed pelatihan 11. Untuk melihat variasi kebijakan, lihat [ketiga tabel Q pada skenario yang sama](results/final/drug-gain_shift-q-seeds.png) dan [kurva pelatihan](results/final/training-returns.png).

Seluruh parameter dan batas operasi menggunakan satuan ternormalisasi untuk pembelajaran. Hasil ini terbatas pada simulator dan skenario yang diuji. Penerapan klinis membutuhkan model dan validasi tersendiri.

## Panduan berkas

| Berkas | Fungsi |
|---|---|
| [run_project.py](run_project.py) dan [locked_files.json](locked_files.json) | Menjalankan eksperimen dan memeriksa integritas enam berkas simulator melalui SHA-256. |
| [plants.py](plants.py) dan [environment.py](environment.py) | Mendefinisikan dinamika, referensi, skenario, observasi, pembatas, dan reward. |
| [experiment.py](experiment.py) dan [metrics.py](metrics.py) | Menjalankan episode, melatih tabel Q, dan menghitung metrik dari keluaran setelah setiap transisi. |
| [student-workbook.ipynb](student-workbook.ipynb) | Menyediakan contoh pengenalan simulator dan pemeriksaan prediksi satu langkah. |
| [analysis_anggota4.py](analysis_anggota4.py) | Memeriksa kelengkapan protokol dan menghasilkan [rekap evaluasi](results/final/analysis_a4/evaluation_summary.csv), [episode gagal](results/final/analysis_a4/failed_runs.csv), serta [lima kasus tersulit](results/final/analysis_a4/difficult_cases.csv). |

Simulator dan kerangka awal berasal dari materi mata kuliah Sistem Otomasi Biomedis. Rincian tersedia pada [ketentuan tugas](ASSIGNMENT.md), [spesifikasi plant](PLANTS.md), [parameter awal](SUGGESTED_SETTINGS.md), dan [referensi model](REFERENCES.md).
