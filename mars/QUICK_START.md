# QUICK_START — whisperX Mars 编译 / 安装 / 验证 / 运行

> whisperX 为纯 Python 包，无原生编译；"编译" = 离线 venv 安装。根 README §5/6/7
> 只保留可直接复制的代码块，详细步骤与说明在此。真机 = Mars HTHPCC（air-gapped）。

## 1. 前置（真机）

- Python 3.12（miniconda3 `/home/test/miniconda3/bin/python3.12`）
- 平台 Mars 构建 wheel：torch 家族 + triton + ctranslate2-mars（精确路径/版本见 `ENV.md`）
- 离线 wheelhouse（上游 uv.lock 闭包 + 补 soundfile/cffi/pycparser）
- 资产：`~/whisperx-mars-work/assets/`（tiny.en / jfk.wav / wav2vec2-base-960h）+ nltk_data（punkt_tab）

## 2. 安装（离线六步，`scripts/install_deps.sh`）

```bash
bash mars/scripts/install_deps.sh /home/test/venv-whisperx <wheelhouse_dir> <whisperx_source_tree>
# 1) venv 创建   2) torch 家族 --no-deps   2b) torch 小依赖   3) triton --no-deps
# 4) wheelhouse 闭包（pyannote-audio 除外）   5) pyannote-audio --no-deps   6) whisperx 源码 --no-deps
```

安装后覆盖安装 ctranslate2-mars（`--force-reinstall`）并打 torch inductor 补丁：

```bash
/home/test/venv-whisperx/bin/python -m pip install --no-index --no-deps --force-reinstall <ct2-mars-wheel>
bash mars/scripts/patch_torch_inductor_hpcc.sh /home/test/venv-whisperx
```

## 3. 运行环境（每次运行前 source）

```bash
source mars/scripts/env_mars.sh
# 作用：HPCC 库路径（libhtomp.so 在 htgpu_llvm/lib）+ bin/ffmpeg wrapper（注入 xcb 库路径）
```

## 4. 验证（真机，GPU 经 gpu-run.sh 排队）

```bash
cd mars/tests
WX_PY=/home/test/venv-whisperx/bin/python bash run_all.sh          # CPU + CUDA 全量
WX_SKIP_CUDA=1 WX_PY=/home/test/venv-whisperx/bin/python bash run_all.sh   # 仅 CPU
```

结果落 `mars/reports/results/`（每测试日志 + JSON）；覆盖率清单见 `mars/reports/`。
GPU 测试务必经 `~/gpu-run.sh -g <n> -t <sec>` 排队，测后 `ht-smi` 确认 `no process found`。

## 5. 运行（Demo）

见 `samples/`（CLI 端到端 / Python API 案例，一案例一文件夹）与根 README §7。
关键离线约束（silero VAD / diarization / en 在线对齐默认路径）见 AGENTS.md §7。