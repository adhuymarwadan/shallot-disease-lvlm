"""
Template prompt zero-shot untuk identifikasi penyakit daun bawang merah.
Empat variasi untuk eksperimen prompt engineering (Tahap 4).
"""

_CLASSES = (
    "1. Purple Blotch - oval purple/brown spots with yellow halo at leaf edges\n"
    "2. Botrytis Leaf Blight - small white spots with brown edges, dead tissue\n"
    "3. Downy Mildew - gray/purple fungal growth on leaf surface, yellowing\n"
    "4. Rust - orange-red oval pustules with powdery appearance\n"
    "5. Healthy Leaf - uniform green color, no lesions or abnormal discoloration"
)

# ── Prompt 1: Direct (baseline) ──────────────────────────────────────────────
# Instruksi singkat, langsung minta label + justifikasi.
PROMPT_DIRECT = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Analyze this shallot leaf image and identify the disease class.\n\n"
    "Available classes:\n"
    f"{_CLASSES}\n\n"
    "Respond with ONLY the class name from the list above, followed by a brief justification "
    "of the visual features that support your diagnosis."
)

# ── Prompt 2: Chain-of-Thought ───────────────────────────────────────────────
# Minta model deskripsikan visual dulu sebelum klasifikasi.
# Tujuan: mendorong reasoning lebih dalam sebelum memberi label.
PROMPT_COT = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n\n"
    "Analyze this shallot leaf image step by step:\n"
    "Step 1 - Describe the visual features you observe (color, texture, spots, patterns).\n"
    "Step 2 - Match those features to the disease classes below.\n"
    "Step 3 - State your final diagnosis.\n\n"
    "Available classes:\n"
    f"{_CLASSES}\n\n"
    "End your response with:\n"
    "DIAGNOSIS: [class name from the list above]"
)

# ── Prompt 3: Structured Output ──────────────────────────────────────────────
# Paksa format output yang ketat: label + confidence + alasan.
# Tujuan: memudahkan parsing dan mendapat estimasi keyakinan model.
PROMPT_STRUCTURED = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Classify this shallot leaf image using EXACTLY this format:\n\n"
    "CLASS: [one of: Purple Blotch | Botrytis Leaf Blight | Downy Mildew | Rust | Healthy Leaf]\n"
    "CONFIDENCE: [High | Medium | Low]\n"
    "REASON: [one sentence describing the key visual evidence]\n\n"
    "Disease reference:\n"
    f"{_CLASSES}"
)

# ── Prompt 4: Enhanced Visual Detail ────────────────────────────────────────
# Deskripsi visual sangat spesifik per kelas + peringatan "jangan keliru".
# Fokus pada kelas yang sering gagal: Rust dan Downy Mildew.
_CLASSES_DETAIL = """1. Purple Blotch (Alternaria porri)
   - Oval to elongated spots with PURPLE or dark brown CENTER
   - Distinctive YELLOW or water-soaked HALO surrounding each spot
   - Spots may merge into large lesions; edges are well-defined

2. Botrytis Leaf Blight (Botrytis squamosa)
   - Many SMALL (2-4 mm) WHITE to pale spots scattered across leaf
   - Each spot has a TAN or BROWN border, clearly defined edges
   - Dead/necrotic tissue at spot centers; no fuzzy growth

3. Downy Mildew (Peronospora destructor)
   - DIFFUSE yellowing or pale green patches — NOT discrete spots
   - GRAY to VIOLET FUZZY coating on the leaf surface (like dust or mold)
   - Affected area feels damp; lesion boundaries are indistinct/blurry
   - Do NOT confuse with: Purple Blotch (no fuzzy coating, has sharp oval spots)

4. Rust (Puccinia allii)
   - RAISED, ROUND to oval PUSTULES in ORANGE, brick-red, or rust-brown color
   - Pustules appear as small bumps on leaf; look powdery or dusty if rubbed
   - Scattered distribution across leaf; surrounding tissue may turn yellow
   - Do NOT confuse with: Purple Blotch (purple color, flat spots, yellow halo)
   - Do NOT confuse with: Botrytis (white spots, not orange bumps)

5. Healthy Leaf
   - Uniform BRIGHT GREEN color throughout
   - Smooth surface; no spots, bumps, discoloration, or lesions of any kind"""

PROMPT_ENHANCED = (
    "You are an expert plant pathologist specializing in shallot (Allium cepa) diseases.\n"
    "Carefully examine this shallot leaf image and identify the disease.\n\n"
    "DISEASE REFERENCE GUIDE:\n"
    f"{_CLASSES_DETAIL}\n\n"
    "Instructions:\n"
    "- Look for the MOST DISTINCTIVE visual feature in the image\n"
    "- Pay special attention to: spot COLOR, spot SHAPE, surface TEXTURE, and lesion EDGES\n"
    "- Use the 'Do NOT confuse with' warnings above to eliminate similar-looking classes\n\n"
    "Respond using EXACTLY this format:\n"
    "CLASS: [Purple Blotch | Botrytis Leaf Blight | Downy Mildew | Rust | Healthy Leaf]\n"
    "CONFIDENCE: [High | Medium | Low]\n"
    "KEY FEATURE: [the single most distinctive visual feature you observed]"
)

# Default yang dipakai oleh pipeline — structured terbukti terbaik dari eksperimen awal
ZERO_SHOT_PROMPT = PROMPT_STRUCTURED

# Daftar semua prompt untuk eksperimen perbandingan
ALL_PROMPTS = {
    "direct":     PROMPT_DIRECT,
    "cot":        PROMPT_COT,
    "structured": PROMPT_STRUCTURED,
    "enhanced":   PROMPT_ENHANCED,
}
