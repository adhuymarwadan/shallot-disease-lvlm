"""
Eksperimen perbandingan 3 variasi prompt pada gambar asli.
Jalankan: python test_prompts.py data/samples/

Output: tabel perbandingan prediksi per prompt + simpan ke results/metrics/prompt_comparison.csv
"""
import sys
import csv
import time
from pathlib import Path

from src.model.loader import load_model
from src.model.inference import predict
from src.preprocessing.image_processor import load_image, get_image_paths
from src.prompts.templates import ALL_PROMPTS
from src.utils.parser import parse_output
from src.paths import SAMPLES_DIR, METRICS_DIR

# Mapping nama subfolder → label kelas baku
FOLDER_TO_CLASS = {
    "purple_blotch":  "Purple Blotch",
    "botrytis":       "Botrytis Leaf Blight",
    "downy_mildew":   "Downy Mildew",
    "rust":           "Rust",
    "healthy":        "Healthy Leaf",
}


def folder_ke_label(folder_name: str) -> str:
    """Konversi nama subfolder ke label kelas baku."""
    return FOLDER_TO_CLASS.get(folder_name.lower(), folder_name)


def jalankan_eksperimen(folder: str, model, processor) -> list[dict]:
    paths = get_image_paths(folder)
    if not paths:
        print(f"[ERROR] Tidak ada gambar di: {folder}")
        sys.exit(1)

    print(f"[INFO] {len(paths)} gambar × {len(ALL_PROMPTS)} prompt = {len(paths)*len(ALL_PROMPTS)} inferensi\n")

    hasil = []
    for path in paths:
        image = load_image(str(path))
        true_label = folder_ke_label(path.parent.name)
        row = {"file": path.name, "true_label": true_label}

        for nama_prompt, prompt_text in ALL_PROMPTS.items():
            t0 = time.time()
            raw = predict(image, model, processor, prompt_text)
            elapsed = time.time() - t0
            prediksi = parse_output(raw)

            row[f"pred_{nama_prompt}"] = prediksi
            row[f"raw_{nama_prompt}"] = raw.replace("\n", " ")[:120]
            row[f"time_{nama_prompt}"] = round(elapsed, 1)

            status = "✓" if prediksi == true_label else "✗"
            print(f"  {status} [{nama_prompt:10s}] {path.name:<25} → {prediksi} ({elapsed:.1f}s)")

        hasil.append(row)
        print()

    return hasil


def simpan_csv(hasil: list[dict], output_path: str):
    if not hasil:
        return
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=hasil[0].keys())
        writer.writeheader()
        writer.writerows(hasil)
    print(f"[INFO] Hasil disimpan: {output_path}")


def ringkasan(hasil: list[dict]):
    """Tampilkan akurasi per prompt."""
    print(f"\n{'='*50}")
    print("RINGKASAN AKURASI PER PROMPT")
    print(f"{'='*50}")
    for nama_prompt in ALL_PROMPTS:
        benar = sum(
            1 for r in hasil
            if r[f"pred_{nama_prompt}"] == r["true_label"]
        )
        total = len(hasil)
        print(f"  {nama_prompt:12s}: {benar}/{total}  ({benar/total*100:.0f}%)")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else str(SAMPLES_DIR)

    model, processor = load_model()
    hasil = jalankan_eksperimen(folder, model, processor)

    ringkasan(hasil)

    output_csv = METRICS_DIR / "prompt_comparison.csv"
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    simpan_csv(hasil, str(output_csv))
