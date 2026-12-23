#!/bin/bash
# ffmpeg wrapper: the target's /usr/bin/ffmpeg links X11 xcb libs (libxcb-shm.so.0
# etc.) that only exist under miniconda; set that library path for the child only.
export LD_LIBRARY_PATH=/home/test/miniconda3/lib:${LD_LIBRARY_PATH:-}
exec /usr/bin/ffmpeg "$@"