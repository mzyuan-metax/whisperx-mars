#!/usr/bin/env python3
"""Introspect whisperX public API surface (for mars/reports/api-coverage.md).

Outputs JSON: module -> public functions/classes (non-underscore, callable or class).
Usage: python list_api.py > api_surface.json
"""
import importlib
import inspect
import json

MODULES = [
    "whisperx",
    "whisperx.asr",
    "whisperx.alignment",
    "whisperx.audio",
    "whisperx.diarize",
    "whisperx.transcribe",
    "whisperx.utils",
    "whisperx.log_utils",
    "whisperx.SubtitlesProcessor",
    "whisperx.schema",
    "whisperx.conjunctions",
    "whisperx.vads",
    "whisperx.vads.vad",
    "whisperx.vads.pyannote",
    "whisperx.vads.silero",
]

def main():
    out = {}
    for name in MODULES:
        m = importlib.import_module(name)
        items = {}
        for attr in sorted(dir(m)):
            if attr.startswith("_"):
                continue
            obj = getattr(m, attr)
            if inspect.isfunction(obj) and obj.__module__ == name:
                try:
                    sig = str(inspect.signature(obj))
                except (ValueError, TypeError):
                    sig = "(...)"
                items[attr] = {"kind": "function", "sig": sig}
            elif inspect.isclass(obj) and obj.__module__ == name:
                items[attr] = {"kind": "class"}
        out[name] = items
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()