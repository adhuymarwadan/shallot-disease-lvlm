"""
Uji pipeline lengkap: preprocessing → inferensi → parsing output.
Jalankan: python test_pipeline.py
          python test_pipeline.py data/samples/
          python test_pipeline.py path/ke/gambar.jpg
"""
import sys
import time
from pathlib import Path
from PIL import Image

from src.model.loader import load_model
from src.model.inference import predict
from src.preprocessing.image_processor import load_image, get_image_paths
from src.prompts.templates import ZERO_SHOT_PROMPT
from src.utils.parser import parse_output


def buat_dummy_samples() -> list[tuple[Image.Image, str]]:
    """Buat gambar dummy per kelas untuk test pipeline tanpa gambar asli."""
    # Warna representatif tiap kelas (hanya untuk verifikasi pipeline)
    warna = {
        "Purple Blotch":        (128, 0, 128),
        "Botrytis Leaf Blight": (200, 200, 200),
        "Downy Mildew":         (169, 169, 169),
        "Rust":                 (205, 92, 10),
        "Healthy Leaf":         (34, 139, 34),
    }
    return [
        (Image.new("RGB", (224, 224), color=rgb), label)
        for label, rgb in warna.items()
    ]


def jalankan_test(samples: list[tuple[Image.Image, str]], model, processor):
    """Jalankan pipeline pada list (image, true_label) dan tampilkan hasil."""
    print(f"\n{'='*65}")
    print(f"{'Gambar':<30} {'Prediksi':<25} {'Waktu':>8}")
    print(f"{'-'*65}")

    for image, true_label in samples:
        t0 = time.time()
        raw_output = predict(image, model, processor, ZERO_SHOT_PROMPT)
        prediksi = parse_output(raw_output)
        elapsed = time.time() - t0

        nama = true_label if true_label else "?"
        print(f"{nama:<30} {prediksi:<25} {elapsed:>6.1f}s")
        print(f"  └─ Raw: {raw_output[:80]}{'...' if len(raw_output) > 80 else ''}")

    print(f"{'='*65}")


if __name__ == "__main__":
    model, processor = load_model()

    arg = sys.argv[1] if len(sys.argv) > 1 else None

    if arg is None:
        # Tidak ada argumen → pakai dummy untuk verifikasi pipeline
        print("[INFO] Tidak ada gambar disediakan — pakai gambar dummy per kelas.")
        print("[INFO] Untuk test nyata: python test_pipeline.py data/samples/\n")
        samples = buat_dummy_samples()

    elif Path(arg).is_dir():
        # Folder → scan semua gambar di dalamnya
        paths = get_image_paths(arg)
        if not paths:
            print(f"[ERROR] Tidak ada gambar di folder: {arg}")
            sys.exit(1)
        print(f"[INFO] Ditemukan {len(paths)} gambar di '{arg}'\n")
        # true_label diambil dari nama subfolder (misal: data/samples/rust/img.jpg → "rust")
        samples = [(load_image(str(p)), p.parent.name) for p in paths]

    else:
        # Single file
        image = load_image(arg)
        samples = [(image, Path(arg).stem)]

    jalankan_test(samples, model, processor)
