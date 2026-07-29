"""
Eksperimen zero-shot Qwen3-VL-8B (via OpenRouter) pada gambar asli.
Reuse penuh prompt/parser/metrik yang sudah ada — hanya model call yang remote.

Setup: salin .env.example → .env, isi OPENROUTER_API_KEY.
Jalankan:
    python run_openrouter.py                       # data/samples, semua prompt
    python run_openrouter.py data/samples           # sama
    # ganti model: set OPENROUTER_MODEL di .env (mis. qwen/qwen3-vl-8b-thinking)

Output:
    results/metrics/openrouter_predictions.csv   — prediksi + raw output tiap prompt
    results/metrics/openrouter_metrics.json      — accuracy/precision/recall/F1 per prompt
"""
import os
import sys
import csv
import json
import time
from pathlib import Path

from src.model.inference_api import predict, DEFAULT_MODEL
from src.preprocessing.image_processor import load_image, get_image_paths
from src.prompts.templates import ALL_PROMPTS
from src.utils.parser import parse_output
from src.evaluation.metrics import compute_metrics, print_report
from src.paths import SAMPLES_DIR, METRICS_DIR

# Mapping nama subfolder → label kelas baku (sama seperti test_prompts.py)
FOLDER_TO_CLASS = {
    "purple_blotch": "Purple Blotch",
    "botrytis":      "Botrytis Leaf Blight",
    "downy_mildew":  "Downy Mildew",
    "rust":          "Rust",
    "healthy":       "Healthy Leaf",
}

MODEL = os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)


def folder_ke_label(folder_name: str) -> str:
    return FOLDER_TO_CLASS.get(folder_name.lower(), folder_name)


def jalankan(folder: str) -> list[dict]:
    paths = get_image_paths(folder)
    if not paths:
        print(f"[ERROR] Tidak ada gambar di: {folder}")
        sys.exit(1)

    n_call = len(paths) * len(ALL_PROMPTS)
    print(f"[INFO] Model : {MODEL}")
    print(f"[INFO] {len(paths)} gambar × {len(ALL_PROMPTS)} prompt = {n_call} panggilan API\n")

    hasil = []
    for path in paths:
        image = load_image(str(path))
        true_label = folder_ke_label(path.parent.name)
        row = {"file": path.name, "true_label": true_label}

        for nama_prompt, prompt_text in ALL_PROMPTS.items():
            t0 = time.time()
            raw = predict(image, prompt_text, model=MODEL)
            elapsed = time.time() - t0
            prediksi = parse_output(raw)

            row[f"pred_{nama_prompt}"] = prediksi
            row[f"raw_{nama_prompt}"] = raw.replace("\n", " ")  # simpan penuh untuk bukti & re-parse
            row[f"time_{nama_prompt}"] = round(elapsed, 1)

            status = "OK " if prediksi == true_label else "X  "
            print(f"  {status}[{nama_prompt:10s}] {path.name:<25} -> {prediksi} ({elapsed:.1f}s)")

        hasil.append(row)
        print()

    return hasil


def simpan_csv(hasil: list[dict], output_path: str):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=hasil[0].keys())
        writer.writeheader()
        writer.writerows(hasil)
    print(f"[INFO] Prediksi disimpan: {output_path}")


def simpan_metrik(hasil: list[dict], output_path: str):
    """Hitung metrik per prompt, tampilkan, dan simpan ke JSON untuk skripsi."""
    metrics_all = {}
    for nama_prompt in ALL_PROMPTS:
        trues = [r["true_label"] for r in hasil]
        preds = [r[f"pred_{nama_prompt}"] for r in hasil]
        m = compute_metrics(trues, preds)
        print_report(m, f"{nama_prompt} — {MODEL}")
        metrics_all[nama_prompt] = m

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"model": MODEL, "n_samples": len(hasil), "per_prompt": metrics_all},
                  f, indent=2, ensure_ascii=False)
    print(f"\n[INFO] Metrik disimpan: {output_path}")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else str(SAMPLES_DIR)
    hasil = jalankan(folder)
    simpan_csv(hasil, METRICS_DIR / "openrouter_predictions.csv")
    simpan_metrik(hasil, METRICS_DIR / "openrouter_metrics.json")
