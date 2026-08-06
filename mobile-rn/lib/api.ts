import { backendBaseUrl, PROMPT } from './config';
import { parsePredictResult, type PredictResult } from './types';

/**
 * Panggil POST /predict pada backend. Pesan galat dari backend (field `detail`
 * milik HTTPException) diteruskan apa adanya supaya penyebabnya jelas —
 * misalnya "OPENROUTER_API_KEY belum di-set" tidak tersamar jadi pesan umum.
 */
export async function predictDisease(imageUri: string): Promise<PredictResult> {
  const form = new FormData();
  // React Native menerima objek {uri, name, type} sebagai bagian FormData.
  form.append('file', {
    uri: imageUri,
    name: namaBerkas(imageUri),
    type: 'image/jpeg',
  } as unknown as Blob);

  let response: Response;
  try {
    response = await fetch(`${backendBaseUrl}/predict?prompt=${PROMPT}`, {
      method: 'POST',
      body: form,
    });
  } catch {
    // fetch hanya melempar untuk kegagalan jaringan — biasanya backend mati
    // atau HP berbeda Wi-Fi dengan laptop. Sebutkan alamat yang dicoba supaya
    // mudah dicek.
    throw new Error(
      `Tidak dapat menghubungi server di ${backendBaseUrl}. ` +
        'Pastikan backend berjalan dan HP berada di Wi-Fi yang sama dengan laptop.',
    );
  }

  if (!response.ok) {
    throw new Error(await pesanGalat(response));
  }
  return parsePredictResult(await response.json());
}

/** Cek cepat apakah backend hidup — dipakai layar beranda sebagai indikator. */
export async function cekKoneksi(): Promise<boolean> {
  try {
    const r = await fetch(`${backendBaseUrl}/health`);
    return r.ok;
  } catch {
    return false;
  }
}

function namaBerkas(uri: string): string {
  const nama = uri.split('/').pop() || 'daun.jpg';
  // Backend menolak ekstensi di luar daftar yang didukung, jadi pastikan ada.
  return /\.(jpe?g|png|bmp|webp)$/i.test(nama) ? nama : `${nama}.jpg`;
}

async function pesanGalat(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    return body.detail || `Server menolak permintaan (${response.status}).`;
  } catch {
    return `Server menolak permintaan (${response.status}).`;
  }
}
