"""
Backend HTTP tipis — jembatan antara app mobile (Flutter) dan LVLM.
Murni membungkus logika yang sudah ada (inference_api/parser/disease_info);
tidak ada logika deteksi baru di sini.

Jalankan: uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload
Docs otomatis: http://localhost:8000/docs
"""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi import FastAPI, UploadFile, HTTPException
from PIL import Image

from src.model.inference_api import predict
from src.prompts.templates import ALL_PROMPTS
from src.utils.parser import parse_output, extract_confidence
from src.disease_info import DISEASE_INFO
from src.preprocessing.image_processor import SUPPORTED_FORMATS

app = FastAPI(title="Shallot Disease API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
async def predict_endpoint(file: UploadFile, prompt: str = "enhanced"):
    if Path(file.filename).suffix.lower() not in SUPPORTED_FORMATS:
        raise HTTPException(400, f"Format tidak didukung. Gunakan: {sorted(SUPPORTED_FORMATS)}")
    if prompt not in ALL_PROMPTS:
        raise HTTPException(400, f"Prompt tidak dikenal. Pilihan: {list(ALL_PROMPTS)}")

    try:
        image = Image.open(io.BytesIO(await file.read())).convert("RGB")
    except Exception as e:
        raise HTTPException(400, f"Gagal membuka gambar: {e}")

    try:
        raw = predict(image, ALL_PROMPTS[prompt])
    except RuntimeError as e:
        raise HTTPException(500, str(e))  # OPENROUTER_API_KEY belum di-set
    except Exception as e:
        raise HTTPException(502, f"Gagal memanggil model: {e}")  # network/rate-limit

    label = parse_output(raw)
    return {
        "label": label,
        "confidence": extract_confidence(raw),
        "info": DISEASE_INFO.get(label, {}),
        "raw": raw,
    }
