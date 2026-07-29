"""
Modul inferensi zero-shot dan few-shot untuk Qwen2-VL.
"""
import torch
from PIL import Image
from qwen_vl_utils import process_vision_info


def predict(
    image: Image.Image,
    model,
    processor,
    prompt: str,
    few_shot_examples: list[tuple[Image.Image, str]] | None = None,
) -> str:
    """
    Inferensi satu gambar. Jika few_shot_examples diberikan,
    contoh gambar+label disertakan sebelum query (few-shot).

    Args:
        image              : PIL Image query
        model / processor  : dari loader.load_model()
        prompt             : teks instruksi klasifikasi
        few_shot_examples  : list of (PIL Image, label string) sebagai contoh
    Returns:
        Teks mentah output model
    """
    content = []

    if few_shot_examples:
        for ex_img, ex_label in few_shot_examples:
            content.append({"type": "image", "image": ex_img})
            content.append({"type": "text", "text": f"Example: {ex_label}"})

    content.append({"type": "image", "image": image})
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]

    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    image_inputs, video_inputs = process_vision_info(messages)

    inputs = processor(
        text=[text],
        images=image_inputs,
        videos=video_inputs,
        padding=True,
        return_tensors="pt",
    ).to(model.device)

    with torch.no_grad():
        output_ids = model.generate(**inputs, max_new_tokens=256)

    generated_ids = output_ids[:, inputs.input_ids.shape[1]:]
    result = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

    torch.cuda.empty_cache()
    return result.strip()
