"""
Visualisasi hasil evaluasi untuk Bab IV skripsi.
Baca openrouter_metrics.json → hasilkan PNG:
  - confusion matrix per prompt
  - bar chart perbandingan accuracy & macro-F1 antar prompt

Jalankan: python -m src.evaluation.visualizer
          python -m src.evaluation.visualizer results/metrics/openrouter_metrics.json
"""
import sys
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # tanpa GUI, langsung simpan file
import matplotlib.pyplot as plt
import seaborn as sns

from src.utils.parser import VALID_CLASSES
from src.paths import METRICS_DIR, FIGURES_DIR

SHORT = ["PB", "BLB", "DM", "Rust", "HL"]  # label ringkas sesuai urutan VALID_CLASSES


def plot_confusion(cm_dict: dict, title: str, out_path: Path):
    """Gambar confusion matrix (baris=aktual, kolom=prediksi) sebagai heatmap."""
    matrix = [[cm_dict.get(t, {}).get(p, 0) for p in VALID_CLASSES] for t in VALID_CLASSES]

    plt.figure(figsize=(6, 5))
    sns.heatmap(
        matrix, annot=True, fmt="d", cmap="Blues", cbar=False,
        xticklabels=SHORT, yticklabels=SHORT, square=True,
        linewidths=0.5, linecolor="lightgray",
    )
    plt.title(title)
    plt.xlabel("Prediksi")
    plt.ylabel("Aktual")
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"  tersimpan: {out_path}")


def plot_accuracy_comparison(per_prompt: dict, out_path: Path):
    """Bar chart accuracy & macro-F1 antar prompt."""
    names = list(per_prompt.keys())
    acc = [per_prompt[n]["accuracy"] * 100 for n in names]
    f1 = [per_prompt[n]["macro_f1"] * 100 for n in names]

    x = range(len(names))
    w = 0.38
    plt.figure(figsize=(7, 4.5))
    plt.bar([i - w/2 for i in x], acc, w, label="Accuracy", color="#4C72B0")
    plt.bar([i + w/2 for i in x], f1, w, label="Macro-F1", color="#DD8452")
    for i, (a, f) in enumerate(zip(acc, f1)):
        plt.text(i - w/2, a + 1, f"{a:.1f}", ha="center", fontsize=8)
        plt.text(i + w/2, f + 1, f"{f:.1f}", ha="center", fontsize=8)

    plt.xticks(list(x), names)
    plt.ylabel("Persen (%)")
    plt.ylim(0, 100)
    plt.title("Perbandingan Prompt — Qwen3-VL-8B (zero-shot)")
    plt.legend()
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"  tersimpan: {out_path}")


def main(metrics_json: str):
    data = json.loads(Path(metrics_json).read_text(encoding="utf-8"))
    per_prompt = data["per_prompt"]
    model = data.get("model", "")
    print(f"[INFO] Model: {model} | {len(per_prompt)} prompt\n")

    for name, m in per_prompt.items():
        acc = m["accuracy"] * 100
        plot_confusion(
            m["confusion_matrix"],
            f"Confusion Matrix — {name} (acc {acc:.1f}%)",
            FIGURES_DIR / f"cm_{name}.png",
        )
    plot_accuracy_comparison(per_prompt, FIGURES_DIR / "prompt_comparison.png")
    print(f"\n[INFO] Semua figur di: {FIGURES_DIR}")


if __name__ == "__main__":
    default_json = str(METRICS_DIR / "openrouter_metrics.json")
    main(sys.argv[1] if len(sys.argv) > 1 else default_json)
