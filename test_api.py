"""
Self-check endpoint /predict tanpa memanggil OpenRouter sungguhan
(predict() di-monkeypatch) — tidak butuh API key, tidak ada biaya.
Jalankan: python test_api.py
"""
import io
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app.api import app
from src.model.inference_api import Hasil

client = TestClient(app)


def dummy_image_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), (200, 100, 0)).save(buf, format="JPEG")
    return buf.getvalue()


if __name__ == "__main__":
    assert client.get("/health").json() == {"status": "ok"}
    print("✓  /health")

    # enhanced_v2 (default sekarang) tidak punya field CONFIDENCE — diganti
    # SECOND_GUESS, jadi confidence yang diekstrak wajar bernilai None.
    hasil_palsu = Hasil(
        text="CLASS: Rust\nSECOND_GUESS: none\nKEY FEATURE: orange pustules",
        finish_reason="stop",
        provider="google",
    )
    with patch("app.api.predict", return_value=hasil_palsu):
        resp = client.post("/predict", files={"file": ("leaf.jpg", dummy_image_bytes(), "image/jpeg")})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["label"] == "Rust", body
    assert body["confidence"] is None, body
    assert "patogen" in body["info"], body
    print("✓  POST /predict (mocked) → Rust")

    resp = client.post("/predict", files={"file": ("leaf.txt", b"not an image", "text/plain")})
    assert resp.status_code == 400, resp.text
    print("✓  POST /predict format tidak didukung → 400")

    print("\nSemua test lulus!")
