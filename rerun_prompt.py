"""
Re-run SATU prompt saja lalu merge ke hasil yang sudah ada — hemat biaya API.
Dipakai mis. setelah perbaikan parser: python rerun_prompt.py cot

Efek:
  - update kolom pred_<name>/raw_<name>/time_<name> di openrouter_predictions.csv
    (baris dicocokkan via nama file); kolom prompt lain tidak disentuh
  - hitung ulang openrouter_metrics.json untuk SEMUA prompt dari CSV hasil merge
"""
import os
import sys
import csv
import json
import time

from src.model.inference_api import predict, DEFAULT_MODEL
from src.preprocessing.image_processor import load_image, get_image_paths
from src.prompts.templates import ALL_PROMPTS
from src.utils.parser import parse_output
from src.evaluation.metrics import compute_metrics, print_report
from src.paths import SAMPLES_DIR, METRICS_DIR

MODEL = os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)
PRED_CSV = METRICS_DIR / "openrouter_predictions.csv"
METRICS_JSON = METRICS_DIR / "openrouter_metrics.json"


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "cot"
    if name not in ALL_PROMPTS:
        sys.exit(f"Prompt '{name}' tidak dikenal. Pilihan: {list(ALL_PROMPTS)}")
    if not PRED_CSV.exists():
        sys.exit(f"{PRED_CSV} belum ada. Jalankan run_openrouter.py dulu.")

    prompt_text = ALL_PROMPTS[name]
    rows = list(csv.DictReader(open(PRED_CSV, encoding="utf-8")))
    by_file = {r["file"]: r for r in rows}

    paths = get_image_paths(str(SAMPLES_DIR))
    print(f"[INFO] Re-run '{name}' pada {len(paths)} gambar via {MODEL}\n")

    for path in paths:
        row = by_file.get(path.name)
        if row is None:
            print(f"  [SKIP] {path.name} tidak ada di CSV")
            continue
        image = load_image(str(path))
        t0 = time.time()
        raw = predict(image, prompt_text, model=MODEL)
        dt = time.time() - t0
        pred = parse_output(raw)

        row[f"pred_{name}"] = pred
        row[f"raw_{name}"] = raw.replace("\n", " ")
        row[f"time_{name}"] = round(dt, 1)

        status = "OK " if pred == row["true_label"] else "X  "
        print(f"  {status}{path.name:<28} -> {pred} ({dt:.1f}s)")

    # Tulis ulang CSV (kolom prompt lain tetap seperti semula)
    with open(PRED_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n[INFO] CSV diperbarui: {PRED_CSV}")

    # Hitung ulang metrik semua prompt dari CSV hasil merge
    metrics_all = {}
    for p in ALL_PROMPTS:
        trues = [r["true_label"] for r in rows]
        preds = [r[f"pred_{p}"] for r in rows]
        m = compute_metrics(trues, preds)
        print_report(m, f"{p} — {MODEL}")
        metrics_all[p] = m

    with open(METRICS_JSON, "w", encoding="utf-8") as f:
        json.dump({"model": MODEL, "n_samples": len(rows), "per_prompt": metrics_all},
                  f, indent=2, ensure_ascii=False)
    print(f"\n[INFO] Metrik diperbarui: {METRICS_JSON}")


if __name__ == "__main__":
    main()
