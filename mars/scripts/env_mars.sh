#!/bin/bash
# env_mars.sh — source this before any whisperX run on the Mars HTHPCC target.
#
# Mirrors the HPCC block of the target's ~/.bashrc (which non-interactive ssh
# shells do not source) and adds htgpu_llvm/lib so mars extension wheels whose
# RUNPATH points at build-machine paths can resolve libhtomp.so & friends.
#
# Usage:  source ~/whisperx-mars-work/env.sh
export HPCC_PATH=/opt/hpcc
export CUDA_PATH=/opt/hpcc/tools/cu-bridge
export PATH=$PATH:${HPCC_PATH}/bin:${HPCC_PATH}/htgpu_llvm/bin:${CUDA_PATH}/bin:${HPCC_PATH}/tools/cu-bridge/tools
export LD_LIBRARY_PATH=${HPCC_PATH}/lib:${HPCC_PATH}/htgpu_llvm/lib:${LD_LIBRARY_PATH:-}
# Prepend the whisperX bin dir: it holds an `ffmpeg` wrapper because the target's
# /usr/bin/ffmpeg needs X11 xcb libs (libxcb-shm.so.0 ...) shipped with miniconda;
# the wrapper sets that library path locally instead of polluting the environment.
export PATH="$HOME/whisperx-mars-work/bin:${PATH}"