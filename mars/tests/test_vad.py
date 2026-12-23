#!/usr/bin/env python3
"""VAD tests: pyannote VAD (bundled weights, offline) + silero VAD (needs network).

pyannote path is expected to PASS offline (weights bundled in whisperx/assets/).
silero path uses torch.hub online loading — expected to FAIL offline; failure is
recorded, not fatal (exit code reflects pyannote only).

Usage: WX_DEVICE=cuda python test_vad.py
"""
import os
import sys
import time

ASSETS = os.environ.get("WX_ASSETS", os.path.expanduser("~/whisperx-mars-work/assets"))
DEVICE = os.environ.get("WX_DEVICE", "cpu")
WAV = os.path.join(ASSETS, "jfk.wav")

def main():
    import torch
    import whisperx
    from whisperx.vads.pyannote import Pyannote

    audio = whisperx.load_audio(WAV)

    failed = []
    # --- pyannote VAD (bundled weights) ---
    t0 = time.time()
    vad = Pyannote(device=DEVICE, vad_onset=0.500, chunk_size=30)
    print(f"OK   Pyannote VAD init in {time.time()-t0:.1f}s")
    t0 = time.time()
    # mirror whisperx.asr.WhisperModel VAD flow: preprocess -> pipeline -> merge_chunks
    waveform = vad.preprocess_audio(audio)
    raw = vad({"waveform": waveform, "sample_rate": 16000})
    segments = Pyannote.merge_chunks(raw, chunk_size=30, onset=0.500, offset=0.363)
    # merge_chunks returns dicts: {"start", "end", "segments"}
    total_speech = sum(s["end"] - s["start"] for s in segments)
    print(f"OK   pyannote VAD: {len(segments)} segments, {total_speech:.2f}s speech in {time.time()-t0:.1f}s")
    checks = [("pyannote segments found", len(segments) > 0),
              ("speech coverage > 3s", total_speech > 3.0)]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
        if not ok:
            failed.append(name)

    # --- silero VAD (torch.hub, network) ---
    try:
        from whisperx.vads.silero import Silero
        t0 = time.time()
        silero = Silero(vad_onset=0.5, chunk_size=30)
        waveform2 = silero.preprocess_audio(audio)
        # Silero.__call__ returns SegmentX objects directly
        segs2 = silero({"waveform": waveform2, "sample_rate": 16000})
        total2 = sum(s.end - s.start for s in segs2)
        print(f"OK   silero VAD: {len(segs2)} segments, {total2:.2f}s speech ({time.time()-t0:.1f}s)")
        print("NOTE silero VAD works in this environment")
    except Exception as e:
        print(f"NOTE silero VAD unavailable (offline torch.hub): {type(e).__name__}: {str(e)[:200]}")

    print("RESULT:", "passed" if not failed else f"failed: {failed}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
