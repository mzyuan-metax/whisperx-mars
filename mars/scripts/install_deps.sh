#!/bin/bash
# install_deps.sh — offline dependency install for whisperX on the Mars HTHPCC target.
#
# Runs ON THE TARGET (air-gapped). Everything comes from local wheelhouses; no network.
#
# Usage:
#   bash install_deps.sh [VENV_DIR] [WHEELHOUSE_DIR] [WHISPERX_SRC_DIR]
# Defaults:
#   VENV_DIR        /home/test/venv-whisperx
#   WHEELHOUSE_DIR  ~/whisperx-mars-work/wheels
#   WHISPERX_SRC_DIR ~/whisperx-mars-work/whisperx-mars   (source tree with pyproject.toml)
#
# Order matters:
#   1) torch family from eco-wheels with --no-deps (NEVER upgrade the platform torch)
#   2) torch's own small deps from the wheelhouse
#   3) triton (Mars build) --no-deps
#   4) wheelhouse closure (resolver; all deps present locally)
#   5) pyannote-audio --no-deps (its torchaudio>=2.8/torchcodec>=0.7 pins exceed the
#      Mars platform builds 2.4.1/0.6.0; runtime verified working — see AGENTS.md)
#   6) whisperX itself --no-deps (deps already installed; avoids resolver re-checking
#      pyannote's pins)
set -eu

VENV="${1:-/home/test/venv-whisperx}"
WHEELHOUSE="${2:-$HOME/whisperx-mars-work/wheels}"
WX_SRC="${3:-$HOME/whisperx-mars-work/whisperx-mars}"
ECO="${ECO_WHEELS:-/home/test/vllm-build/eco-wheels}"
TORCH_WHL_DIR="${TORCH_WHL_DIR:-/home/test/torch-fix-wheels}"
PY312="${PY312:-/home/test/miniconda3/bin/python3.12}"
TRITON_WHL="${TRITON_WHL:-/home/test/triton-3.6.0+triton3.6.0.hpcc3.10.2.6-cp312-cp312-linux_x86_64.whl}"

PIP_OFFLINE="--no-index --find-links $WHEELHOUSE"

echo "[1/6] venv: $VENV"
[ -x "$VENV/bin/python" ] || "$PY312" -m venv "$VENV"
PIP="$VENV/bin/pip"
# NOTE: no pip upgrade here — the target is air-gapped; any index access would hang.

echo "[2/6] torch family (--no-deps from $ECO)"
for w in "$TORCH_WHL_DIR"/torch-2.13.1*.whl "$ECO"/torchaudio-2.4.1*.whl "$ECO"/torchvision-0.25.0*.whl "$ECO"/torchcodec-0.6.0*.whl; do
    [ -f "$w" ] || { echo "ERROR: missing torch-family wheel: $w" >&2; exit 1; }
done
"$PIP" install --no-index --no-deps \
    "$TORCH_WHL_DIR"/torch-2.13.1*.whl \
    "$ECO"/torchaudio-2.4.1*.whl \
    "$ECO"/torchvision-0.25.0*.whl \
    "$ECO"/torchcodec-0.6.0*.whl

echo "[2b/6] torch small deps (wheelhouse)"
"$PIP" install -q $PIP_OFFLINE \
    filelock typing-extensions sympy networkx jinja2 fsspec mpmath markupsafe \
    tqdm pyyaml numpy

echo "[3/6] triton (Mars build, --no-deps)"
[ -f "$TRITON_WHL" ] && "$PIP" install --no-index --no-deps "$TRITON_WHL" \
    || echo "  WARN: triton wheel not found at $TRITON_WHL (whisperX main path does not import triton)"

echo "[4/6] wheelhouse closure (all packages except pyannote-audio)"
ARGS=""
for w in "$WHEELHOUSE"/*.whl; do
    case "$(basename "$w")" in
        pyannote_audio*) ;;
        *) ARGS="$ARGS $w" ;;
    esac
done
# shellcheck disable=SC2086
"$PIP" install -q --no-index --find-links "$WHEELHOUSE" $ARGS

echo "[5/6] pyannote-audio (--no-deps; pins exceed Mars platform builds)"
"$PIP" install --no-index --no-deps "$WHEELHOUSE"/pyannote_audio-4.0.4*.whl

echo "[6/6] whisperX itself (--no-deps from $WX_SRC)"
# py3.12 venvs ship without setuptools; whisperX build needs it (offline, no build isolation)
"$PIP" install -q --no-index --no-deps "$WHEELHOUSE"/setuptools-*.whl "$WHEELHOUSE"/wheel-*.whl
"$PIP" install --no-index --no-deps --no-build-isolation "$WX_SRC"

echo "Done. Verify:"
echo "  $VENV/bin/python -c 'import whisperx, torch; print(whisperx.__name__, torch.__version__, torch.cuda.is_available())'"

echo "[extra] ffmpeg wrapper (target /usr/bin/ffmpeg needs miniconda xcb libs)"
mkdir -p "$HOME/whisperx-mars-work/bin"
cp "$(dirname "$0")/ffmpeg-wrapper.sh" "$HOME/whisperx-mars-work/bin/ffmpeg"
chmod +x "$HOME/whisperx-mars-work/bin/ffmpeg"
cp "$(dirname "$0")/env_mars.sh" "$HOME/whisperx-mars-work/env.sh"
echo "  wrote $HOME/whisperx-mars-work/bin/ffmpeg and $HOME/whisperx-mars-work/env.sh"
