"""
Load dan validasi gambar sebelum dikirim ke model.
Qwen2-VL processor menangani resize/normalisasi, modul ini hanya pastikan
gambar bisa dibaca dan dalam format RGB.
"""
from pathlib import Path
from PIL import Image


SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_image(image_path: str) -> Image.Image:
    """
    Buka gambar dari path, konversi ke RGB.
    Raise ValueError jika format tidak didukung atau file rusak.
    """
    path = Path(image_path)

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(f"Format tidak didukung: {path.suffix}. Gunakan: {SUPPORTED_FORMATS}")

    try:
        image = Image.open(path).convert("RGB")
    except Exception as e:
        raise ValueError(f"Gagal membuka gambar '{image_path}': {e}")

    return image


def get_image_paths(folder: str) -> list[Path]:
    """
    Ambil semua path gambar dari sebuah folder (rekursif).
    Kembalikan list Path yang sudah diurutkan.
    """
    folder_path = Path(folder)
    paths = [
        p for p in folder_path.rglob("*")
        if p.suffix.lower() in SUPPORTED_FORMATS
    ]
    return sorted(paths)
