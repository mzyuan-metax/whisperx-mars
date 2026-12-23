# PROMPT.md — whisperx-mars 安装验证提示词

> 完整提示词与约束（README「提示词」节为精简版）。供 AI agent 在 Mars HTHPCC 真机环境
> 安装并验证 whisperX。按序执行、每步报告结果、失败即止。

## 环境检测

```bash
# GPU 空闲确认（共享机纪律：有外部负载时排队，勿抢卡）
ht-smi | tail -12
# SDK 在位
cat /opt/hpcc/Version.txt   # HTHPCC SDK 版本
# 平台 Mars 构建的 torch 家族 wheel + ctranslate2-mars wheel + 离线 wheelhouse 在位
ls ~/whisperx-mars-work/wheels/   # torch/torchaudio/torchvision/torchcodec/triton + 依赖 wheelhouse
ls ~/ct2-mars-work/ctranslate2-mars/python/dist/ctranslate2-*.whl
```

## 获取源码与离线依赖

```bash
git clone https://github.com/mzyuan-metax/whisperx-mars.git
cd whisperx-mars
# 离线 wheelhouse（上游 uv.lock 104 需求包）+ 模型资产（tiny.en/jfk.wav/wav2vec2-base-960h/nltk_data）
```

## 安装（离线六步）

```bash
python3.12 -m venv ~/venv-whisperx
bash mars/scripts/install_deps.sh
# torch 家族 --no-deps → wheelhouse --no-index → pyannote-audio --no-deps
# → triton mars → ctranslate2-mars → whisperx 源码 --no-deps --no-build-isolation
```

## 环境准备

```bash
source ~/whisperx-mars-work/env.sh        # HPCC 库路径 + ffmpeg wrapper
export NLTK_DATA=~/whisperx-mars-work/nltk_data   # alignment 分句（punkt_tab 惰性构建）
# CUDA 侧若跑 pyannote VAD（避免 air-gapped 触 HF 挂起）：
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
```

## 运行验证

```bash
cd whisperx-mars
# 一键全量（CPU；GPU 经 gpu-run.sh 排队）
WX_ASSETS=~/whisperx-mars-work/assets WX_PY=~/venv-whisperx/bin/python bash mars/tests/run_all.sh

# GPU 单项（经队列，测后清场）
~/gpu-run.sh -g 1 -t 900 env WX_DEVICE=cuda WX_ASSETS=~/whisperx-mars-work/assets \
    ~/venv-whisperx/bin/python mars/tests/test_transcribe.py
ht-smi | tail -6   # 应 no process found
```

验证判据（详见 AGENTS.md §6）：
- imports 16/16；audio 全过；上游 pytest 12/12
- transcribe：CPU/CUDA 转写文本正确（JFK 引文）
- alignment：wav2vec2 词级时间戳（单调、score∈[0,1]）
- CLI e2e：五格式输出（json/srt/vtt/tsv/txt）+ 对齐 words
- VAD：pyannote 离线可用（仓内权重）

## 约束

- 共享 GPU 机：测试前 `ht-smi` 确认空闲，经 `gpu-run.sh` 排队，测后确认无遗留进程（禁 `pkill -f`）。
- CPU 测试限核：`taskset -c 0-7 nice -n 10`。
- 离线环境：pip 一律 `--no-index --find-links`，禁触网索引；torch.hub/HF hub 在线路径
  （silero VAD、diarization、torchaudio pipeline 权重）离线不可用，用本地资产替代。
- 模型资产：tiny.en（faster-whisper 格式）+ jfk.wav + wav2vec2-base-960h（HF 本地目录）+ nltk punkt_tab，
  经 `$WX_ASSETS` / `--model_dir` / `--align_model` / `NLTK_DATA` 指定。
- 依赖偏差：pyannote-audio --no-deps（torchaudio>=2.8/torchcodec>=0.7 vs mars 2.4.1/0.6，VAD 实测可用）。