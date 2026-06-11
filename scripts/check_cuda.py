#!/usr/bin/env python3
import subprocess
import sys

print("=== NVIDIA driver ===")
try:
    subprocess.run(["nvidia-smi"], check=False)
except FileNotFoundError:
    print("nvidia-smi not found. Install NVIDIA driver first.")

print("\n=== PyTorch CUDA ===")
try:
    import torch
    print("torch:", torch.__version__)
    print("cuda available:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("cuda version:", torch.version.cuda)
        print("gpu:", torch.cuda.get_device_name(0))
except Exception as exc:
    print("torch CUDA check failed:", exc)
    sys.exit(1)
