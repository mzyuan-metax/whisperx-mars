# whisperx-mars

[中文版](README_CN.md)

## 1. Overview

WhisperX is a timestamp-accurate speech recognition (ASR) tool built on Whisper. Key
capabilities:

1. Batch inference on top of faster-whisper (CTranslate2 backend).
2. VAD segmentation.
3. wav2vec2 forced-alignment word-level timestamps.
4. Optional speaker diarization.
5. Multi-format subtitle output (srt/vtt/tsv/json/aud).

This repository is the Mars HTHPCC port:

1. Upstream pure-Python code carries zero functional changes.
2. Dependency stack aligned to platform Mars builds (torch/torchaudio/torchvision/
   torchcodec/triton/ctranslate2).
3. Offline dependency closure plus real-card validation complete.

> Upstream: [m-bain/whisperX](https://github.com/m-bain/whisperX) (BSD-2-Clause).

### Version

| Branch | Version | Highlights |
|---|---|---|
| `main` | 3.8.6 | Word-level timestamp alignment, pyannote/silero VAD, speaker diarization, batch inference, hotword prompting |

> Version line and release identifiers (incl. SDK version): see [AGENTS.md](AGENTS.md) and tags;
> this section lists upstream versions only.

## 2. Features

**Supported**:
- Transcription: faster-whisper 1.2.0 / CTranslate2 backend, full Whisper model family
  (validated with tiny.en; GPU float16 and CPU float32 paths)
- VAD: pyannote (weights bundled in-repo, works offline); silero — see "Not supported" below
- Word-level forced alignment: wav2vec2 CTC models (HuggingFace path, local-directory loading
  validated; en default wav2vec2-base-960h) + nltk punkt_tab segmentation (local data, lazy build)
- CLI (`whisperx` command): all 51 arguments parsed; end-to-end transcription + alignment +
  five-format subtitle output
- Python API: `load_model` / `load_audio` / `load_align_model` / `align` / `setup_logging` /
  `get_logger` and other top-level interfaces
- Output formats: txt / srt / vtt / tsv / json (`--output_format all`); aud writer available
- Multilingual: 90+ language table (alignment models mapped per language; the HF path accepts a
  local model directory)

**Not supported / known limitations**:
- silero VAD: loads online via torch.hub, unavailable offline (pyannote VAD is the default and works offline)
- Speaker diarization (`--diarize` and related arguments, `assign_word_speakers`/`DiarizationPipeline`):
  requires gated HuggingFace models and an access token; unsupported offline
- The en-alignment default torchaudio pipeline weight path requires network; offline, pass a local
  wav2vec2 model directory via `--align_model` (validated path)
- `--task translate`: requires a multilingual model (the offline validation set is English tiny.en only)

## 3. Functionality

- Sentence- and word-level timestamp transcription for long audio (meetings / talks / interviews)
- Subtitle file generation (SRT/VTT etc., with line-width / line-count / highlight-word control)
- Batch inference (`--batch_size`) with the full beam-search decoding parameter set exposed
- hotwords / initial_prompt prompting, numeral suppression and other decoding controls

**Test coverage** (real-machine Mars GPU environment; lists in `mars/reports/`):

| Category | Coverage | List |
|---|---|---|
| Function API | 60/64 (94%) | [api-coverage.md](mars/reports/api-coverage.md) |
| CLI arguments | 45/51 (88%) | [cli-coverage.md](mars/reports/cli-coverage.md) |

> Unsupported items and reasons: see each list file. Real-card validation (Mars GPU): CPU path all
> green; GPU path transcribe (load 9.5s + transcription 0.98s, text identical to CPU) / alignment
> (word-level timestamps) / CLI e2e (five formats) all pass, via the
> [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) 4.9.4 backend; per-item data
> in [AGENTS.md](AGENTS.md) §6.

## 4. Prompt

Copy the prompt below to an AI agent (full version and constraints: [mars/PROMPT.md](mars/PROMPT.md)):

```text
Install and validate whisperX on a Mars HTHPCC real-machine environment. Execute in order, report
each step's result, and stop on failure:
1. Detect the runtime environment: ht-smi for a free GPU; confirm the /opt/hpcc SDK and torch
   (Mars build) are present;
2. Fetch source and offline dependencies: whisperx source tree + offline wheelhouse (or an
   existing local venv);
3. Install: bash mars/scripts/install_deps.sh (offline six steps: torch family --no-deps →
   wheelhouse → pyannote-audio --no-deps → whisperx source --no-deps);
4. Prepare the environment: source ~/whisperx-mars-work/env.sh (HPCC library paths + ffmpeg wrapper);
5. Run validation: bash mars/tests/run_all.sh (imports/audio/transcribe/alignment/VAD/CLI);
   queue GPU tests via gpu-run.sh, and confirm no leftover processes with ht-smi afterwards.
```

## 5. Build

whisperX is a pure-Python package with no native compilation; installation is the build
(setuptools, offline `--no-build-isolation`):

```bash
bash mars/scripts/install_deps.sh   # prerequisite: platform Mars-build torch family wheels present
```

Full environment, dependency versions and real-machine notes: [AGENTS.md](AGENTS.md).

## 6. Validation

```bash
source ~/whisperx-mars-work/env.sh
bash mars/tests/run_all.sh          # one-shot full suite (CPU; GPU queued via gpu-run.sh)
```

Test conditions: Mars GPU (or the CPU path), offline wheelhouse, local model assets
(tiny.en / jfk.wav / wav2vec2-base-960h / nltk punkt_tab). Per-item data in
[AGENTS.md](AGENTS.md) §6; coverage lists in `mars/reports/`.

## 7. Run (Demo)

```bash
# CLI end-to-end (local model directories, offline)
whisperx jfk.wav --model /path/to/tiny.en --model_dir /path/to/assets \
    --model_cache_only True --device cuda --compute_type float16 \
    --output_dir out --output_format all \
    --align_model /path/to/wav2vec2-base-960h --language en

# Python API
python -c "
import whisperx
model = whisperx.load_model('/path/to/tiny.en', device='cuda', compute_type='float16',
                            download_root='/path/to/assets', local_files_only=True)
audio = whisperx.load_audio('jfk.wav')
result = model.transcribe(audio, batch_size=8, language='en')
print(' '.join(s['text'] for s in result['segments']))
"
```

- Demo case: jfk.wav (11s 16kHz mono) → transcription text + word-level timestamps + five-format subtitles
- Models: tiny.en (faster-whisper format); alignment wav2vec2-base-960h (HF-format local directory)
- Performance: see [AGENTS.md](AGENTS.md) §6 (CPU/GPU measured)

## 8. Requirements

**Hardware**: Mars GPU (the CPU path also runs).

**Software baseline**: HTHPCC SDK ≥ 3.10.2 (minimum-version constraint; exact build version in
[AGENTS.md](AGENTS.md)).

**Key dependencies** (full exact versions: [mars/requirements.txt](mars/requirements.txt);
install via `mars/scripts/install_deps.sh`):

| Dependency | Version | Notes |
|---|---|---|
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | 2.13.1 | Inference framework (torch.cuda path) |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | 2.4.1 | Audio I/O (alignment pipeline path) |
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | 0.25.0 | torch ecosystem dependency |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | 0.6.0 | pyannote-audio 4 audio decoding |
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | 3.6.0 | torch compilation ecosystem dependency |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | 4.9.4 | Whisper inference engine (faster-whisper backend) |
| faster-whisper | 1.2.0 | Whisper CTranslate2 inference wrapper |
| transformers | 4.57.6 | wav2vec2 alignment models |
| pyannote-audio | 4.0.4 | VAD (weights bundled in-repo, works offline) |
| onnxruntime | 1.23.1 | faster-whisper VAD optional backend |
| numpy / pandas / nltk / omegaconf | 2.2.6 / 2.2.3 / 3.9.4 / 2.4.0 | numeric / table / segmentation / config |
| av / soundfile | 15.1.0 / 0.14.0 | audio decode / write |

Dependency file: [mars/requirements.txt](mars/requirements.txt) (single source of truth).

## 9. Release

Each version is released via tag with prebuilt wheel attachments; see the
[Releases](../../releases) page. License and citation: see [LICENSE](LICENSE) (BSD-2-Clause); if
this work helps your research, please cite the original ([WhisperX paper](https://arxiv.org/abs/2303.00747)).

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.