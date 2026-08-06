/**
 * Bentuk data lintas layar. Port dari models.dart versi Flutter.
 *
 * Info penyakit sengaja TIDAK disalin ke sini: backend sudah mengirimkannya
 * pada field `info` (berasal dari src/disease_info.py), jadi menyimpannya lagi
 * di sisi klien hanya menciptakan sumber kebenaran kedua yang bisa menyimpang.
 */

/** Isi field `info` pada respons /predict. Semua opsional — kelas sehat mengisi '—'. */
export type DiseaseInfo = {
  patogen?: string;
  penyebab?: string;
  gejala?: string;
  penanganan?: string;
};

/** Respons mentah POST /predict (lihat app/api.py). */
export type PredictResult = {
  label: string;
  /** Hanya terisi pada prompt lama; enhanced_v2 memakai SECOND_GUESS, jadi null. */
  confidence: string | null;
  info: DiseaseInfo;
  raw: string;
};

/** Satu baris riwayat pemindaian di SQLite lokal. */
export type ScanRecord = {
  id?: number;
  imagePath: string;
  label: string;
  confidence: string | null;
  info: DiseaseInfo;
  raw: string;
  /** ISO 8601, dibuat saat pemindaian disimpan. */
  createdAt: string;
};

/** Bentuk baris apa adanya di tabel `scans`. */
export type ScanRow = {
  id: number;
  image_path: string;
  label: string;
  confidence: string | null;
  info_json: string;
  raw: string;
  created_at: string;
};

export function parsePredictResult(json: unknown): PredictResult {
  const o = json as Record<string, unknown>;
  if (typeof o?.label !== 'string' || typeof o?.raw !== 'string') {
    throw new Error('Respons server tidak sesuai format yang diharapkan.');
  }
  return {
    label: o.label,
    confidence: typeof o.confidence === 'string' ? o.confidence : null,
    info: (o.info ?? {}) as DiseaseInfo,
    raw: o.raw,
  };
}

export function recordFromPredict(result: PredictResult, imagePath: string): ScanRecord {
  return {
    imagePath,
    label: result.label,
    confidence: result.confidence,
    info: result.info,
    raw: result.raw,
    createdAt: new Date().toISOString(),
  };
}

export function rowToRecord(row: ScanRow): ScanRecord {
  return {
    id: row.id,
    imagePath: row.image_path,
    label: row.label,
    confidence: row.confidence,
    // info_json ditulis sendiri oleh aplikasi ini, tetapi baris lama dari versi
    // sebelumnya bisa saja tidak valid — jangan sampai satu baris rusak
    // membuat seluruh layar riwayat gagal dimuat.
    info: safeParseInfo(row.info_json),
    raw: row.raw,
    createdAt: row.created_at,
  };
}

function safeParseInfo(json: string): DiseaseInfo {
  try {
    return JSON.parse(json) as DiseaseInfo;
  } catch {
    return {};
  }
}

/** Tanggal ISO -> "02/08/2026 16:54" untuk ditampilkan di riwayat. */
export function formatWaktu(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const p = (n: number) => String(n).padStart(2, '0');
  return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}`;
}
