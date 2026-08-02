"""
Parser output teks model → label kelas baku.
"""
import re

# Kata kunci per kelas untuk fuzzy matching
CLASS_KEYWORDS = {
    "Purple Blotch":       ["purple blotch", "alternaria", "blotch", "purple"],
    "Botrytis Leaf Blight":["botrytis", "leaf blight", "blight", "squamosa"],
    "Downy Mildew":        ["downy mildew", "downy", "mildew", "peronospora"],
    "Rust":                ["rust", "puccinia", "pustule"],
    "Healthy Leaf":        ["healthy", "normal", "no disease", "no lesion", "no sign"],
}

VALID_CLASSES = list(CLASS_KEYWORDS.keys())


def _extract_class_field(text: str) -> str | None:
    """
    Ekstrak label dari baris jawaban eksplisit: 'CLASS:' (structured/enhanced)
    atau 'DIAGNOSIS:' (chain-of-thought). Ambil kemunculan TERAKHIR agar jawaban
    final menang atas kelas yang cuma disebut di teks reasoning.
    Contoh: 'CLASS: Rust' → 'Rust' ; '...DIAGNOSIS: Downy Mildew' → 'Downy Mildew'
    """
    matches = re.findall(r"(?:class|diagnosis)\s*:\s*(.+)", text, re.IGNORECASE)
    if not matches:
        return None
    candidate = matches[-1].strip().rstrip(".,;").strip()
    for label in VALID_CLASSES:
        if label.lower() in candidate.lower():
            return label
    return None


def parse_output(raw_text: str) -> str:
    """
    Ekstrak label kelas dari teks bebas model.

    Strategi (prioritas):
    1. Ekstrak dari field 'CLASS:' jika ada (output structured/enhanced)
    2. Exact match label dalam teks
    3. Keyword scan (fallback untuk output parafrase)
    Kembalikan "UNKNOWN" jika tidak ada yang cocok.
    """
    text = raw_text.lower().strip()

    # Prioritas 1: format structured (CLASS: ...)
    from_field = _extract_class_field(text)
    if from_field:
        return from_field

    # Prioritas 2: exact match label
    for label in VALID_CLASSES:
        if label.lower() in text:
            return label

    # Prioritas 3: keyword scan
    for label, keywords in CLASS_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return label

    return "UNKNOWN"


def extract_confidence(raw: str) -> str | None:
    """Ambil tingkat keyakinan dari output model bila ada (High/Medium/Low)."""
    m = re.search(r"confidence\s*:\s*(high|medium|low)", raw, re.IGNORECASE)
    return m.group(1).capitalize() if m else None


if __name__ == "__main__":
    # Self-check sederhana
    tests = [
        ("Purple Blotch\nThe leaf shows alternaria spots.", "Purple Blotch"),
        ("This appears to be Rust disease with pustules.", "Rust"),
        ("Healthy Leaf - no signs of disease.", "Healthy Leaf"),
        ("I cannot determine the disease.", "UNKNOWN"),
        # Format structured/enhanced
        ("CLASS: Rust\nCONFIDENCE: High\nKEY FEATURE: orange pustules", "Rust"),
        ("CLASS: Downy Mildew\nCONFIDENCE: Medium\nKEY FEATURE: gray fuzzy coating", "Downy Mildew"),
        ("CLASS: Healthy Leaf\nCONFIDENCE: High\nKEY FEATURE: uniform green", "Healthy Leaf"),
        # Format chain-of-thought: reasoning menyebut kelas lain, DIAGNOSIS harus menang
        ("Step 1 - The leaf shows small white spots, not purple blotches.\n"
         "Step 2 - Matches Botrytis.\nDIAGNOSIS: Botrytis Leaf Blight", "Botrytis Leaf Blight"),
        ("Step 1 - gray fuzzy coating, could resemble purple discoloration.\n"
         "DIAGNOSIS: Downy Mildew", "Downy Mildew"),
    ]
    all_pass = True
    for raw, expected in tests:
        result = parse_output(raw)
        status = "✓" if result == expected else "✗"
        if result != expected:
            all_pass = False
        print(f"{status}  '{raw[:40]}...' → {result} (expected: {expected})")

    assert extract_confidence("CLASS: Rust\nCONFIDENCE: High\nREASON: x") == "High"
    assert extract_confidence("no confidence field here") is None
    print("✓  extract_confidence")

    print("Semua test lulus!" if all_pass else "Ada test gagal.")
