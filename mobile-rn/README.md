# Aplikasi Mobile — Deteksi Penyakit Daun Bawang Merah

Aplikasi React Native (Expo SDK 57) untuk identifikasi penyakit daun bawang
merah dan pemantauan riwayatnya. Menggantikan versi Flutter di folder `mobile/`.

Deteksi dijalankan oleh **LVLM `google/gemini-3.1-flash-lite`** dengan prompt
`enhanced_v2` melalui backend FastAPI (`../app/api.py`) — aplikasi ini tidak
memuat model apa pun di perangkat.

## Cara menjalankan

Butuh dua terminal. **HP dan laptop harus berada di jaringan Wi-Fi yang sama.**

**1. Nyalakan backend** (dari akar repositori):

```bash
python -m uvicorn app.api:app --host 0.0.0.0 --port 8000
```

`--host 0.0.0.0` wajib; tanpa itu backend hanya bisa diakses dari laptop sendiri.

**2. Nyalakan aplikasi:**

```bash
cd mobile-rn && npx expo start
```

Pindai QR yang muncul memakai aplikasi **Expo Go** di HP Android.

Alamat backend terdeteksi otomatis dari IP dev server Expo, jadi tidak perlu
mengetik IP secara manual (lihat `lib/config.ts`). Bila layar beranda
menampilkan peringatan "Server tidak terjangkau", periksa langkah 1 dan
pastikan kedua perangkat satu Wi-Fi.

## Perintah pemeriksaan

| Perintah | Fungsi |
|---|---|
| `npm run typecheck` | Periksa tipe seluruh kode aplikasi |
| `npm test` | Uji parsing respons API dan pemetaan baris SQLite |
| `npx expo-doctor` | Periksa kesehatan konfigurasi proyek |

## Struktur

```
App.tsx                    navigasi (native stack) + tema global
constants/theme.ts         palet warna, jarak, radius, tipografi
constants/diseaseStyle.ts  ikon, warna, gradien per kelas penyakit
lib/config.ts              alamat backend (auto-deteksi IP) + prompt aktif
lib/api.ts                 panggilan POST /predict
lib/history.ts             SQLite lokal + penyimpanan foto permanen
lib/types.ts               bentuk data + parsing/pemetaan
components/ui.tsx          komponen tampilan bersama
screens/                   Beranda, Hasil, Riwayat
tests/                     uji logika murni (tanpa perangkat)
```

## Catatan

**Riwayat tersimpan lokal.** Tidak ada akun maupun basis data server: data hanya
ada di perangkat, sehingga hilang bila aplikasi dicopot. Ini batasan sistem yang
disengaja, bukan kekurangan implementasi.

**Info penyakit berasal dari backend** (`src/disease_info.py`), tidak disalin ke
sisi klien, supaya tidak ada dua sumber kebenaran yang bisa menyimpang.

**Hasil deteksi bukan keputusan akhir.** Akurasi tertinggi pada pengujian adalah
82,5% (interval kepercayaan 72,7–89,3%); teks penanganan masih perlu diverifikasi
ke sumber agronomi resmi sebelum dijadikan dasar penggunaan fungisida.
