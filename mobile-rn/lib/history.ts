import * as SQLite from 'expo-sqlite';
import { Directory, File, Paths } from 'expo-file-system';

import { rowToRecord, type ScanRecord, type ScanRow } from './types';

/**
 * Riwayat pemindaian tersimpan LOKAL di perangkat — tanpa akun, tanpa basis
 * data server. Konsekuensinya disebut sebagai batasan sistem: bila aplikasi
 * dicopot, riwayat ikut hilang.
 *
 * Skema tabelnya sengaja identik dengan versi Flutter (sqflite) supaya kedua
 * implementasi menyimpan hal yang sama.
 */

const DB_NAME = 'scan_history.db';
const FOTO_DIR = 'foto';

let dbPromise: Promise<SQLite.SQLiteDatabase> | null = null;

function db(): Promise<SQLite.SQLiteDatabase> {
  dbPromise ??= (async () => {
    const database = await SQLite.openDatabaseAsync(DB_NAME);
    await database.execAsync(`
      CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_path TEXT NOT NULL,
        label TEXT NOT NULL,
        confidence TEXT,
        info_json TEXT NOT NULL,
        raw TEXT NOT NULL,
        created_at TEXT NOT NULL
      );
    `);
    return database;
  })();
  return dbPromise;
}

/**
 * Salin foto ke direktori dokumen aplikasi.
 *
 * expo-image-picker menaruh hasilnya di direktori cache, yang boleh dihapus
 * sistem kapan saja saat penyimpanan menipis — riwayat akan kehilangan
 * gambarnya. Menyalin ke direktori dokumen membuatnya bertahan.
 */
export async function simpanFoto(uriAsal: string): Promise<string> {
  const dir = new Directory(Paths.document, FOTO_DIR);
  if (!dir.exists) dir.create({ intermediates: true });

  const ekstensi = uriAsal.split('.').pop()?.toLowerCase() ?? 'jpg';
  const tujuan = new File(dir, `${Date.now()}.${ekstensi}`);
  await new File(uriAsal).copy(tujuan);
  return tujuan.uri;
}

export async function insertScan(record: ScanRecord): Promise<number> {
  const hasil = await (await db()).runAsync(
    `INSERT INTO scans (image_path, label, confidence, info_json, raw, created_at)
     VALUES (?, ?, ?, ?, ?, ?)`,
    record.imagePath,
    record.label,
    record.confidence,
    JSON.stringify(record.info),
    record.raw,
    record.createdAt,
  );
  return hasil.lastInsertRowId;
}

export async function getAllScans(): Promise<ScanRecord[]> {
  const rows = await (await db()).getAllAsync<ScanRow>(
    'SELECT * FROM scans ORDER BY created_at DESC',
  );
  return rows.map(rowToRecord);
}

export async function deleteScan(id: number): Promise<void> {
  const record = await (await db()).getFirstAsync<ScanRow>(
    'SELECT * FROM scans WHERE id = ?',
    id,
  );
  await (await db()).runAsync('DELETE FROM scans WHERE id = ?', id);

  // Hapus juga fotonya supaya penyimpanan tidak terus membengkak oleh berkas
  // yang sudah tidak dirujuk baris mana pun.
  if (record) {
    try {
      const f = new File(record.image_path);
      if (f.exists) f.delete();
    } catch {
      // Gagal menghapus berkas bukan alasan menggagalkan penghapusan riwayat.
    }
  }
}

/** Jumlah pemindaian per kelas — dasar ringkasan pemantauan di layar riwayat. */
export async function getStats(): Promise<Record<string, number>> {
  const rows = await (await db()).getAllAsync<{ label: string; jumlah: number }>(
    'SELECT label, COUNT(*) AS jumlah FROM scans GROUP BY label',
  );
  return Object.fromEntries(rows.map((r) => [r.label, r.jumlah]));
}
