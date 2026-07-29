"""
Fine-tuning Qwen2-VL-7B dengan QLoRA untuk deteksi penyakit daun bawang merah.
Target: Kaggle Notebook, GPU T4 x2 (2x16GB), Internet ON

SETUP KAGGLE:
1. New Notebook → Settings → Accelerator: GPU T4 x2 → Internet: ON
2. Upload folder samples/ sebagai Kaggle Dataset (struktur: samples/purple_blotch/*, dst.)
3. Ganti DATA_DIR sesuai path dataset Anda
4. Run All
"""

# ── CELL 1: Install ──────────────────────────────────────────────────────────
# !pip install -q transformers>=4.40.0 bitsandbytes>=0.43.0 accelerate>=0.27.0 peft>=0.10.0 qwen-vl-utils

# ── CELL 2: Import & Config ───────────────────────────────────────────────────
import re, json, random, csv
from pathlib import Path
from collections import defaultdict

import torch
from PIL import Image
from transformers import (
    Qwen2VLForConditionalGeneration, AutoProcessor,
    BitsAndBytesConfig, get_cosine_schedule_with_warmup,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, PeftModel, TaskType
from qwen_vl_utils import process_vision_info

# ── Paths ─────────────────────────────────────────────────────────────────────
DATA_DIR    = "/kaggle/input/shallot-disease-samples/samples"  # ganti sesuai nama dataset Anda
OUTPUT_DIR  = "/kaggle/working"
ADAPTER_DIR = f"{OUTPUT_DIR}/lora_adapter"
Path(ADAPTER_DIR).mkdir(parents=True, exist_ok=True)

# ── Hyperparameter ────────────────────────────────────────────────────────────
EPOCHS           = 15
LR               = 2e-4
GRAD_ACCUM_STEPS = 4      # effective batch size = 4
LORA_RANK        = 16
LORA_ALPHA       = 32
VAL_RATIO        = 0.2
SEED             = 42

random.seed(SEED)
torch.manual_seed(SEED)

# ── Label mapping ─────────────────────────────────────────────────────────────
FOLDER_TO_CLASS = {
    "purple_blotch":  "Purple Blotch",
    "botrytis":       "Botrytis Leaf Blight",
    "downy_mildew":   "Downy Mildew",
    "rust":           "Rust",
    "healthy":        "Healthy Leaf",
}
VALID_CLASSES = list(FOLDER_TO_CLASS.values())
SUPPORTED_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# ── Prompt input ──────────────────────────────────────────────────────────────
PROMPT = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Classify this shallot leaf image using EXACTLY this format:\n\n"
    "CLASS: [one of: Purple Blotch | Botrytis Leaf Blight | Downy Mildew | Rust | Healthy Leaf]\n"
    "CONFIDENCE: [High | Medium | Low]\n"
    "REASON: [one sentence describing the key visual evidence]\n\n"
    "Disease reference:\n"
    "1. Purple Blotch - oval purple/brown spots with yellow halo at leaf edges\n"
    "2. Botrytis Leaf Blight - small white spots with brown edges, dead tissue\n"
    "3. Downy Mildew - gray/purple fuzzy coating on leaf surface, yellowing\n"
    "4. Rust - raised orange-red oval pustules, powdery appearance\n"
    "5. Healthy Leaf - uniform green color, no lesions"
)

# ── Target response per kelas (label untuk fine-tuning) ───────────────────────
CLASS_TARGETS = {
    "Purple Blotch":
        "CLASS: Purple Blotch\nCONFIDENCE: High\n"
        "REASON: Oval purple/brown spots with distinctive yellow halo visible at the leaf edges.",
    "Botrytis Leaf Blight":
        "CLASS: Botrytis Leaf Blight\nCONFIDENCE: High\n"
        "REASON: Small white spots (2-4mm) with tan/brown edges scattered across the leaf surface.",
    "Downy Mildew":
        "CLASS: Downy Mildew\nCONFIDENCE: High\n"
        "REASON: Diffuse gray/purple fuzzy coating on the leaf surface with indistinct lesion boundaries.",
    "Rust":
        "CLASS: Rust\nCONFIDENCE: High\n"
        "REASON: Raised orange-red oval pustules with powdery appearance distributed across the leaf.",
    "Healthy Leaf":
        "CLASS: Healthy Leaf\nCONFIDENCE: High\n"
        "REASON: Uniform bright green color with smooth surface and no visible spots or lesions.",
}


# ── CELL 3: Load & split dataset ──────────────────────────────────────────────
def load_dataset(data_dir):
    samples, counts = [], defaultdict(int)
    for path in sorted(Path(data_dir).rglob("*")):
        if path.suffix.lower() not in SUPPORTED_EXT:
            continue
        label = FOLDER_TO_CLASS.get(path.parent.name.lower())
        if label is None:
            continue
        try:
            img = Image.open(path).convert("RGB")
            samples.append((img, label, path.name))
            counts[label] += 1
        except Exception as e:
            print(f"[SKIP] {path.name}: {e}")

    print(f"\nDataset: {len(samples)} gambar")
    for label, n in counts.items():
        print(f"  {label}: {n}")
    return samples


def stratified_split(samples, val_ratio=0.2, seed=42):
    """Split per kelas agar setiap kelas terwakili di val."""
    by_class = defaultdict(list)
    for item in samples:
        by_class[item[1]].append(item)

    train, val = [], []
    for items in by_class.values():
        random.shuffle(items)
        n_val = max(1, int(len(items) * val_ratio))
        val.extend(items[:n_val])
        train.extend(items[n_val:])

    random.shuffle(train)
    print(f"Split → train: {len(train)}, val: {len(val)}")
    return train, val


all_data = load_dataset(DATA_DIR)
train_data, val_data = stratified_split(all_data, VAL_RATIO, SEED)


# ── CELL 4: Load model dengan QLoRA ──────────────────────────────────────────
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)

print("\nLoading Qwen2-VL-7B-Instruct ...")
model = Qwen2VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-VL-7B-Instruct",
    quantization_config=bnb_config,
    device_map="auto",
)
model.config.use_cache = False   # wajib saat training dengan gradient checkpointing
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-VL-7B-Instruct")
print(f"GPU: {torch.cuda.get_device_name(0)}  VRAM: {torch.cuda.get_device_properties(0).total_memory/1e9:.1f} GB")


# ── CELL 5: Pasang LoRA adapter ───────────────────────────────────────────────
model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

lora_cfg = LoraConfig(
    r=LORA_RANK,
    lora_alpha=LORA_ALPHA,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM,
)
model = get_peft_model(model, lora_cfg)
model.print_trainable_parameters()
# Contoh output: trainable params: 40M || all params: 7.6B || trainable%: 0.53%


# ── CELL 6: Fungsi training & evaluasi ───────────────────────────────────────
def prepare_inputs(img, label):
    """Buat input tensor + label mask untuk satu contoh training."""
    messages_full = [
        {"role": "user", "content": [
            {"type": "image", "image": img},
            {"type": "text", "text": PROMPT},
        ]},
        {"role": "assistant", "content": CLASS_TARGETS[label]},
    ]
    messages_prompt = messages_full[:1]

    full_text   = processor.apply_chat_template(messages_full,   tokenize=False, add_generation_prompt=False)
    prompt_text = processor.apply_chat_template(messages_prompt, tokenize=False, add_generation_prompt=True)

    image_inputs, _ = process_vision_info(messages_full)

    full_enc   = processor(text=[full_text],   images=image_inputs, return_tensors="pt").to(model.device)
    prompt_enc = processor(text=[prompt_text], images=image_inputs, return_tensors="pt").to(model.device)

    prompt_len = prompt_enc.input_ids.shape[1]

    # Mask prompt tokens: loss hanya dihitung pada bagian respons model
    labels = full_enc.input_ids.clone()
    labels[0, :prompt_len] = -100

    return full_enc, labels


CLASS_KEYWORDS = {
    "Purple Blotch":        ["purple blotch", "blotch", "purple"],
    "Botrytis Leaf Blight": ["botrytis", "leaf blight", "blight"],
    "Downy Mildew":         ["downy mildew", "downy", "mildew"],
    "Rust":                 ["rust", "puccinia", "pustule"],
    "Healthy Leaf":         ["healthy", "normal", "no disease", "no lesion"],
}

def parse_output(raw_text):
    text = raw_text.lower().strip()
    m = re.search(r"class\s*:\s*(.+)", text, re.IGNORECASE)
    if m:
        candidate = m.group(1).strip().rstrip(".,;")
        for label in VALID_CLASSES:
            if label.lower() in candidate.lower():
                return label
    for label in VALID_CLASSES:
        if label.lower() in text:
            return label
    for label, kws in CLASS_KEYWORDS.items():
        if any(kw in text for kw in kws):
            return label
    return "UNKNOWN"


def evaluate(dataset, tag="val"):
    model.eval()
    correct = 0
    per_class = defaultdict(lambda: {"correct": 0, "total": 0})
    rows = []

    with torch.no_grad():
        for img, true_label, fname in dataset:
            messages = [{"role": "user", "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": PROMPT},
            ]}]
            text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            image_inputs, _ = process_vision_info(messages)
            inputs = processor(text=[text], images=image_inputs, return_tensors="pt").to(model.device)

            out_ids = model.generate(**inputs, max_new_tokens=80)
            raw = processor.batch_decode(out_ids[:, inputs.input_ids.shape[1]:],
                                         skip_special_tokens=True)[0].strip()
            pred = parse_output(raw)

            ok = pred == true_label
            if ok:
                correct += 1
            per_class[true_label]["correct"] += int(ok)
            per_class[true_label]["total"] += 1
            rows.append({"file": fname, "true": true_label, "pred": pred, "raw": raw[:100]})

    acc = correct / len(dataset) if dataset else 0
    print(f"\n[{tag}] Accuracy: {acc*100:.1f}%  ({correct}/{len(dataset)})")
    for cls in VALID_CLASSES:
        r = per_class[cls]
        if r["total"]:
            print(f"  {cls:<26}: {r['correct']}/{r['total']} = {r['correct']/r['total']*100:.0f}%")
    torch.cuda.empty_cache()
    return acc, rows


# ── CELL 7: Training loop ─────────────────────────────────────────────────────
optimizer = torch.optim.AdamW(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LR, weight_decay=0.01,
)
total_steps = (len(train_data) // GRAD_ACCUM_STEPS) * EPOCHS
scheduler = get_cosine_schedule_with_warmup(
    optimizer,
    num_warmup_steps=max(1, total_steps // 10),
    num_training_steps=total_steps,
)

best_acc = 0.0
history  = []

print(f"\n{'='*60}")
print(f"Mulai fine-tuning: {len(train_data)} train | {len(val_data)} val")
print(f"Epochs: {EPOCHS} | LR: {LR} | LoRA rank: {LORA_RANK}")
print(f"{'='*60}")

for epoch in range(1, EPOCHS + 1):
    model.train()
    random.shuffle(train_data)
    epoch_loss = 0.0
    optimizer.zero_grad()

    for step, (img, label, _) in enumerate(train_data):
        try:
            full_enc, labels = prepare_inputs(img, label)
            loss = model(**full_enc, labels=labels).loss / GRAD_ACCUM_STEPS
            loss.backward()
            epoch_loss += loss.item() * GRAD_ACCUM_STEPS
        except Exception as e:
            print(f"  [SKIP step {step}] {e}")
            optimizer.zero_grad()
            torch.cuda.empty_cache()
            continue

        if (step + 1) % GRAD_ACCUM_STEPS == 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()

    avg_loss = epoch_loss / max(len(train_data), 1)
    print(f"\nEpoch {epoch:02d}/{EPOCHS}  loss: {avg_loss:.4f}")

    if epoch % 3 == 0 or epoch == EPOCHS:
        val_acc, _ = evaluate(val_data, tag=f"epoch-{epoch}")
        history.append({"epoch": epoch, "loss": round(avg_loss, 4), "val_acc": round(val_acc, 4)})

        if val_acc > best_acc:
            best_acc = val_acc
            model.save_pretrained(ADAPTER_DIR)
            processor.save_pretrained(ADAPTER_DIR)
            print(f"  ✓ Best model disimpan — val acc: {best_acc*100:.1f}%")

        torch.cuda.empty_cache()

print(f"\n{'='*60}")
print(f"Training selesai. Best val accuracy: {best_acc*100:.1f}%")
print(f"Adapter tersimpan: {ADAPTER_DIR}")
print(f"{'='*60}")


# ── CELL 8: Evaluasi final dengan best model ──────────────────────────────────
print("\nLoad best model untuk evaluasi final ...")
base = Qwen2VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-VL-7B-Instruct",
    quantization_config=bnb_config,
    device_map="auto",
)
best_model_eval = PeftModel.from_pretrained(base, ADAPTER_DIR)
best_model_eval.eval()

# Ganti model global untuk evaluate()
model = best_model_eval

print("\n=== HASIL AKHIR: FINETUNED vs ZERO-SHOT ===")
print(f"Zero-shot 7B (sebelum)  → 33.3%  (dari eksperimen sebelumnya)")
final_acc, final_rows = evaluate(val_data, tag="FINAL")

# Simpan CSV hasil evaluasi final
csv_path = f"{OUTPUT_DIR}/results_finetuned.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["file", "true", "pred", "raw"])
    writer.writeheader()
    writer.writerows(final_rows)

# Simpan summary JSON
summary = {
    "model":            "Qwen2-VL-7B-Instruct + QLoRA",
    "lora_rank":        LORA_RANK,
    "epochs":           EPOCHS,
    "train_samples":    len(train_data),
    "val_samples":      len(val_data),
    "best_val_accuracy": round(best_acc, 4),
    "final_val_accuracy": round(final_acc, 4),
    "training_history": history,
}
with open(f"{OUTPUT_DIR}/summary_finetuned.json", "w") as f:
    json.dump(summary, f, indent=2)

print(f"\nHasil tersimpan:")
print(f"  {csv_path}")
print(f"  {OUTPUT_DIR}/summary_finetuned.json")
print(json.dumps({k: v for k, v in summary.items() if k != "training_history"}, indent=2))
