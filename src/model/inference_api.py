"""
Inferensi zero-shot lewat OpenRouter (OpenAI-compatible API).
Default model: Qwen3-VL-8B-Instruct — dijalankan remote, bukan lokal,
sehingga tidak terbatas VRAM 4 GB. Tetap zero-shot (tanpa fine-tuning).

Setup: salin .env.example → .env, isi OPENROUTER_API_KEY.
"""
import os
import io
import time
import base64
from PIL import Image
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # muat OPENROUTER_API_KEY / OPENROUTER_MODEL dari file .env

DEFAULT_MODEL = "qwen/qwen3-vl-8b-instruct"

_client = None


def _get_client() -> OpenAI:
    """Buat client OpenRouter sekali (lazy singleton)."""
    global _client
    if _client is None:
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY belum di-set. "
                "PowerShell: $env:OPENROUTER_API_KEY = \"sk-or-...\""
            )
        _client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    return _client


def _to_data_url(image: Image.Image) -> str:
    """Encode PIL Image → data URL base64 JPEG untuk dikirim ke API."""
    buf = io.BytesIO()
    image.convert("RGB").save(buf, format="JPEG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"


def predict(
    image: Image.Image,
    prompt: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 256,
    retries: int = 2,
) -> str:
    """
    Inferensi satu gambar zero-shot via OpenRouter. Signature-nya sengaja
    beda dari inference.predict lokal (tak perlu model/processor).
    Kembalikan teks mentah output model (siap diproses parser.parse_output).

    ponytail: retry linear-backoff sederhana untuk error jaringan/rate-limit;
    ganti ke exponential + jitter kalau sering kena 429.
    """
    client = _get_client()
    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": _to_data_url(image)}},
        ],
    }]

    for attempt in range(retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0,  # deterministik — penting untuk reproducibility skripsi
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as e:
            if attempt == retries:
                raise
            wait = 2 * (attempt + 1)
            print(f"  [WARN] API error ({e}); retry {attempt+1}/{retries} dalam {wait}s")
            time.sleep(wait)


if __name__ == "__main__":
    # Self-check offline (tanpa jaringan): encoding gambar → data URL valid.
    img = Image.new("RGB", (32, 32), (34, 139, 34))
    url = _to_data_url(img)
    assert url.startswith("data:image/jpeg;base64,"), "prefix data URL salah"
    assert base64.b64decode(url.split(",", 1)[1]), "payload base64 tidak bisa didecode"
    print("Self-check _to_data_url lulus.")
