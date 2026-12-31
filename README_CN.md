# whisperx-mars

[English](README.md)

## 1. 概述

WhisperX 是基于 Whisper 的时间精确语音识别（ASR）工具。核心能力：

1. faster-whisper（CTranslate2 后端）批量推理。
2. VAD 切分。
3. wav2vec2 强制对齐的词级时间戳。
4. 可选的说话人日志（speaker diarization）。
5. 多格式字幕输出（srt/vtt/tsv/json/aud）。

本仓库为 Mars HTHPCC 移植版：

1. 上游纯 Python 代码零功能改动。
2. 依赖栈对齐到平台 Mars 构建（torch/torchaudio/torchvision/torchcodec/triton/
   ctranslate2）。
3. 完成离线依赖化与真卡验证。

> 上游源：[m-bain/whisperX](https://github.com/m-bain/whisperX)（BSD-2-Clause）。

### 版本

| 分支 | 版本 | 特性要点 |
|---|---|---|
| `main` | 3.8.6 | 词级时间戳对齐、pyannote/silero VAD、说话人日志、批量推理、hotwords 提示 |

> 版本线与发布标识（含 SDK 版本）见 [AGENTS.md](AGENTS.md) 与 tags；本节只记上游版本。

## 2. 特性

**支持**：
- 转写（transcribe）：faster-whisper 1.2.0 / CTranslate2 后端，Whisper 全系模型
  （本仓以 tiny.en 验证；GPU float16 与 CPU float32 双路径）
- VAD：pyannote（仓内自带权重，离线可用）；silero 见「不支持」
- 词级强制对齐（align）：wav2vec2 CTC 模型（HuggingFace 路径，本地目录加载已验证；
  en 默认 wav2vec2-base-960h）+ nltk punkt_tab 分句（本地数据，惰性构建）
- CLI（`whisperx` 命令）：51 个参数全量解析；端到端转写+对齐+五格式字幕输出
- Python API：`load_model` / `load_audio` / `load_align_model` / `align` /
  `setup_logging` / `get_logger` 等顶层接口
- 输出格式：txt / srt / vtt / tsv / json（`--output_format all`）；aud 写出器可用
- 多语言：90+ 语言表（对齐模型按语言映射，HF 路径可传本地模型目录）

**不支持 / 已知限制**：
- silero VAD：经 torch.hub 在线加载，离线环境不可用（pyannote VAD 为默认且离线可用）
- 说话人日志（`--diarize` 及相关参数、`assign_word_speakers`/`DiarizationPipeline`）：
  依赖 gated HuggingFace 模型与访问 token，离线环境不支持
- en 对齐默认 torchaudio pipeline 权重路径需联网；离线请经 `--align_model` 传本地
  wav2vec2 模型目录（已验证路径）
- `--task translate`：需多语模型（离线验证集仅含英文 tiny.en）

## 3. 功能

- 会议/演讲/访谈等长音频的逐句与逐词时间戳转写
- 字幕文件生成（SRT/VTT 等，含行宽/行数/高亮词控制）
- 批量推理（`--batch_size`）与束搜索解码参数全量暴露
- hotwords/initial_prompt 提示增强、数字符号抑制等解码控制

**测试覆盖**（真机 Mars GPU 环境实测；清单见 `mars/reports/`）：

| 覆盖类别 | 覆盖率 | 清单 |
|---|---|---|
| 函数 API | 60/64（94%） | [api-coverage.md](mars/reports/api-coverage.md) |
| 命令行参数 | 45/51（88%） | [cli-coverage.md](mars/reports/cli-coverage.md) |

> 不支持项与原因见各清单文件。真卡验证（Mars GPU）：CPU 路径全绿；GPU 路径 transcribe
> （load 9.5s + 转写 0.98s，文本与 CPU 一致）/ alignment（词级时间戳）/ CLI e2e（五格式）全过，
> 经 [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) 4.9.4 后端；
> 逐项数据见 [AGENTS.md](AGENTS.md) §6。

## 4. 提示词

复制以下提示词给 AI agent（完整版与约束见 [mars/PROMPT.md](mars/PROMPT.md)）：

```text
在 Mars HTHPCC 真机环境安装并验证 whisperX，按序执行、每步报告结果、失败即止：
1. 检测运行环境：ht-smi 查 GPU 空闲；确认 /opt/hpcc SDK 与 torch（Mars 构建）在位；
2. 获取源码与离线依赖：whisperx 源码树 + 离线 wheelhouse（或既有本地 venv）；
3. 安装：bash mars/scripts/install_deps.sh（离线六步：torch 家族 --no-deps → wheelhouse
   → pyannote-audio --no-deps → whisperx 源码 --no-deps）；
4. 环境准备：source ~/whisperx-mars-work/env.sh（HPCC 库路径 + ffmpeg wrapper）；
5. 运行验证：bash mars/tests/run_all.sh（imports/audio/transcribe/alignment/VAD/CLI），
   GPU 测试经 gpu-run.sh 排队，测后 ht-smi 确认无遗留进程。
```

## 5. 编译

whisperX 为纯 Python 包，无原生编译；安装即构建（setuptools，离线 `--no-build-isolation`）：

```bash
bash mars/scripts/install_deps.sh   # 前置：平台 Mars 构建的 torch 家族 wheel 在位
```

完整环境、依赖版本与实机注意事项见 [AGENTS.md](AGENTS.md)。

## 6. 验证

```bash
source ~/whisperx-mars-work/env.sh
bash mars/tests/run_all.sh          # 一键全量（CPU；GPU 经 gpu-run.sh 排队）
```

测试条件：Mars GPU（或 CPU 路径）、离线 wheelhouse、本地模型资产
（tiny.en / jfk.wav / wav2vec2-base-960h / nltk punkt_tab）。逐项数据在
[AGENTS.md](AGENTS.md) §6，覆盖率清单在 `mars/reports/`。

## 7. 运行（Demo）

```bash
# CLI 端到端（本地模型目录，离线）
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

- Demo 案例：jfk.wav（11s 16kHz 单声道）→ 转写文本 + 词级时间戳 + 五格式字幕
- 模型：tiny.en（faster-whisper 格式）；对齐 wav2vec2-base-960h（HF 格式本地目录）
- 性能：见 [AGENTS.md](AGENTS.md) §6（CPU/GPU 实测）

## 8. Requirements

**硬件**：Mars GPU（CPU 路径亦可运行）。

**软件门槛**：HTHPCC SDK ≥ 3.10.2（最低版本约束；确切构建版本见 [AGENTS.md](AGENTS.md)）。

**关键依赖**（完整精确版本见 [mars/requirements.txt](mars/requirements.txt)，
安装见 `mars/scripts/install_deps.sh`）：

| 依赖 | 版本 | 说明 |
|---|---|---|
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | 2.13.1 | 推理框架（torch.cuda 路径） |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | 2.4.1 | 音频 I/O（对齐 pipeline 路径） |
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | 0.25.0 | torch 生态依赖 |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | 0.6.0 | pyannote-audio 4 音频解码 |
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | 3.6.0 | torch 编译生态依赖 |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | 4.9.4 | Whisper 推理引擎（faster-whisper 后端） |
| faster-whisper | 1.2.0 | Whisper CTranslate2 推理封装 |
| transformers | 4.57.6 | wav2vec2 对齐模型 |
| pyannote-audio | 4.0.4 | VAD（仓内自带权重，离线可用） |
| onnxruntime | 1.23.1 | faster-whisper VAD 可选后端 |
| numpy / pandas / nltk / omegaconf | 2.2.6 / 2.2.3 / 3.9.4 / 2.4.0 | 数值/表格/分句/配置 |
| av / soundfile | 15.1.0 / 0.14.0 | 音频解码/写出 |

依赖文件：[mars/requirements.txt](mars/requirements.txt)（单一事实源）。

## 9. Release 情况

各版本以 tag 发布，预编译 wheel 见附件；见 [Releases](../../releases) 页。
许可与引用：见 [LICENSE](LICENSE)（BSD-2-Clause）；若对您的研究有帮助，请引用原始工作
（[WhisperX 论文](https://arxiv.org/abs/2303.00747)）。

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.