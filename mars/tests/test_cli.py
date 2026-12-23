#!/usr/bin/env python3
"""CLI tests: whisperx --help / --version / end-to-end transcription.

Offline-safe invocation: local tiny.en model dir, local wav2vec2 align model dir,
bundled pyannote VAD. Diarization (--diarize) and --vad_method silero are NOT run
(need network / gated token); they are covered statically in the CLI report.

Usage: WX_DEVICE=cuda python test_cli.py
"""
import json
import os
import shutil
import subprocess
import sys
import time

ASSETS = os.environ.get("WX_ASSETS", os.path.expanduser("~/whisperx-mars-work/assets"))
DEVICE = os.environ.get("WX_DEVICE", "cpu")
WAV = os.path.join(ASSETS, "jfk.wav")
W2V_DIR = os.path.join(ASSETS, "wav2vec2-base-960h")
OUT = os.environ.get("WX_CLI_OUT", "/tmp/whisperx-cli-out")

# full argument list from whisperx/__main__.py (positional + options)
EXPECTED_ARGS = [
    "audio", "--model", "--model_cache_only", "--model_dir", "--device", "--device_index",
    "--batch_size", "--compute_type", "--output_dir", "--output_format", "--verbose",
    "--log-level", "--task", "--language", "--align_model", "--interpolate_method",
    "--no_align", "--return_char_alignments", "--vad_method", "--vad_onset", "--vad_offset",
    "--chunk_size", "--diarize", "--min_speakers", "--max_speakers", "--diarize_model",
    "--speaker_embeddings", "--temperature", "--best_of", "--beam_size", "--patience",
    "--length_penalty", "--suppress_tokens", "--suppress_numerals", "--initial_prompt",
    "--hotwords", "--condition_on_previous_text", "--fp16", "--temperature_increment_on_fallback",
    "--compression_ratio_threshold", "--logprob_threshold", "--no_speech_threshold",
    "--max_line_width", "--max_line_count", "--highlight_words", "--segment_resolution",
    "--threads", "--hf_token", "--print_progress", "--version", "--python-version",
]

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

# console script next to the running interpreter (venv/bin/whisperx)
WHISPERX_BIN = os.path.join(os.path.dirname(sys.executable), "whisperx")
if not os.path.exists(WHISPERX_BIN):
    WHISPERX_BIN = "whisperx"  # fall back to PATH

def main():
    failed = []
    # 1. --help: all args present
    r = run([WHISPERX_BIN, "--help"])
    help_ok = r.returncode == 0
    missing = [a for a in EXPECTED_ARGS if a not in r.stdout]
    print(("OK   " if help_ok and not missing else "FAIL ") +
          f"whisperx --help (rc={r.returncode}, missing={missing})")
    if not help_ok or missing:
        failed.append("help")
        print(r.stdout[-2000:], r.stderr[-2000:])

    # 2. --version / --python-version
    r = run([WHISPERX_BIN, "--version"])
    ver = r.stdout.strip() or r.stderr.strip()
    print(("OK   " if r.returncode == 0 else "FAIL ") + f"whisperx --version: {ver}")
    if r.returncode != 0:
        failed.append("version")
    r = run([WHISPERX_BIN, "-P"])
    print(("OK   " if r.returncode == 0 else "FAIL ") + f"whisperx -P: {(r.stdout or r.stderr).strip()}")

    # 3. end-to-end with alignment (offline local models)
    if os.path.isdir(W2V_DIR):
        shutil.rmtree(OUT, ignore_errors=True)
        compute = "float16" if DEVICE == "cuda" else "float32"
        cmd = [WHISPERX_BIN, WAV,
               "--model", os.path.join(ASSETS, "tiny.en"),
               "--model_dir", ASSETS, "--model_cache_only", "True",
               "--device", DEVICE, "--compute_type", compute,
               "--output_dir", OUT, "--output_format", "all",
               "--align_model", W2V_DIR,
               "--language", "en", "--batch_size", "8", "--threads", "4"]
        t0 = time.time()
        r = run(cmd)
        dt = time.time() - t0
        ok = r.returncode == 0
        produced = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
        print(("OK   " if ok else "FAIL ") + f"e2e CLI with align ({dt:.1f}s): outputs={produced}")
        if not ok:
            failed.append("e2e-align")
            print(r.stdout[-3000:]); print(r.stderr[-3000:])
        else:
            expect_files = ["jfk.txt", "jfk.srt", "jfk.vtt", "jfk.tsv", "jfk.json"]
            miss = [f for f in expect_files if f not in produced]
            print(("OK   " if not miss else "FAIL ") + f"output files complete (missing={miss})")
            if miss:
                failed.append("outputs")
            # json structure check
            with open(os.path.join(OUT, "jfk.json")) as f:
                j = json.load(f)
            has_words = any("words" in s and s["words"] for s in j.get("segments", []))
            has_ts = all(("start" in w and "end" in w) for s in j.get("segments", []) for w in s.get("words", [])[:3])
            print(("OK   " if has_words else "FAIL ") + "json segments contain aligned words")
            print(("OK   " if has_ts else "FAIL ") + "json words have start/end")
            if not has_words:
                failed.append("json-words")
            if not has_ts:
                failed.append("json-ts")
            text = " ".join(s["text"] for s in j["segments"])
            print("CLI TEXT:", text.strip()[:200])
    else:
        print(f"SKIP e2e align: {W2V_DIR} missing")

    # 4. e2e --no_align
    shutil.rmtree(OUT + "-na", ignore_errors=True)
    cmd = [WHISPERX_BIN, WAV,
           "--model", os.path.join(ASSETS, "tiny.en"),
           "--model_dir", ASSETS, "--model_cache_only", "True",
           "--device", DEVICE, "--no_align",
           "--output_dir", OUT + "-na", "--output_format", "txt",
           "--language", "en", "--batch_size", "8"]
    t0 = time.time()
    r = run(cmd)
    ok = r.returncode == 0 and os.path.exists(os.path.join(OUT + "-na", "jfk.txt"))
    print(("OK   " if ok else "FAIL ") + f"e2e CLI --no_align ({time.time()-t0:.1f}s)")
    if not ok:
        failed.append("e2e-noalign")
        print(r.stdout[-2000:]); print(r.stderr[-2000:])

    out_dir = os.environ.get("WX_RESULTS")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, f"cli_{DEVICE}.json"), "w") as f:
            json.dump({"device": DEVICE, "failed": failed, "version": ver}, f, indent=2)
    print("RESULT:", "passed" if not failed else f"failed: {failed}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()