#!/usr/bin/env python3
"""Environment probe for whisperX on Mars HTHPCC.

Prints versions and device availability of every component whisperX depends on.
Usage: python env_probe.py  (writes results/env_probe.json when WX_RESULTS set)
"""
import importlib
import json
import os
import platform
import sys

PACKAGES = [
    ("whisperx", "whisperx"),
    ("torch", "torch"),
    ("torchaudio", "torchaudio"),
    ("torchvision", "torchvision"),
    ("torchcodec", "torchcodec"),
    ("ctranslate2", "ctranslate2"),
    ("faster_whisper", "faster_whisper"),
    ("transformers", "transformers"),
    ("tokenizers", "tokenizers"),
    ("huggingface_hub", "huggingface_hub"),
    ("safetensors", "safetensors"),
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("nltk", "nltk"),
    ("omegaconf", "omegaconf"),
    ("pyannote.audio", "pyannote.audio"),
    ("pyannote.core", "pyannote.core"),
    ("onnxruntime", "onnxruntime"),
    ("av", "av"),
    ("lightning", "lightning"),
    ("torchmetrics", "torchmetrics"),
    ("torch_audiomentations", "torch_audiomentations"),
    ("asteroid_filterbanks", "asteroid_filterbanks"),
    ("einops", "einops"),
    ("rich", "rich"),
    ("soundfile", "soundfile"),
]

def probe():
    info = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "executable": sys.executable,
    }
    for mod, dist in PACKAGES:
        try:
            m = importlib.import_module(mod)
            ver = getattr(m, "__version__", None)
            if ver is None:
                try:
                    from importlib.metadata import version
                    ver = version(mod.split(".")[0])
                except Exception:
                    ver = "unknown"
            info[mod] = str(ver)
        except Exception as e:
            info[mod] = f"IMPORT-FAIL: {type(e).__name__}: {e}"
    try:
        import torch
        info["torch_cuda_available"] = torch.cuda.is_available()
        info["torch_cuda_device_count"] = torch.cuda.device_count()
        if torch.cuda.is_available():
            info["torch_cuda_device_name"] = torch.cuda.get_device_name(0)
            info["torch_cuda_version"] = torch.version.cuda
        info["torch_backends_cuda_built"] = torch.backends.cuda.is_built()
    except Exception as e:
        info["torch_cuda_available"] = f"ERROR: {e}"
    return info

def main():
    info = probe()
    print(json.dumps(info, indent=2))
    out_dir = os.environ.get("WX_RESULTS")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "env_probe.json"), "w") as f:
            json.dump(info, f, indent=2)
    fails = [k for k, v in info.items() if isinstance(v, str) and v.startswith("IMPORT-FAIL")]
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()