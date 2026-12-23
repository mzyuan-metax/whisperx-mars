#!/bin/bash
# patch_torch_inductor_hpcc.sh — idempotent venv-local fix for the platform torch build.
#
# Problem: torch 2.13.1+torch2.13.1.hpcc3.10.2.6 ships torch/_inductor/config.py
# WITHOUT a module-level `hpcc` export, while torch/_inductor/utils.py and ~10
# other torch._inductor modules do `from torch._inductor.config import hpcc` at
# import time. Any import that reaches torch._inductor (e.g. torchvision ->
# torch._dynamo -> torch._inductor) fails with:
#   ImportError: cannot import name 'hpcc' from 'torch._inductor.config'
# (config.py only pulls config_hpcc into globals inside a function.)
#
# Fix: append a module-level re-export of the hpcc class from config_hpcc.py
# (which defines `class hpcc:` and imports nothing -> no circular import).
#
# Usage: bash patch_torch_inductor_hpcc.sh [VENV_DIR]
# Default VENV_DIR: /home/test/venv-whisperx
set -eu
VENV="${1:-/home/test/venv-whisperx}"
PY="$VENV/bin/python"
# NOTE: derive the path via `import torch` only — importing torch._inductor.config
# itself fails until this patch is applied (that's the bug being fixed).
TORCH_DIR="$("$PY" -c 'import torch, os; print(os.path.dirname(torch.__file__))' 2>/dev/null)"
CFG="$TORCH_DIR/_inductor/config.py"
[ -f "$CFG" ] || { echo "ERROR: torch/_inductor/config.py not found under $TORCH_DIR" >&2; exit 1; }
if grep -q "Mars port fix: module-level hpcc export" "$CFG"; then
    echo "already patched: $CFG"
    exit 0
fi
cat >> "$CFG" <<'EOF'

# --- Mars port fix: module-level hpcc export (whisperx-mars) ---
# torch._inductor.utils and friends import `hpcc` from this module at load
# time; the platform build only pulls config_hpcc into globals inside a
# function. config_hpcc imports nothing, so this is cycle-free.
from torch._inductor.config_hpcc import hpcc  # noqa: E402,F401
EOF
echo "patched: $CFG"
"$PY" -c "from torch._inductor.config import hpcc; print('verify OK:', hpcc)"
