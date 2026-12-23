#!/usr/bin/env python3
"""Transcription test: whisperx.load_model + model.transcribe on jfk.wav.

Device via $WX_DEVICE (cpu|cuda, default cpu). Model: tiny.en local dir in
$WX_ASSETS (faster-whisper format: model.bin/config.json/tokenizer.json/vocabulary.txt).
Expected text contains "fellow Americans" (JFK quote).

Usage: WX_DEVICE=cuda python test_transcribe.py
"""
import json
import os
import sys
import time

ASSETS = os.environ.get("WX_ASSETS", os.path.expanduser("~/whisperx-mars-work/assets"))
DEVICE = os.environ.get("WX_DEVICE", "cpu")
COMPUTE = os.environ.get("WX_COMPUTE", "")  # empty -> whisperx default (float16 cuda / float32 cpu)
WAV = os.path.join(ASSETS, "jfk.wav")
MODEL_DIR = os.path.join(ASSETS, "tiny.en")

def main():
    import whisperx

    if not os.path.isdir(MODEL_DIR):
        print(f"SKIP: model dir not found: {MODEL_DIR}")
        sys.exit(2)
    compute_type = COMPUTE or None
    # faster-whisper resolves an existing local directory path directly; a bare
    # "tiny.en" repo name would require an online snapshot download.
    kwargs = dict(device=DEVICE, download_root=ASSETS, local_files_only=True)
    if compute_type:
        kwargs["compute_type"] = compute_type
    t0 = time.time()
    model = whisperx.load_model(MODEL_DIR, **kwargs)
    t_load = time.time() - t0
    print(f"OK   load_model(tiny.en, device={DEVICE}, compute_type={compute_type or 'default'}) in {t_load:.1f}s")

    audio = whisperx.load_audio(WAV)
    t0 = time.time()
    result = model.transcribe(audio, batch_size=8, language="en")
    t_inf = time.time() - t0
    text = " ".join(seg["text"] for seg in result["segments"]).strip()
    print(f"OK   transcribe in {t_inf:.2f}s, {len(result['segments'])} segments")
    print(f"TEXT: {text}")

    checks = []
    checks.append(("non-empty text", len(text) > 20))
    checks.append(("contains 'fellow Americans'", "fellow Americans" in text))
    checks.append(("contains 'country'", "country" in text.lower()))
    seg = result["segments"][0]
    checks.append(("segment has start/end", "start" in seg and "end" in seg))
    # NOTE: word timestamps are produced by the align stage (whisperx.align),
    # not by transcribe() — covered by test_alignment.py.
    checks.append(("segment end > start", seg["end"] > seg["start"]))
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)

    out = {
        "device": DEVICE,
        "compute_type": compute_type or "default",
        "load_seconds": round(t_load, 2),
        "transcribe_seconds": round(t_inf, 2),
        "text": text,
        "segments": len(result["segments"]),
        "checks": {name: ok for name, ok in checks},
    }
    out_dir = os.environ.get("WX_RESULTS")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        name = f"transcribe_{DEVICE}_{(compute_type or 'default')}.json"
        with open(os.path.join(out_dir, name), "w") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
    print("RESULT:", "passed" if not failed else f"failed: {failed}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()