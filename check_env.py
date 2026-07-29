"""
Verifikasi environment sebelum mulai training/inference.
Jalankan: python check_env.py
"""
import sys

def check():
    print(f"Python : {sys.version}")

    # PyTorch & CUDA
    try:
        import torch
        cuda_ok = torch.cuda.is_available()
        print(f"PyTorch: {torch.__version__}")
        print(f"CUDA   : {'✓ tersedia' if cuda_ok else '✗ tidak tersedia (akan pakai CPU)'}")
        if cuda_ok:
            vram = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"GPU    : {torch.cuda.get_device_name(0)}  ({vram:.1f} GB VRAM)")
    except ImportError:
        print("PyTorch: ✗ belum terinstall — jalankan pip install dulu")
        return

    # Transformers
    try:
        import transformers
        print(f"Transformers: {transformers.__version__}")
    except ImportError:
        print("Transformers: ✗ belum terinstall")

    # bitsandbytes
    try:
        import bitsandbytes as bnb
        print(f"bitsandbytes: {bnb.__version__}")
    except ImportError:
        print("bitsandbytes: ✗ belum terinstall")

    # qwen-vl-utils
    try:
        import qwen_vl_utils  # noqa: F401
        print("qwen-vl-utils: ✓")
    except ImportError:
        print("qwen-vl-utils: ✗ belum terinstall")

    print("\nStatus RAM:")
    try:
        import psutil
        ram = psutil.virtual_memory()
        print(f"  Total: {ram.total/1e9:.1f} GB  |  Tersedia: {ram.available/1e9:.1f} GB")
    except ImportError:
        print("  (install psutil untuk info RAM: pip install psutil)")

if __name__ == "__main__":
    check()
