# PERF — 性能基准与实测数据

> 真机：Mars GPU（htcore1000），venv-whisperx（Python 3.12.16），ct2-mars 4.9.4 +
> torch 2.13.1-hpcc3.10.2.6。数据来源：`AGENTS.md` §6 验证状态（真机实测）；测试代码
> `mars/tests/`；原始逐项数据 `mars/reports/results/*.json`。GPU 经 `gpu-run.sh -g 1` 排队。

## 加速比（GPU cuda vs CPU，jfk.wav 11s）

| 场景 | CPU | GPU (cuda) | 加速比 | 说明 |
|---|---|---|---|---|
| transcribe（tiny.en） | 加载 4.51s + 转写 3.85s | 加载 9.48s + 转写 **0.98s** | 转写 ≈**3.9×** | float16 默认；CPU/GPU 转写文本一致 |
| alignment（wav2vec2-base-960h） | 34.8s | **0.5s** | ≈**70×** | 词级时间戳单调、score∈[0,1]、文本与转写一致 |
| CLI e2e（带 align） | 78.1s | 47.8s | ≈1.6× | json/srt/vtt/tsv/txt 五格式 + 对齐 words |
| CLI e2e（--no_align） | 47.1s | 47.4s | ≈1.0× | 无对齐时 CLI 以音频加载/VAD/写出的 CPU-IO 为主 |

## 说明

- **GPU 密集环节** = transcribe（ct2 后端推理）与 alignment（wav2vec2 强制对齐），加速显著
  （≈3.9× / ≈70×）；这也是 whisperX 计算的主要瓶颈所在。
- **CLI e2e 整体加速比偏低**（≈1.6× / ≈1.0×）：端到端含音频解码（ffmpeg 子进程）、VAD、
  五格式写出等 CPU/IO 密集环节，稀释了 GPU 部分收益；`--no_align` 时几乎无 GPU 对齐工作，
  故 ≈1.0×。
- 计算类型：transcribe 默认 float16（GPU）；alignment wav2vec2 float32/float16。
- 复现：`cd mars/tests && WX_PY=<venv>/bin/python bash run_all.sh`（CPU+CUDA 全量）；
  逐项 JSON 落 `mars/reports/results/`。

## 备注

- 本文件为功能正确性验证附带的实测性能数据（非专门调优基准）。如需系统性性能调优台账
  （warp64/htcore MMA/HCCL 等平台特性优化前后对照），可在后续迭代补充 `mars/benchmarks/`。