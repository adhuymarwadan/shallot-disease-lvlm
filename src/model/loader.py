"""
Modul untuk memuat model Qwen2-VL dengan kuantisasi INT4.
"""
import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor, BitsAndBytesConfig

MODEL_ID = "Qwen/Qwen2-VL-2B-Instruct"


def load_model(model_id: str = MODEL_ID):
    """
    Muat model dan processor dengan kuantisasi INT4 (NF4 + double quant).
    Estimasi VRAM: ~1.5-2 GB — aman untuk GPU 4 GB.
    """
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
    )

    print(f"Memuat model: {model_id} ...")
    model = Qwen2VLForConditionalGeneration.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map="auto",  # ponytail: auto lebih aman dari "cuda" untuk VRAM 4GB
    )
    model.eval()

    processor = AutoProcessor.from_pretrained(model_id)
    print("Model siap.")
    return model, processor
