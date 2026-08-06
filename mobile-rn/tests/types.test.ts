/**
 * Uji logika murni: parsing respons /predict dan pemetaan baris SQLite.
 * Bagian inilah yang paling mudah salah diam-diam bila kontrak backend
 * berubah, sehingga layak punya penjaga.
 *
 * Memakai test runner bawaan Node — tanpa Jest, tanpa perangkat.
 * Jalankan: npm test
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';

import {
  formatWaktu,
  parsePredictResult,
  recordFromPredict,
  rowToRecord,
  type ScanRow,
} from '../lib/types.ts';

test('parsePredictResult membaca respons /predict yang sebenarnya', () => {
  // Bentuk ini disalin dari respons live app/api.py yang sudah diverifikasi.
  const hasil = parsePredictResult({
    label: 'Rust',
    confidence: null,
    info: {
      patogen: 'Puccinia allii (jamur karat)',
      penyebab: 'Kelembapan tinggi, suhu sedang.',
      gejala: 'Pustul oranye-kemerahan.',
      penanganan: 'Buang daun terinfeksi.',
    },
    raw: 'CLASS: Rust\nSECOND_GUESS: none\nKEY FEATURE: orange pustules',
  });

  assert.equal(hasil.label, 'Rust');
  // enhanced_v2 tidak memakai field CONFIDENCE, jadi null adalah nilai wajar.
  assert.equal(hasil.confidence, null);
  assert.equal(hasil.info.patogen, 'Puccinia allii (jamur karat)');
  assert.match(hasil.raw, /CLASS: Rust/);
});

test('parsePredictResult menolak respons tanpa field wajib', () => {
  assert.throws(() => parsePredictResult({ confidence: 'High' }));
  assert.throws(() => parsePredictResult(null));
});

test('rowToRecord tidak kehilangan data pada perjalanan pulang-pergi', () => {
  const asli = recordFromPredict(
    {
      label: 'Healthy Leaf',
      confidence: null,
      info: { patogen: '—' },
      raw: 'CLASS: Healthy Leaf',
    },
    '/data/foto/123.jpg',
  );

  const baris: ScanRow = {
    id: 7,
    image_path: asli.imagePath,
    label: asli.label,
    confidence: asli.confidence,
    info_json: JSON.stringify(asli.info),
    raw: asli.raw,
    created_at: asli.createdAt,
  };
  const kembali = rowToRecord(baris);

  assert.equal(kembali.id, 7);
  assert.equal(kembali.imagePath, asli.imagePath);
  assert.equal(kembali.label, 'Healthy Leaf');
  assert.equal(kembali.confidence, null);
  assert.equal(kembali.info.patogen, '—');
  assert.equal(kembali.createdAt, asli.createdAt);
});

test('rowToRecord bertahan terhadap info_json yang rusak', () => {
  // Satu baris rusak tidak boleh menggagalkan seluruh layar riwayat.
  const kembali = rowToRecord({
    id: 1,
    image_path: '/x.jpg',
    label: 'Rust',
    confidence: null,
    info_json: '{bukan json',
    raw: 'CLASS: Rust',
    created_at: '2026-08-02T16:54:00.000Z',
  });
  assert.deepEqual(kembali.info, {});
});

test('formatWaktu mengubah ISO menjadi format yang terbaca', () => {
  assert.equal(formatWaktu('2026-08-02T16:54:00'), '02/08/2026 16:54');
  // Masukan tak terduga dikembalikan apa adanya, bukan "Invalid Date".
  assert.equal(formatWaktu('bukan tanggal'), 'bukan tanggal');
});
