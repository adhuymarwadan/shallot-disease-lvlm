"""
Demo Streamlit — identifikasi penyakit daun bawang merah (zero-shot LVLM).
Model dipanggil via OpenRouter (Qwen3-VL-8B). Butuh OPENROUTER_API_KEY di .env.

Jalankan: streamlit run app/streamlit_app.py
"""
import re
import sys
from pathlib import Path

# Root proyek harus di sys.path supaya `import src...` jalan saat streamlit
# menjalankan file ini dari folder app/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from PIL import Image

from src.model.inference_api import predict, DEFAULT_MODEL
from src.prompts.templates import ALL_PROMPTS
from src.utils.parser import parse_output
from src.disease_info import DISEASE_INFO

st.set_page_config(
    page_title="Identifikasi Penyakit Daun Bawang Merah",
    page_icon="🧅",
    layout="wide",
)

# Ikon + status warna per kelas (Healthy hijau, penyakit merah)
CLASS_STYLE = {
    "Purple Blotch":        ("🟣", "error"),
    "Botrytis Leaf Blight": ("⚪", "error"),
    "Downy Mildew":         ("🌫️", "error"),
    "Rust":                 ("🟠", "error"),
    "Healthy Leaf":         ("✅", "success"),
}


def extract_confidence(raw: str) -> str | None:
    """Ambil tingkat keyakinan dari output model bila ada (High/Medium/Low)."""
    m = re.search(r"confidence\s*:\s*(high|medium|low)", raw, re.IGNORECASE)
    return m.group(1).capitalize() if m else None


def render_result(pred: str, raw: str):
    """Tampilkan badge kelas, confidence, dan info penyakit."""
    emoji, status = CLASS_STYLE.get(pred, ("❓", "warning"))
    getattr(st, status)(f"### {emoji}  {pred}")

    conf = extract_confidence(raw)
    if conf:
        st.metric("Keyakinan model", conf)

    info = DISEASE_INFO.get(pred)
    if info:
        with st.container(border=True):
            st.subheader("Informasi Penyakit")
            st.markdown(f"**Patogen:** {info['patogen']}")
            st.markdown(f"**Penyebab:** {info['penyebab']}")
            st.markdown(f"**Gejala:** {info['gejala']}")
            st.markdown(f"**Penanganan:** {info['penanganan']}")
            st.caption("Info penyakit bersifat referensi umum — verifikasi dengan penyuluh/sumber agronomi resmi.")

    with st.expander("Output mentah model"):
        st.text(raw)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Pengaturan")
    prompt_name = st.selectbox(
        "Strategi prompt", list(ALL_PROMPTS.keys()),
        index=list(ALL_PROMPTS).index("enhanced"),  # default: prompt terbaik
        help="'enhanced' memberi akurasi tertinggi pada eksperimen (72,9%).",
    )
    st.divider()
    st.subheader("Kelas yang dikenali")
    for cls, (emoji, _) in CLASS_STYLE.items():
        st.markdown(f"{emoji} {cls}")
    st.divider()
    st.caption(f"Model: {DEFAULT_MODEL}")

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🧅 Identifikasi Penyakit Daun Bawang Merah")
st.caption("Deteksi zero-shot berbasis Large Vision-Language Model — unggah foto daun untuk diagnosis.")
st.divider()

# ── Konten utama ─────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Unggah gambar daun bawang merah",
    type=["jpg", "jpeg", "png", "bmp", "webp"],
)

if not uploaded:
    st.info("⬆️ Unggah satu gambar daun untuk memulai diagnosis.")
else:
    image = Image.open(uploaded).convert("RGB")
    col_img, col_res = st.columns(2, gap="large")

    with col_img:
        st.image(image, caption=uploaded.name, use_container_width=True)
        go = st.button("🔍 Identifikasi", type="primary", use_container_width=True)

    with col_res:
        if go:
            try:
                with st.spinner("Menganalisis gambar..."):
                    raw = predict(image, ALL_PROMPTS[prompt_name])
                pred = parse_output(raw)
                if pred == "UNKNOWN":
                    st.warning("Model tidak yakin atau hasil di luar 5 kelas.")
                    with st.expander("Output mentah model"):
                        st.text(raw)
                else:
                    render_result(pred, raw)
            except Exception as e:
                st.error(f"Gagal memanggil API: {e}\n\nPastikan OPENROUTER_API_KEY sudah di-set di .env.")
        else:
            st.info("Klik **Identifikasi** untuk menganalisis gambar.")
