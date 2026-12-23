# samples/ — Demo 案例总述

whisperX 的 demo 即 **CLI 端到端转写** 与 **Python API 转写/对齐**。当前可运行入口为
`mars/tests/` 的真机验证脚本（本身即真实可跑、可复现的 demo）：

| 案例 | 可运行入口 | 说明 |
|---|---|---|
| CLI 端到端（五格式 + 对齐） | `../tests/test_cli.py` | `whisperx --model <tiny.en> --align_model <wav2vec2> jfk.wav --output_format all`；CPU/CUDA 双路径 e2e |
| Python API 转写 | `../tests/test_transcribe.py` | `whisperx.load_model` + `transcribe`（tiny.en，jfk.wav 11s） |
| Python API 对齐 | `../tests/test_alignment.py` | `load_align_model` + `align`（wav2vec2 词级时间戳） |

**运行方式**：见 `../QUICK_START.md` §4/§5（`source ../scripts/env_mars.sh` 后，GPU 经
`~/gpu-run.sh -g <n> -t <sec>` 排队；CPU 可直接跑）。
**资产**：`~/whisperx-mars-work/assets/`（tiny.en / jfk.wav / wav2vec2-base-960h）+ nltk_data。
**预期输出/实测数据**：见根 `AGENTS.md` §6 与 `../reports/results/*.json`。

> 说明：本目录当前提供案例总述 + 指向真实可运行入口（`mars/tests/`）。若需独立案例文件夹
> （各自携带输入数据快照 + 保存的真机输出结果 + 案例级 README，§6A.10 完整形态），可在后续
> 迭代补充——上述测试脚本已满足"真实可运行、可复现"，其 JSON 结果即一次真机运行的真实输出。