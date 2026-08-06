import Constants from 'expo-constants';

/**
 * Alamat backend FastAPI (app/api.py).
 *
 * Saat dijalankan lewat Expo Go, alamat IP laptop diambil otomatis dari
 * hostUri milik dev server Expo — jadi tidak perlu mengetik IP secara manual
 * dan tidak perlu diubah setiap kali jaringan berganti. Syaratnya HP dan
 * laptop berada pada Wi-Fi yang sama.
 *
 * Alamat 10.0.2.2 milik emulator Android sengaja tidak dipakai lagi karena
 * pengujian kini dilakukan di perangkat fisik.
 */

/** Isi manual untuk build produksi (mis. 'https://api.contoh.com'). */
const OVERRIDE = '';

const PORT = 8000;

function alamatDevServer(): string | null {
  // hostUri berbentuk '192.168.1.5:8081' pada Expo Go.
  const hostUri = Constants.expoConfig?.hostUri;
  const host = hostUri?.split(':')[0];
  return host ? `http://${host}:${PORT}` : null;
}

export const backendBaseUrl =
  OVERRIDE || alamatDevServer() || `http://localhost:${PORT}`;

/**
 * Prompt default. enhanced_v2 adalah kombinasi tervalidasi bersama model
 * google/gemini-3.1-flash-lite (82,5% pada split test); jangan diubah tanpa
 * menjalankan ulang eksperimen.
 */
export const PROMPT = 'enhanced_v2';
