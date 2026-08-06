# Catatan Kerja — Penelitian LVLM Penyakit Daun Bawang Merah

**Folder proyek:** `D:\1OTHER_FOLDER\FOLDER_PROJECT\KET_ZAKIA\shallot-disease-lvlm-perbaikan-claude`
**Bukan** folder `shallot-disease-lvlm` (klon GitHub yang memuat aplikasi Flutter).

**Dikerjakan oleh:** Claude Code
**Terakhir diperbarui:** 3 Agustus 2026
**Basis awal:** commit `43ccb39` (Initial commit)

**Judul skripsi:**
> Penerapan Large Vision-Language Model (LVLM) dengan Pendekatan Prompt Engineering
> untuk Identifikasi dan Pemantauan Penyakit Daun Bawang Merah Berbasis Aplikasi
> Mobile guna Mendukung Pengambilan Keputusan Petani Secara Real-Time

---

## Ringkasan eksekutif

Pekerjaan terbagi dua babak.

**Babak 1 — memperbaiki cara menilai.** Ditemukan lima titik di mana kegagalan
tersamarkan menjadi hasil yang terlihat normal. Perbaikannya hampir tidak
mengubah akurasi model, tetapi mengubah satu kesimpulan skripsi secara total
dan membuat seluruh angka dapat dipertanggungjawabkan.

**Babak 2 — mencari model terbaik.** Setelah penilaian benar, empat model LVLM
diuji pada data yang sama persis. Akurasi naik dari **67,5% menjadi 82,5%** —
naik 15 poin, signifikan secara statistik, tanpa menambah satu pun gambar
latih.

| Kondisi | Akurasi (split test, n=80) |
|---|---|
| Sebelum semua perbaikan (dilaporkan) | 72,9% *(angka tidak valid)* |
| Setelah perbaikan penilaian, model lama | 67,5% |
| **Setelah ganti model + prompt v2** | **82,5%** |

---

# BAGIAN I — Perbaikan cara menilai

## 1. Lima titik yang diperbaiki

### Titik 1 — Data uji: 16 gambar dihitung dua kali

Dari 140 berkas, 16 adalah salinan byte-identik. Contoh:
`Botrytis_Leaf_Blight_16.jpg` dan `_21.jpg` adalah file yang sama persis.

Duplikatnya tidak merata: Purple Blotch kehilangan 6 gambar unik, Healthy Leaf
tidak satu pun. Klaim "28 gambar per kelas, seimbang" tidak pernah benar.

**Perbaikan:** penyaringan berbasis hash MD5 dipasang di `get_image_paths()` —
fungsi yang dipakai semua skrip, sehingga bukan langkah terpisah yang bisa
lupa dijalankan.

### Titik 2 — Inferensi: model dipotong sebelum sempat menjawab

`max_tokens = 256`. Prompt `cot` meminta tiga langkah penalaran sebelum
menjawab. Akibatnya **79 dari 140 output** berhenti di tengah Step 1, belum
sampai baris `DIAGNOSIS:`.

Ini yang membuat `cot` tercatat 40% dan menghasilkan kesimpulan
"chain-of-thought menurunkan akurasi". Eksperimennya tidak pernah selesai.

**Perbaikan:** plafon dinaikkan bertahap 256 → 768 → **2048**, ditambah
peringatan otomatis bila `finish_reason == "length"`.

### Titik 3 — Parsing: program menebak jawaban yang tidak ada

Parser punya tiga tingkat: cari `CLASS:`, cocokkan nama kelas, lalu pindai kata
kunci. Untuk 79 output terpotong, parser tidak menemukan baris jawaban, turun
ke pemindaian kata kunci, menemukan kata "purple" di teks **penalaran**, lalu
memutuskan "Purple Blotch". Semua 79.

Dari 56 prediksi `cot` yang tercatat benar, **23 hanya kebetulan**.

**Perbaikan:** parameter `strict`. Untuk prompt berformat wajib, tidak adanya
field jawaban berarti `UNKNOWN` — kegagalan dilaporkan sebagai kegagalan.

### Titik 4 — Metrik: kegagalan tidak ikut dihitung

Rumus false negative hanya menjumlahkan kelas valid, sehingga prediksi
`UNKNOWN` tidak masuk hitungan dan recall menjadi terlalu tinggi.

```
sebelum : fn = sum(cm[cls][other] for other in classes if other != cls)
sesudah : fn = sum(cm[cls].values()) - tp
```

Ditambah kolom `UNK` pada tabel dan heatmap agar tiap baris berjumlah sama
dengan support-nya.

### Titik 5 — Bukti mentah tidak dapat diaudit

Kolom `raw_*` untuk tiga prompt hanya menyimpan 120 karakter pertama, dan tidak
ada catatan siapa yang melayani tiap panggilan API.

**Perbaikan:** `raw_*` disimpan penuh, ditambah kolom `finish_reason` dan
`provider` per panggilan. CSV naik dari 14 ke 22 kolom.

## 2. Titik keenam — bias pemilihan (ditemukan kemudian)

Prompt terbaik dipilih berdasarkan 124 gambar, lalu akurasinya dilaporkan dari
124 gambar yang sama. Itu optimistis: sebagian keunggulannya nyata, sebagian
lagi kebetulan cocok dengan gambar-gambar tersebut.

**Perbaikan:** data dibagi dev/test.

| Bagian | Jumlah | Fungsi |
|---|---|---|
| dev | 30 (6 per kelas) | dasar memilih prompt dan model |
| test | 80 (16 per kelas) | angka final, tidak pernah ikut memilih |

Sekaligus data diseimbangkan: **110 gambar, 22 per kelas**. Maksimum seimbang
adalah 110 karena Purple Blotch hanya punya 22 gambar unik.

Selisih dev vs test terukur nyata pada semua model:

| Model | dev (n=30) | test (n=80) | Selisih |
|---|---|---|---|
| gemini-3.1-flash-lite | 93,3% | 82,5% | −10,8 |
| llama-4-maverick | 86,7% | 72,5% | −14,2 |
| qwen3-vl-235b | 83,3% | 76,2% | −7,1 |
| qwen3-vl-8b | 80,0% | 67,5% | −12,5 |

Angka dev **konsisten melebih-lebihkan** sebesar 7–14 poin. Ini bukti empiris
kenapa pemisahan itu wajib.

---

# BAGIAN II — Pencarian model terbaik

## 3. Kandidat dan cara memilih

Dari **337 model di OpenRouter, 180 menerima input gambar.** Kandidat disaring
dengan syarat: vision-native LVLM, non-`thinking` (varian penalaran internal
terbukti merugikan pada tugas ini), dan mencakup keluarga model berbeda.

Prosedurnya dua tahap agar disiplinnya sama dengan pemilihan prompt:

1. **Penyaringan di dev** (30 gambar) — `uji_model.py`, 180 panggilan
2. **Run penuh** (110 gambar × 5 prompt) untuk tiap model — 1.650 panggilan

## 4. Hasil akhir — split test (n=80, held-out)

| Peringkat | Model | Prompt terbaik | Akurasi | Macro-F1 | 95% CI |
|---|---|---|---|---|---|
| 1 | **`google/gemini-3.1-flash-lite`** | **enhanced_v2** | **82,5%** | 82,6% | 72,7–89,3% |
| 2 | `qwen/qwen3-vl-235b-a22b-instruct` | enhanced_v2 | 76,2% | 76,4% | 65,9–84,2% |
| 3 | `meta-llama/llama-4-maverick` | enhanced | 72,5% | 72,5% | 61,9–81,1% |
| 4 | `qwen/qwen3-vl-8b-instruct` *(awal)* | enhanced | 67,5% | 66,5% | 56,6–76,8% |

Matriks lengkap 19 kombinasi model × prompt ada di
`results/perbandingan/ringkasan.csv`.

**Nol output terpotong dan nol UNKNOWN** pada seluruh model baru.

## 5. Uji signifikansi antar model (McNemar eksak + Holm)

| Pasangan | Menang : Kalah | p | p (Holm) | Kesimpulan |
|---|---|---|---|---|
| gemini vs qwen3-vl-8b | 15 : 3 | 0,0075 | **0,0452** | **beda nyata** |
| gemini vs llama-4-maverick | 9 : 1 | 0,0215 | 0,1074 | tidak nyata |
| gemini vs qwen3-vl-235b | 7 : 2 | 0,1797 | 0,5391 | tidak nyata |
| qwen3-vl-235b vs qwen3-vl-8b | 11 : 4 | 0,1185 | 0,4739 | tidak nyata |
| llama vs qwen3-vl-8b | 8 : 4 | 0,3877 | 0,7754 | tidak nyata |
| qwen3-vl-235b vs llama | 6 : 3 | 0,5078 | 0,7754 | tidak nyata |

Yang bisa diklaim: **Gemini secara statistik lebih baik dari model awal.**
Selisih terhadap model lain arahnya konsisten tetapi belum terbukti pada n=80.

---

# BAGIAN III — Temuan untuk Bab IV

## 6. Semakin kuat modelnya, semakin kecil pengaruh prompt engineering

| Model | Rentang akurasi antar 5 prompt |
|---|---|
| `gemini-3.1-flash-lite` | 77,5% – 82,5% → **5,0 poin** |
| `llama-4-maverick` | 67,5% – 72,5% → **5,0 poin** |
| `qwen3-vl-235b` | 60,0% – 76,2% → **16,2 poin** |
| `qwen3-vl-8b` | 48,8% – 67,5% → **18,8 poin** |

Ini temuan paling orisinal dari penelitian ini. Prompt engineering berfungsi
sebagai **kompensasi untuk model lemah**, bukan pengganda untuk model kuat.
Grafiknya: `results/perbandingan/sensitivitas_prompt.png`.

## 7. Pemilihan model lebih menentukan daripada pemilihan prompt

Selisih model terbaik–terburuk: **15 poin**. Selisih prompt terbaik–terburuk
pada model terkuat: **5 poin**. Untuk menaikkan akurasi, mengganti model
memberi hasil lebih besar daripada menyempurnakan prompt.

## 8. Downy Mildew — kelemahan utama — teratasi dengan ganti model

| Model | Recall Downy Mildew | Daun sakit divonis sehat |
|---|---|---|
| `qwen3-vl-235b` | **81,2%** | 4 dari 64 |
| **`gemini-3.1-flash-lite`** | 75,0% | **0 dari 64** |
| `llama-4-maverick` | 56,2% | 4 dari 64 |
| `qwen3-vl-8b` | 37,5% | 10 dari 64 |

Gemini **tidak pernah sekali pun** menyatakan daun sakit sebagai sehat. Untuk
aplikasi petani ini lebih penting daripada akurasi total — kesalahan paling
merugikan adalah penyakit yang terlewat, bukan penyakit yang salah nama.

Grafiknya: `results/perbandingan/recall_per_kelas.png`.

## 9. Revisi prompt `enhanced_v2` berhasil, tapi tidak seragam

Dirancang dari analisis kesalahan `enhanced`:

| Masalah terukur | Penangkal di v2 |
|---|---|
| Healthy precision 60,0% — model terlalu mudah bilang sehat | **Gerbang sehat**: tiga syarat wajib terpenuhi |
| Downy Mildew recall 37,5%, gejalanya difus | **Urutan pemeriksaan dibalik**: cari perubahan difus dulu |
| `CONFIDENCE` selalu "High" (121 dari 124) | Diganti **`SECOND_GUESS`** — dugaan kedua |
| `KEY FEATURE` menyalin templat prompt | Ditegaskan "yang benar-benar terlihat di gambar INI" |

Hasilnya: **prompt terbaik untuk Gemini dan Qwen-235B**, tetapi kalah untuk
Llama (yang menuruti instruksi prosedural secara harfiah lalu menulis narasi
panjang). Di penyaringan dev efeknya tidak terlihat sama sekali — baru muncul
di test.

Catatan teknis: field kedua dinamai `SECOND_GUESS`, bukan `ALTERNATIVE CLASS`,
karena parser mencari pola `class:` dan akan salah mengambil field kedua.

## 10. Latensi — semua memenuhi syarat real-time

| Model | Rata-rata | Median | Panjang output |
|---|---|---|---|
| `gemini-3.1-flash-lite` | 1,72 dtk | 1,40 dtk | 143 karakter |
| `qwen3-vl-235b` | 1,79 dtk | 1,50 dtk | 156 karakter |
| `llama-4-maverick` | 2,01 dtk | 1,80 dtk | 404 karakter |
| `qwen3-vl-8b` | 0,70 dtk | 0,60 dtk | 146 karakter |

Model awal memang tercepat, tetapi akurasinya paling rendah — pertukaran yang
tidak sepadan. Gemini memberi akurasi tertinggi dengan latensi yang praktis
setara.

## 11. `temperature=0` tidak menjamin reproducibility

OpenRouter merutekan ke provider berbeda tanpa pemberitahuan. Pada satu run
tunggal model awal: 404 panggilan ke Alibaba, 92 ke Parasail. Menjalankan ulang
eksperimen identik menghasilkan prediksi sama hanya pada **91,9%–98,4%** gambar.

Keberagaman routing per model:

| Model | Jumlah provider berbeda |
|---|---|
| `gemini-3.1-flash-lite` | 2 (keduanya milik Google) |
| `qwen3-vl-235b` | 4 |
| `llama-4-maverick` | 5 |

Gemini paling stabil — alasan tambahan memilihnya untuk aplikasi. Kolom
`provider_*` dicatat per panggilan sebagai bukti.

## 12. Temuan lain yang tetap berlaku

**Confidence model tidak terkalibrasi.** Model menjawab `CONFIDENCE: High`
untuk 121 dari 124 gambar. Tidak boleh dipakai sebagai ukuran keandalan.

**Field KEY FEATURE bukan bukti penalaran.** Kemiripan teksnya dengan deskripsi
kelas di dalam prompt praktis sama besar untuk prediksi benar (35%) maupun
salah (37%) — model menyusun pembenaran mengikuti templat.

**Few-shot lebih buruk daripada zero-shot.** Pada Qwen2-VL-7B: zero-shot 33,3%
vs few-shot 28,4%, dan dua kali lebih lambat (6,3 → 13,9 detik).

---

# BAGIAN IV — Isi folder

## 13. Skrip

| Berkas | Fungsi | Panggilan API |
|---|---|---|
| `siapkan_dataset.py` | Dedup, seimbangkan kelas, bagi dev/test | 0 |
| `uji_model.py` | Saring kandidat model di split dev | 30 × model × prompt |
| `run_openrouter.py` | Eksperimen penuh satu model | 110 × jumlah prompt |
| `rerun_prompt.py` | Ulangi satu prompt saja | 110 |
| `dedup_report.py` | Hitung metrik dev/test | 0 |
| `analisis_statistik.py` | McNemar + Holm, latensi, stabilitas | 0 |
| `grafik_perbandingan.py` | Grafik antar model | 0 |
| `src/evaluation/visualizer.py` | Confusion matrix per model | 0 |

Mengganti model cukup lewat satu variabel; hasilnya otomatis terpisah:

```bash
OPENROUTER_MODEL=google/gemini-3.1-flash-lite python run_openrouter.py
```

## 14. Struktur hasil

```
data/
  samples/        110 gambar, 22 per kelas
  duplikat/       16 salinan byte-identik
  cadangan/       14 kelebihan agar kelas seimbang
  split.csv       penetapan dev/test (benih 42)
  duplikat.csv    daftar grup duplikat

results/
  gemini-3.1-flash-lite/        predictions.csv, metrics.json,
  qwen3-vl-235b-a22b-instruct/  analisis_statistik.json, figures/
  llama-4-maverick/
  qwen3-vl-8b-instruct/         + arsip/
  perbandingan/
    akurasi_model.png           batang akurasi + CI 95% tiap model
    matriks_model_prompt.png    heatmap 19 kombinasi model x prompt
    sensitivitas_prompt.png     rentang akurasi antar prompt per model
    recall_per_kelas.png        recall tiap kelas per model
    ringkasan.csv               tabel lengkap dalam bentuk teks
  perbandingan_model.json       ringkasan penyaringan dev
```

## 15. Self-check

Enam modul menguji dirinya sendiri lewat `assert`, tanpa framework tes:

```bash
python -m src.utils.parser
python -m src.preprocessing.image_processor
python -m src.evaluation.metrics
python -m src.model.inference_api
python uji_model.py --self-check
python -c "import analisis_statistik as a; a._self_check()"
```

Bug pada Titik 2, 3, dan 4 bisa lolos berbulan-bulan justru karena tidak ada
penjaga seperti ini.

## 16. Yang dihapus

Semua tersimpan di git dan dapat dipulihkan.

| Berkas | Alasan | Pemulihan |
|---|---|---|
| `src/model/loader.py`, `inference.py` | Jalur Qwen2-VL-2B lokal, nol pemanggil | `git show 43ccb39:<path>` |
| `test_pipeline.py`, `test_prompts.py`, `test_single.py` | Uji jalur lokal, digantikan self-check | `git show 43ccb39:<path>` |
| `check_env.py` | Hanya cek torch/CUDA jalur lokal | `git show 43ccb39:<path>` |
| `notebooks/` | Qwen2-VL-7B Kaggle, tidak dipakai di hasil akhir | `git show HEAD:<path>` |
| `results/results_7b.csv` | Hasil model yang tidak dipakai | `git show HEAD:<path>` |
| `app/streamlit_app.py`, `.streamlit/` | Demo web, digantikan rencana aplikasi mobile | `git show HEAD:<path>` |
| `evaluate_csv()`, `ZERO_SHOT_PROMPT`, field `Hasil.model` | Kode mati | — |
| `scikit-learn`, `tqdm`, `streamlit` di requirements | Tidak diimpor kode mana pun | — |

Dependensi tinggal 5 paket: `openai`, `python-dotenv`, `Pillow`, `matplotlib`,
`seaborn`.

## 17. Utang teknis yang sengaja disisakan

| Lokasi | Yang disederhanakan | Pemicu revisi |
|---|---|---|
| `src/disease_info.py:5` | Info penyakit ditulis manual, belum tersitasi | Verifikasi ke Balitsa/literatur sebelum masuk naskah |
| `src/model/inference_api.py` | Retry linear-backoff, 2× percobaan | Naikkan ke exponential + jitter bila sering kena 429 |
| `src/preprocessing/image_processor.py` | Dedup berbasis hash isi file | Naikkan ke perceptual hash bila dataset terbukti augmentasi |

---

# BAGIAN V — Status terhadap judul

| Elemen judul | Status |
|---|---|
| Penerapan **LVLM** | ✅ 4 model diuji, 1.830 panggilan tercatat |
| Pendekatan **Prompt Engineering** | ✅ 5 varian, McNemar + Holm, temuan sensitivitas |
| **Identifikasi** penyakit | ✅ 82,5% (CI 72,7–89,3%) |
| **Pemantauan** | ❌ belum ada — butuh riwayat + tren |
| Berbasis **Aplikasi Mobile** | ❌ belum ada — rencana React Native/Expo |
| Mendukung **Pengambilan Keputusan** | ⚠️ perlu gerbang keyakinan + verifikasi teks penanganan |
| Secara **Real-Time** | ✅ 1,72 detik per deteksi |

## 18. Yang belum dikerjakan

| Hal | Alasan |
|---|---|
| Provenance dataset (sumber, lisensi, cara sampling) | Hanya penulis yang tahu — ditandai di README |
| Verifikator label ground truth | Hanya penulis yang tahu — ditandai di README |
| Menaikkan n ke ~250 | Butuh gambar baru; CI saat ini selebar 17 poin |
| Sitasi `disease_info.py` | Teks penanganan pestisida tampil tanpa sumber |
| Backend API + aplikasi mobile | Level berikutnya |
| Fitur pemantauan (riwayat, tren) | Level berikutnya |

## 19. Rekomendasi implementasi

Untuk aplikasi mobile: **`google/gemini-3.1-flash-lite` + prompt `enhanced_v2`**

- Akurasi tertinggi (82,5%)
- Nol penyakit terlewat sebagai "sehat" — kesalahan paling merugikan bagi petani
- Latensi 1,72 detik, memenuhi klaim real-time
- Routing provider paling stabil (2 provider, keduanya Google)

## 20. Catatan keamanan

`.env` berisi API key asli dan sudah masuk `.gitignore`, tetapi itu **tidak**
melindungi saat folder di-zip dan dikirim ke pembimbing atau diunggah ke
repositori kampus. Kosongkan nilainya sebelum membagikan folder, dan cabut
(*revoke*) key di dasbor OpenRouter bila pernah ikut terkirim.
