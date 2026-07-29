"""
Eksperimen Qwen2-VL-7B untuk deteksi penyakit daun bawang merah.
Jalankan di Kaggle Notebook (GPU T4 x2, 30 jam/minggu gratis).

SETUP KAGGLE:
1. Buat notebook baru di kaggle.com
2. Settings → Accelerator → GPU T4 x2
3. Upload folder data/samples/ sebagai Kaggle Dataset
4. Copy-paste isi file ini ke cells notebook
"""

# ─── CELL 1: Install dependencies ───────────────────────────────────────────
# !pip install -q transformers>=4.40.0 bitsandbytes>=0.43.0 accelerate>=0.27.0 qwen-vl-utils

# ─── CELL 2: Import & konfigurasi ────────────────────────────────────────────
import os, sys, time, csv, json
from pathlib import Path
from collections import defaultdict
import torch
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor, BitsAndBytesConfig
from qwen_vl_utils import process_vision_info

# Ganti path ini sesuai lokasi dataset Anda di Kaggle
# Contoh: /kaggle/input/shallot-disease-samples/samples/
DATA_DIR = "/kaggle/input/shallot-disease-samples/samples"
OUTPUT_DIR = "/kaggle/working/results"
Path(OUTPUT_DIR).mkdir(exist_ok=True)

FOLDER_TO_CLASS = {
    "purple_blotch":  "Purple Blotch",
    "botrytis":       "Botrytis Leaf Blight",
    "downy_mildew":   "Downy Mildew",
    "rust":           "Rust",
    "healthy":        "Healthy Leaf",
}
VALID_CLASSES = list(FOLDER_TO_CLASS.values())
SUPPORTED_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# ─── CELL 3: Load model 7B ───────────────────────────────────────────────────
def load_model(model_id="Qwen/Qwen2-VL-7B-Instruct"):
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
    )
    print(f"Loading {model_id} ...")
    model = Qwen2VLForConditionalGeneration.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map="auto",
    )
    model.eval()
    processor = AutoProcessor.from_pretrained(model_id)
    vram = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(f"Model ready. GPU: {torch.cuda.get_device_name(0)} ({vram:.1f} GB)")
    return model, processor

model, processor = load_model()


# ─── CELL 4: Prompt templates ────────────────────────────────────────────────
_CLASSES = (
    "1. Purple Blotch - oval purple/brown spots with yellow halo at leaf edges\n"
    "2. Botrytis Leaf Blight - small white spots with brown edges, dead tissue\n"
    "3. Downy Mildew - gray/purple fuzzy coating on leaf surface, yellowing\n"
    "4. Rust - raised orange-red oval pustules, powdery appearance\n"
    "5. Healthy Leaf - uniform green color, no lesions"
)

PROMPT_STRUCTURED = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Classify this shallot leaf image using EXACTLY this format:\n\n"
    "CLASS: [one of: Purple Blotch | Botrytis Leaf Blight | Downy Mildew | Rust | Healthy Leaf]\n"
    "CONFIDENCE: [High | Medium | Low]\n"
    "REASON: [one sentence describing the key visual evidence]\n\n"
    "Disease reference:\n"
    f"{_CLASSES}"
)

# Prompt khusus few-shot — lebih ringkas karena contoh visual sudah diberikan
PROMPT_FEWSHOT = (
    "You are an expert plant pathologist. Above are example images of each shallot disease.\n"
    "Classify the LAST image using EXACTLY this format:\n\n"
    "CLASS: [one of: Purple Blotch | Botrytis Leaf Blight | Downy Mildew | Rust | Healthy Leaf]\n"
    "CONFIDENCE: [High | Medium | Low]\n"
    "REASON: [one sentence describing the key visual evidence]"
)

ALL_PROMPTS = {
    "structured_7b": PROMPT_STRUCTURED,
    # few-shot dijalankan terpisah di cell 7
}


# ─── CELL 5: Inference functions ─────────────────────────────────────────────
def predict(image, model, processor, prompt, few_shot_examples=None):
    content = []
    if few_shot_examples:
        for ex_img, ex_label in few_shot_examples:
            content.append({"type": "image", "image": ex_img})
            content.append({"type": "text", "text": f"Example — {ex_label}"})
    content.append({"type": "image", "image": image})
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    image_inputs, video_inputs = process_vision_info(messages)

    inputs = processor(
        text=[text], images=image_inputs, videos=video_inputs,
        padding=True, return_tensors="pt",
    ).to(model.device)

    with torch.no_grad():
        output_ids = model.generate(**inputs, max_new_tokens=256)

    generated_ids = output_ids[:, inputs.input_ids.shape[1]:]
    result = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
    torch.cuda.empty_cache()
    return result.strip()


CLASS_KEYWORDS = {
    "Purple Blotch":        ["purple blotch", "alternaria", "blotch", "purple"],
    "Botrytis Leaf Blight": ["botrytis", "leaf blight", "blight", "squamosa"],
    "Downy Mildew":         ["downy mildew", "downy", "mildew", "peronospora"],
    "Rust":                 ["rust", "puccinia", "pustule"],
    "Healthy Leaf":         ["healthy", "normal", "no disease", "no lesion", "no sign"],
}

def parse_output(raw_text):
    import re
    text = raw_text.lower().strip()
    # Prioritas 1: CLASS: field
    match = re.search(r"class\s*:\s*(.+)", text, re.IGNORECASE)
    if match:
        candidate = match.group(1).strip().rstrip(".,;")
        for label in VALID_CLASSES:
            if label.lower() in candidate.lower():
                return label
    # Prioritas 2: exact match
    for label in VALID_CLASSES:
        if label.lower() in text:
            return label
    # Prioritas 3: keyword scan
    for label, keywords in CLASS_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return label
    return "UNKNOWN"


# ─── CELL 6: Load data & bangun few-shot reference set ───────────────────────
def get_image_paths(folder):
    return sorted(
        p for p in Path(folder).rglob("*")
        if p.suffix.lower() in SUPPORTED_EXT
    )

all_paths = get_image_paths(DATA_DIR)
print(f"Total gambar ditemukan: {len(all_paths)}")
for p in all_paths:
    print(f"  {p.parent.name}/{p.name}")

# Bangun few-shot examples: 1 gambar pertama per kelas sebagai referensi
# Sisanya untuk evaluasi
few_shot_ref = {}   # {label: PIL Image}
eval_samples = []   # [(PIL Image, true_label, filename)]

seen = defaultdict(int)
for path in all_paths:
    folder_name = path.parent.name
    label = FOLDER_TO_CLASS.get(folder_name.lower())
    if label is None:
        continue
    img = Image.open(path).convert("RGB")
    if seen[label] == 0:
        # Gambar pertama → jadi referensi few-shot
        few_shot_ref[label] = img
    else:
        # Gambar berikutnya → untuk evaluasi
        eval_samples.append((img, label, path.name))
    seen[label] += 1

few_shot_examples = [(img, label) for label, img in few_shot_ref.items()]

print(f"\nFew-shot reference: {len(few_shot_ref)} kelas")
print(f"Eval samples      : {len(eval_samples)} gambar")
for label, count in seen.items():
    print(f"  {label}: {count} total, 1 ref, {count-1} eval")


# ─── CELL 7: Jalankan eksperimen ─────────────────────────────────────────────
results = []

print("\n" + "="*70)
print(f"{'File':<28} {'True':<24} {'Pred':<24} {'T':>5}")
print("-"*70)

for img, true_label, fname in eval_samples:
    row = {"file": fname, "true_label": true_label}

    # Zero-shot structured (7B)
    t0 = time.time()
    raw_zs = predict(img, model, processor, PROMPT_STRUCTURED)
    t_zs = time.time() - t0
    pred_zs = parse_output(raw_zs)
    row["pred_zeroshot"] = pred_zs
    row["raw_zeroshot"]  = raw_zs.replace("\n", " ")[:120]
    row["time_zeroshot"] = round(t_zs, 1)

    # Few-shot structured (7B)
    t0 = time.time()
    raw_fs = predict(img, model, processor, PROMPT_FEWSHOT, few_shot_examples=few_shot_examples)
    t_fs = time.time() - t0
    pred_fs = parse_output(raw_fs)
    row["pred_fewshot"] = pred_fs
    row["raw_fewshot"]  = raw_fs.replace("\n", " ")[:120]
    row["time_fewshot"] = round(t_fs, 1)

    zs_ok = "✓" if pred_zs == true_label else "✗"
    fs_ok = "✓" if pred_fs == true_label else "✗"
    print(f"{fname:<28} {true_label:<24} {zs_ok}{pred_zs:<23} {t_zs:>4.1f}s")
    print(f"{'':>54} {fs_ok}{pred_fs:<23} {t_fs:>4.1f}s  ← few-shot")
    print()

    results.append(row)

print("="*70)


# ─── CELL 8: Hitung & tampilkan metrik ───────────────────────────────────────
def compute_metrics(trues, preds):
    n = len(trues)
    cm = defaultdict(lambda: defaultdict(int))
    for t, p in zip(trues, preds):
        cm[t][p] += 1

    correct = sum(t == p for t, p in zip(trues, preds))
    accuracy = correct / n if n else 0

    per_class = {}
    for cls in VALID_CLASSES:
        tp = cm[cls][cls]
        fp = sum(cm[o][cls] for o in VALID_CLASSES if o != cls)
        fn = sum(cm[cls][o] for o in VALID_CLASSES if o != cls)
        p_ = tp / (tp + fp) if (tp + fp) else 0
        r_ = tp / (tp + fn) if (tp + fn) else 0
        f1 = 2*p_*r_ / (p_+r_) if (p_+r_) else 0
        per_class[cls] = {"P": p_, "R": r_, "F1": f1, "N": tp+fn}

    macro_f1 = sum(v["F1"] for v in per_class.values()) / len(VALID_CLASSES)
    return accuracy, macro_f1, per_class, dict(cm)

def print_metrics(label, trues, preds):
    acc, mf1, pc, _ = compute_metrics(trues, preds)
    print(f"\n{'='*55}")
    print(f"  {label}")
    print(f"  Accuracy: {acc*100:.1f}%   Macro-F1: {mf1*100:.1f}%")
    print(f"{'─'*55}")
    print(f"  {'Kelas':<26} {'P':>6} {'R':>6} {'F1':>6} {'N':>4}")
    for cls, v in pc.items():
        print(f"  {cls:<26} {v['P']*100:>5.1f}% {v['R']*100:>5.1f}% {v['F1']*100:>5.1f}% {v['N']:>4}")
    print(f"{'='*55}")

trues = [r["true_label"]    for r in results]
preds_zs = [r["pred_zeroshot"] for r in results]
preds_fs = [r["pred_fewshot"]  for r in results]

print_metrics("Zero-Shot 7B (structured prompt)", trues, preds_zs)
print_metrics("Few-Shot  7B (1 contoh per kelas)", trues, preds_fs)


# ─── CELL 9: Simpan hasil ke CSV ─────────────────────────────────────────────
csv_path = f"{OUTPUT_DIR}/results_7b.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
print(f"\nHasil disimpan: {csv_path}")

# Summary JSON untuk dokumentasi skripsi
acc_zs, mf1_zs, pc_zs, _ = compute_metrics(trues, preds_zs)
acc_fs, mf1_fs, pc_fs, _ = compute_metrics(trues, preds_fs)

summary = {
    "model": "Qwen2-VL-7B-Instruct (INT4)",
    "n_eval": len(results),
    "zero_shot": {"accuracy": round(acc_zs,4), "macro_f1": round(mf1_zs,4)},
    "few_shot":  {"accuracy": round(acc_fs,4), "macro_f1": round(mf1_fs,4)},
}
with open(f"{OUTPUT_DIR}/summary_7b.json", "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))
