#!/usr/bin/env python3
"""Import test: whisperx top-level lazy API + all submodules.

Usage: python test_imports.py
"""
import sys
import traceback

MODULES = [
    "whisperx",
    "whisperx.asr",
    "whisperx.alignment",
    "whisperx.audio",
    "whisperx.conjunctions",
    "whisperx.diarize",
    "whisperx.log_utils",
    "whisperx.schema",
    "whisperx.SubtitlesProcessor",
    "whisperx.transcribe",
    "whisperx.utils",
    "whisperx.vads",
    "whisperx.vads.pyannote",
    "whisperx.vads.silero",
    "whisperx.vads.vad",
]

# top-level lazy API surface (whisperx/__init__.py)
TOP_LEVEL_API = [
    "load_align_model", "align", "load_model", "load_audio",
    "assign_word_speakers", "setup_logging", "get_logger",
]

def main():
    import importlib
    failed = []
    for name in MODULES:
        try:
            importlib.import_module(name)
            print(f"OK   import {name}")
        except Exception as e:
            failed.append(name)
            print(f"FAIL import {name}: {type(e).__name__}: {e}")
            traceback.print_exc()
    try:
        import whisperx
        for fn in TOP_LEVEL_API:
            assert callable(getattr(whisperx, fn, None)), f"whisperx.{fn} missing"
            print(f"OK   whisperx.{fn} callable")
    except Exception as e:
        failed.append("top-level-api")
        print(f"FAIL top-level API: {e}")
    print(f"RESULT: {len(MODULES) + 1 - len(failed)}/{len(MODULES) + 1} groups passed")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()