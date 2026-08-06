# Konteks Proyek Skripsi — untuk ditempel di claude.ai

Tempel SELURUH isi file ini sebagai pesan pertama di chat claude.ai baru
(atau unggah filenya langsung), lalu lanjutkan dengan permintaan spesifik,
misalnya: *"Bantu saya tulis Bab I Pendahuluan berdasarkan konteks di atas,
sesuai pedoman UIR yang saya lampirkan."*

---

## 1. Judul Penelitian (final)

**IDENTIFIKASI DAN PEMANTAUAN PENYAKIT DAUN BAWANG MERAH MENGGUNAKAN LARGE
VISION-LANGUAGE MODEL (LVLM) BERBASIS APLIKASI MOBILE**

## 2. Apa yang diteliti (ringkas)

Sistem identifikasi penyakit daun bawang merah (*Allium cepa*) berbasis LVLM
**zero-shot** (tanpa fine-tuning/training) yang dipanggil lewat API, ditanamkan
ke aplikasi mobile yang juga menyimpan **riwayat pemindaian** sebagai sarana
pemantauan kondisi tanaman dari waktu ke waktu.

**5 kelas:** Purple Blotch, Botrytis Leaf Blight, Downy Mildew, Rust, Healthy Leaf.

## 3. Perjalanan teknis (penting untuk Latar Belakang / Metode — jangan disembunyikan, ini justru kekuatan naskah)

**Fase 1 — Eksperimen awal (model `qwen/qwen3-vl-8b-instruct`).**
4 varian prompt diuji (direct, chain-of-thought, structured, enhanced).
Prompt `enhanced` (deskripsi visual rinci + peringatan disambiguasi antarkelas)
terbaik, awalnya dilaporkan 72,9%.

**Fase 2 — Audit metodologi (temuan kritis, mengubah kesimpulan).**
Ditemukan 6 bug pengukuran yang membuat angka 72,9% **tidak valid**:
1. 16 dari 140 gambar test adalah duplikat byte-identik (dataset tidak benar-benar seimbang)
2. `max_tokens=256` memotong 79/140 output *chain-of-thought* sebelum selesai
3. Parser menebak label dari teks penalaran yang terpotong, bukan jawaban asli
4. Recall dihitung tanpa menghitung kegagalan `UNKNOWN` (recall tergelembung)
5. Output mentah cuma disimpan 120 karakter pertama — tidak bisa diaudit
6. Prompt terbaik dipilih DAN dievaluasi dari data yang sama (bias seleksi)

Perbaikan: dataset di-dedup jadi 110 gambar (22/kelas), dibagi **dev (30,
pemilih prompt) / test (80, angka final held-out)**, parser dibuat `strict`
untuk prompt berformat wajib, metrik dihitung ulang dengan benar.

**Fase 3 — Pencarian model terbaik.** 4 model LVLM diuji ulang secara adil pada
data bersih yang sama, dengan uji signifikansi McNemar eksak + koreksi Holm dan
interval kepercayaan 95% (metode Wilson):

| Model | Prompt terbaik | Akurasi (test, n=80) | 95% CI |
|---|---|---|---|
| **`google/gemini-3.1-flash-lite`** | **enhanced_v2** | **82,5%** | 72,7–89,3% |
| `qwen/qwen3-vl-235b-a22b-instruct` | enhanced_v2 | 76,2% | 65,9–84,2% |
| `meta-llama/llama-4-maverick` | enhanced | 72,5% | 61,9–81,1% |
| `qwen/qwen3-vl-8b-instruct` (awal) | enhanced | 67,5% *(bukan 72,9% yang dilaporkan sebelumnya)* | 56,6–76,8% |

Gemini signifikan lebih baik dari model awal (McNemar+Holm, p=0,0452).

**Temuan penting untuk Bab IV:**
- **0 dari 64** kasus penyakit divonis "sehat" oleh Gemini (vs 10/64 di model
  awal) — metrik keselamatan paling penting untuk aplikasi petani, karena
  penyakit yang terlewat lebih merugikan daripada penyakit yang salah nama.
- Makin kuat modelnya, makin kecil pengaruh *prompt engineering* (rentang
  akurasi antar-prompt: 5,0 poin di Gemini vs 18,8 poin di model awal) — prompt
  engineering berfungsi sebagai kompensasi model lemah, bukan pengganda model kuat.
- Reproducibility: `temperature=0` tidak menjamin hasil identik karena
  OpenRouter merutekan ke provider berbeda tanpa pemberitahuan.

**Prompt final yang dipakai:** `enhanced_v2` — revisi dari `enhanced` dengan
tiga penangkal: urutan pemeriksaan gejala difus didahulukan (untuk Downy
Mildew), "gerbang sehat" 3-syarat sebelum boleh menjawab Healthy Leaf, dan
field `CONFIDENCE` (tidak informatif, 121/124 selalu "High") diganti
`SECOND_GUESS` (dugaan kelas kedua).

## 4. Implementasi sistem

- **Backend:** FastAPI (`app/api.py`), satu endpoint `POST /predict`,
  membungkus panggilan LVLM + info penyakit statis, menyembunyikan API key.
- **Mobile app:** awalnya dibangun dengan **Flutter**, lalu **dipindah ke React
  Native/Expo** karena Flutter+emulator Android terlalu berat untuk laptop
  pengembang (masalah performa, bukan masalah desain arsitektur).
- **Fitur:** ambil foto (kamera/galeri) → kirim ke backend → tampilkan
  diagnosis + saran penanganan → simpan ke **riwayat lokal (SQLite di
  perangkat)** sebagai wujud "pemantauan" pada judul.
- Info penyakit (patogen/penyebab/gejala/penanganan) bersumber dari satu
  tempat di backend (`src/disease_info.py`), tidak diduplikasi ke sisi klien.

## 5. Keterbatasan yang harus jujur disebutkan di naskah

- Ukuran sampel kecil (test n=80) → CI akurasi masih lebar (~20 poin)
- Downy Mildew tetap kelas tersulit meski sudah membaik (recall 75% di Gemini)
- Sumber dataset, lisensi, cara sampling, dan verifikator ground truth **belum
  terdokumentasi** — harus dilengkapi sebelum sidang
- Info penanganan di `disease_info.py` masih rangkuman umum, **belum
  diverifikasi ke sumber agronomi resmi** (Balitsa/BPTP/jurnal fitopatologi)
- Sistem ini bukan alat diagnosis tunggal — bukan dasar keputusan pemakaian
  fungisida tanpa verifikasi penyuluh

## 6. Draf Latar Belakang yang sudah ditulis (siap dipakai/direvisi)

Bawang merah (*Allium cepa* L.) merupakan komoditas hortikultura strategis di
Indonesia yang berperan penting dalam ketahanan pangan dan perekonomian
petani. Produktivitas tanaman bawang merah kerap terganggu oleh serangan
penyakit pada daun, seperti *Purple Blotch* yang disebabkan oleh cendawan
*Alternaria porri*, *Botrytis Leaf Blight* akibat *Botrytis squamosa*, *Downy
Mildew* yang disebabkan oleh *Peronospora destructor*, serta *Rust* akibat
*Puccinia allii*. Keterlambatan identifikasi gejala awal penyakit tersebut,
ditambah minimnya pemantauan berkelanjutan terhadap kondisi tanaman dari waktu
ke waktu, dapat menyebabkan penurunan hasil panen secara signifikan, terutama
pada sentra produksi berskala kecil dan menengah yang masih mengandalkan
pengamatan visual oleh penyuluh lapangan.

Pendekatan identifikasi konvensional tersebut memiliki keterbatasan dari sisi
jangkauan, subjektivitas penilaian, dan ketersediaan tenaga ahli. Selain itu,
petani umumnya tidak memiliki catatan riwayat kondisi tanaman yang terstruktur,
sehingga sulit memantau perkembangan atau kekambuhan suatu penyakit pada lahan
yang sama dari satu waktu pengamatan ke waktu berikutnya. Berbagai penelitian
sebelumnya telah mengembangkan sistem deteksi otomatis berbasis *convolutional
neural network* (CNN) yang dilatih menggunakan dataset citra berlabel dalam
jumlah besar (Pacal et al., 2024). Meskipun mampu mencapai akurasi tinggi pada
kondisi terkontrol, pendekatan tersebut memiliki dua kelemahan mendasar:
pertama, kebutuhan proses pelatihan ulang (*retraining*) setiap kali terdapat
penambahan kelas penyakit baru; kedua, keluaran yang dihasilkan umumnya hanya
berupa label kelas tanpa disertai penjelasan visual, rekomendasi penanganan,
maupun mekanisme pencatatan riwayat yang dapat dipantau petani secara
berkelanjutan.

Perkembangan *large vision-language model* (LVLM) beberapa tahun terakhir
membuka peluang pendekatan alternatif. Model-model LVLM memiliki kemampuan
*zero-shot*, yaitu mengenali dan menjelaskan objek visual tanpa memerlukan
pelatihan khusus pada dataset target, sekaligus menghasilkan deskripsi bahasa
alami yang menyertakan alasan visual di balik suatu klasifikasi dalam satu
kali proses inferensi. Berdasarkan pengujian awal terhadap beberapa variasi
rekayasa *prompt* (*prompt engineering*) dan beberapa kandidat model, kombinasi
model `google/gemini-3.1-flash-lite` dengan *prompt* `enhanced_v2` terbukti
memberikan akurasi identifikasi tertinggi (82,5%) serta yang terpenting, tidak
pernah keliru menyatakan daun sakit sebagai sehat, sehingga dipilih sebagai
konfigurasi tetap yang digunakan pada tahap implementasi sistem.

Kemampuan LVLM tersebut berpotensi mengatasi kelemahan pendekatan CNN
konvensional dari sisi ketiadaan penjelasan kontekstual, namun belum menjawab
kebutuhan petani akan pemantauan kondisi tanaman secara berkelanjutan.
Penelitian ini karena itu tidak berhenti pada tahap identifikasi, melainkan
mengintegrasikan hasil identifikasi LVLM ke dalam aplikasi *mobile* yang
dilengkapi fitur pencatatan riwayat pemindaian (*monitoring*), sehingga petani
dapat memfoto daun bawang merah secara langsung, memperoleh diagnosis beserta
rekomendasi penanganan, dan meninjau kembali riwayat kondisi tanaman dari
waktu ke waktu sebagai dasar pengambilan keputusan perawatan dan pencegahan
penyakit selanjutnya.

Berdasarkan uraian tersebut, penelitian ini bertujuan menjawab bagaimana
performa *Large Vision-Language Model* (LVLM) dalam mengidentifikasi lima
kondisi daun bawang merah (*Purple Blotch*, *Botrytis Leaf Blight*, *Downy
Mildew*, *Rust*, dan daun sehat), serta bagaimana hasil identifikasi tersebut
dapat diintegrasikan ke dalam aplikasi *mobile* yang dilengkapi fitur
pemantauan riwayat guna mendukung pengambilan keputusan petani dalam
perawatan dan pencegahan penyakit secara praktis dan berkelanjutan.

## 7. Yang BELUM ditulis untuk Bab I (perlu dibuat dari nol)

Struktur Bab I Pendahuluan (pedoman UIR) perlu bagian berikut, yang belum
pernah dibahas sama sekali di percakapan sebelumnya:
- 1.2 Identifikasi Masalah
- 1.3 Rumusan Masalah
- 1.4 Batasan Masalah
- 1.5 Tujuan Penelitian
- 1.6 Manfaat Penelitian

## 8. Aturan format & bahasa UIR yang relevan untuk Bab I

- Bahasa Indonesia formal baku (PUEBI), sudut pandang orang ketiga/pasif
  ("penelitian ini bertujuan...", bukan "saya melakukan...")
- Istilah asing dicetak *miring*: *zero-shot*, *large vision-language model*, dll.
- Sitasi format APA edisi 7, wajib pakai reference manager (Mendeley/EndNote)
- Rumusan Masalah dalam bentuk pertanyaan "mengapa" dan "bagaimana", format poin bernomor
- Batasan Masalah: ruang lingkup + alasan pembatasan + asumsi
- Tujuan Penelitian: bentuk poin-poin, biasanya paralel dengan Rumusan Masalah
- Tanda rincian pakai angka/huruf latin, BUKAN bullet (•, -, *)
- Kata hubung ("sehingga", "karena") tidak boleh di awal kalimat
- Font Times New Roman 12pt, margin atas/bawah 3cm, kiri 4cm, kanan 3cm, spasi 2

## 9. Referensi yang sudah diverifikasi asli (APA 7, siap pakai)

Ge, J., Gan, Y., Luo, H., Qiu, M., Zhang, J., & Chen, H. (2023). *Chain of
thought prompt tuning in vision-language models*. arXiv. https://arxiv.org/abs/2304.07919

Nguyen Quoc, K., Le Thi Thu, L., & Quach, L.-D. (2025). A vision-language
foundation model for leaf disease identification. *Expert Systems with
Applications*, 130084. https://doi.org/10.1016/j.eswa.2025.130084

Pacal, I., Kunduracioglu, I., Alma, M. H., Deveci, M., Kadry, S., Nedoma, J.,
Slany, V., & Martinek, R. (2024). A systematic review of deep learning
techniques for plant diseases. *Artificial Intelligence Review*, *57*(11),
Article 304. https://doi.org/10.1007/s10462-024-10944-7

Qwen Team. (2025). *Qwen2.5-VL technical report*. arXiv. https://arxiv.org/abs/2502.13923

Vikhe, B. B., et al. (2025). Image-based onion leaf disease identification
using a CNN-Transformer hybrid approach. *International Journal of Image and
Data Fusion*, *16*(1). https://doi.org/10.1080/19479832.2025.2561938

Zhang, Y., Cai, T., Zhang, Y., & Ding, K. (2024). Few-shot image
classification of crop diseases based on vision–language models. *Sensors*,
*24*(18), Article 6109. https://doi.org/10.3390/s24186109

> Catatan: nama lengkap semua penulis pada Ge et al. dan Zhang et al. belum
> terverifikasi penuh — cek ulang di halaman DOI sebelum masuk Mendeley.
