#!/bin/bash
# run_all.sh — whisperX Mars validation suite (one-shot runner).
#
# Runs on the target (Mars) machine. Collects per-test logs + JSON under $WX_RESULTS.
# Environment:
#   WX_ASSETS   asset dir (tiny.en, jfk.wav, wav2vec2-base-960h)  [default ~/whisperx-mars-work/assets]
#   WX_RESULTS  result dir                                        [default ./whisperx-results]
#   WX_DEVICES  space-separated devices to test                   [default "cpu" + cuda if available]
#   WX_SKIP_CUDA=1 to force CPU-only
# Usage: bash run_all.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
export WX_ASSETS="${WX_ASSETS:-$HOME/whisperx-mars-work/assets}"
export WX_RESULTS="${WX_RESULTS:-$HERE/../reports/results}"
mkdir -p "$WX_RESULTS"
PY="${WX_PY:-python}"
LOG="$WX_RESULTS/run_all.log"
: > "$LOG"

pass=0; fail=0; skip=0
run_test() {
    local name="$1"; shift
    echo "=== RUN $name: $*" | tee -a "$LOG"
    "$@" >> "$LOG" 2>&1
    local rc=$?
    if [ $rc -eq 0 ]; then pass=$((pass+1)); echo "=== PASS $name" | tee -a "$LOG";
    elif [ $rc -eq 2 ]; then skip=$((skip+1)); echo "=== SKIP $name" | tee -a "$LOG";
    else fail=$((fail+1)); echo "=== FAIL $name (rc=$rc)" | tee -a "$LOG"; fi
}

run_test env_probe "$PY" "$HERE/env_probe.py"
run_test imports "$PY" "$HERE/test_imports.py"
run_test audio "$PY" "$HERE/test_audio.py"
run_test upstream_pytest "$PY" -m pytest "$HERE/../../tests/test_word_timestamp_interpolation.py" -q
run_test vad "$PY" "$HERE/test_vad.py"

DEVICES="${WX_DEVICES:-cpu}"
if [ "${WX_SKIP_CUDA:-0}" != "1" ] && "$PY" -c "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)" 2>/dev/null; then
    DEVICES="$DEVICES cuda"
fi
for d in $DEVICES; do
    export WX_DEVICE="$d"
    run_test "transcribe_$d" "$PY" "$HERE/test_transcribe.py"
    run_test "alignment_$d" "$PY" "$HERE/test_alignment.py"
    run_test "cli_$d" "$PY" "$HERE/test_cli.py"
done

echo "=== SUMMARY pass=$pass fail=$fail skip=$skip (log: $LOG)" | tee -a "$LOG"
[ $fail -eq 0 ]