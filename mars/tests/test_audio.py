#!/usr/bin/env python3
"""Audio loading tests: whisperx.load_audio (ffmpeg subprocess) + log_mel_spectrogram.

Requires: ffmpeg CLI on PATH, jfk.wav in $WX_ASSETS (default ~/whisperx-mars-work/assets).
Usage: python test_audio.py
"""
import os
import sys

ASSETS = os.environ.get("WX_ASSETS", os.path.expanduser("~/whisperx-mars-work/assets"))
WAV = os.path.join(ASSETS, "jfk.wav")

def main():
    import numpy as np
    import whisperx
    from whisperx.audio import (
        SAMPLE_RATE, N_SAMPLES, N_FRAMES, FRAMES_PER_SECOND,
        load_audio, log_mel_spectrogram,
    )

    ok = True
    # 1. load_audio on jfk.wav (16 kHz mono, ~11 s)
    audio = load_audio(WAV)
    assert isinstance(audio, np.ndarray), f"load_audio returned {type(audio)}"
    assert audio.dtype == np.float32, f"dtype {audio.dtype} != float32"
    dur = len(audio) / SAMPLE_RATE
    print(f"OK   load_audio: shape={audio.shape} dtype={audio.dtype} duration={dur:.2f}s sr={SAMPLE_RATE}")
    assert 9.0 < dur < 13.0, f"unexpected duration {dur}"
    assert audio.min() >= -1.0 and audio.max() <= 1.0, "audio out of [-1, 1]"

    # 2. resampling path: load at 44100 then check downmix/resample works
    audio44 = load_audio(WAV, sr=44100)
    print(f"OK   load_audio(sr=44100): shape={audio44.shape} (resampled)")

    # 3. log_mel_spectrogram on a 30s zero chunk
    feats = log_mel_spectrogram(np.zeros(N_SAMPLES, dtype=np.float32), n_mels=80)
    assert tuple(feats.shape) == (80, N_FRAMES), f"mel shape {feats.shape}"
    print(f"OK   log_mel_spectrogram: shape={tuple(feats.shape)}")

    # 4. mel on real audio truncated to chunk
    feats2 = log_mel_spectrogram(audio[:N_SAMPLES] if len(audio) >= N_SAMPLES else
                                 np.pad(audio, (0, N_SAMPLES - len(audio))), n_mels=80)
    assert feats2.shape == (80, N_FRAMES)
    print(f"OK   log_mel_spectrogram(real audio): shape={tuple(feats2.shape)}")

    print("RESULT: audio tests passed")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()