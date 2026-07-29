"""
Uji coba inferensi satu gambar.
Jalankan: python test_single.py
          python test_single.py path/ke/gambar.jpg
"""
import sys
import time
from PIL import Image

from src.model.loader import load_model
from src.model.inference import predict

PROMPT = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Analyze this leaf image and identify the disease class.\n\n"
    "Available classes:\n"
    "1. Purple Blotch\n"
    "2. Botrytis Leaf Blight\n"
    "3. Downy Mildew\n"
    "4. Rust\n"
    "5. Healthy Leaf\n\n"
    "Respond with ONLY the class name, followed by a brief justification."
)


def make_dummy_image():
    """Buat gambar hijau sederhana sebagai placeholder jika tidak ada gambar asli."""
    img = Image.new("RGB", (224, 224), color=(34, 139, 34))
    print("[INFO] Tidak ada gambar disediakan — pakai gambar dummy (hijau polos).")
    print("[INFO] Untuk hasil nyata, jalankan: python test_single.py path/ke/gambar.jpg\n")
    return img


if __name__ == "__main__":
    # Muat gambar dari argumen atau pakai dummy
    if len(sys.argv) > 1:
        image = Image.open(sys.argv[1]).convert("RGB")
        print(f"[INFO] Gambar: {sys.argv[1]}\n")
    else:
        image = make_dummy_image()

    # Muat model
    model, processor = load_model()

    # Inferensi + ukur waktu
    print("Menjalankan inferensi...")
    t0 = time.time()
    output = predict(image, model, processor, PROMPT)
    elapsed = time.time() - t0

    print(f"\n{'='*50}")
    print(f"Output model:\n{output}")
    print(f"{'='*50}")
    print(f"Waktu inferensi: {elapsed:.1f} detik")
