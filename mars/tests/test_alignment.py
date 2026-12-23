#!/usr/bin/env python3
"""Alignment test: whisperx.load_align_model + align (word timestamps).

Two paths:
  1. HF local dir: load_align_model("en", device, model_name=<wav2vec2-base-960h dir>)
     (offline path; default "en" would use torchaudio pipeline which needs network)
  2. torchaudio pipeline path: only if network available (skipped offline).

Requires: tiny.en transcribe result (re-run here), wav2vec2 dir in $WX_ASSETS.
Usage: WX_DEVICE=cuda python test_alignment.py
"""
import os
import sys
import time

ASSETS = os.environ.get("WX_ASSETS", os.path.expanduser("~/whisperx-mars-work/assets"))
DEVICE = os.environ.get("WX_DEVICE", "cpu")
WAV = os.path.join(ASSETS, "jfk.wav")
W2V_DIR = os.path.join(ASSETS, "wav2vec2-base-960h")

def main():
    import whisperx

    if not os.path.isdir(W2V_DIR):
        print(f"SKIP: wav2vec2 dir not found: {W2V_DIR}")
        sys.exit(2)

    # transcribe first (needed as alignment input)
    model = whisperx.load_model(os.path.join(ASSETS, "tiny.en"), device=DEVICE,
                                download_root=ASSETS, local_files_only=True)
    audio = whisperx.load_audio(WAV)
    result = model.transcribe(audio, batch_size=8, language="en")
    del model

    t0 = time.time()
    align_model, align_metadata = whisperx.load_align_model(
        "en", DEVICE, model_name=W2V_DIR, model_cache_only=True,
    )
    print(f"OK   load_align_model(en, {DEVICE}, model_name={W2V_DIR}) in {time.time()-t0:.1f}s, "
          f"type={align_metadata['type']}, dict_size={len(align_metadata['dictionary'])}")

    t0 = time.time()
    aligned = whisperx.align(result["segments"], align_model, align_metadata, WAV, DEVICE,
                             return_char_alignments=False)
    print(f"OK   align in {time.time()-t0:.1f}s, {len(aligned['segments'])} aligned segments")

    words = aligned["segments"][0].get("words", [])
    checks = []
    checks.append(("words present", len(words) > 0))
    checks.append(("words have start/end/score", all(("start" in w and "end" in w and "score" in w) for w in words[:5])))
    checks.append(("timestamps monotonic", all(words[i]["end"] <= words[i+1]["start"] + 1e-6 for i in range(len(words)-1))))
    checks.append(("scores in [0,1]", all(0.0 <= w["score"] <= 1.0 for w in words)))
    aligned_text = " ".join(w["word"] for w in words)
    print("ALIGNED WORDS:", aligned_text[:200])
    failed = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("OK   " if ok else "FAIL ") + n)
    print("RESULT:", "passed" if not failed else f"failed: {failed}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()