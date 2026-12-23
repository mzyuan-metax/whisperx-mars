# ENV — 离线真机环境快照

> 真机：Mars HTHPCC（2× Mars GPU，htcore1000），HPCC SDK 3.10.2.6，air-gapped（无外网）。
> 本文件为环境快照；安装步骤见 `QUICK_START.md`，踩坑与规避见根 `AGENTS.md` §5。

## 工具链与运行时

| 组件 | 版本 / 路径 |
|---|---|
| Python | 3.12.16（miniconda3 `/home/test/miniconda3`） |
| glibc | 2.35 |
| torch | 2.13.1+torch2.13.1-hpcc3.10.2.6（`/home/test/torch-fix-wheels/`） |
| torchaudio / torchvision / torchcodec | 2.4.1 / 0.25 / 0.6（`/home/test/vllm-build/eco-wheels/`） |
| triton | 3.6.0+triton3.6.0.hpcc3.10.2.6（`/home/test/triton-3.6.0+...hpcc3.10.2.6-cp312...whl`） |
| ctranslate2 | 4.9.4+ctranslate24.9.4.hpcc3.10.2.6（ct2-mars wheel，cp312） |
| ffmpeg | `/usr/bin/ffmpeg`（经 `~/whisperx-mars-work/bin/ffmpeg` wrapper 调用） |

## 离线依赖与资产

- **wheelhouse**：107 wheels（上游 uv.lock 闭包）+ 补 soundfile 0.14.0 / cffi 2.1.1 /
  pycparser 3.12（AGENTS §5.10：uv.lock 漏 soundfile/cffi，pyannote/音频链运行时会用）。
- **资产** `~/whisperx-mars-work/assets/`：whisper tiny.en / jfk.wav（11s 16k）/
  wav2vec2-base-960h（HF 本地目录）；`~/whisperx-mars-work/nltk_data`（punkt_tab）。
- **pyannote VAD 权重**：仓内自带 `whisperx/assets/pytorch_model.bin`（17.7MB，离线可用）。

## 环境变量（`source mars/scripts/env_mars.sh` 后生效）

```bash
HPCC_PATH=/opt/hpcc
CUDA_PATH=/opt/hpcc/tools/cu-bridge
PATH += ${HPCC_PATH}/bin : ${HPCC_PATH}/htgpu_llvm/bin : ${CUDA_PATH}/bin : ${HPCC_PATH}/tools/cu-bridge/tools
LD_LIBRARY_PATH = ${HPCC_PATH}/lib : ${HPCC_PATH}/htgpu_llvm/lib : $LD_LIBRARY_PATH
PATH prepend ~/whisperx-mars-work/bin   # ffmpeg wrapper
```

## 关键点（缺失即报错，详见 AGENTS §5）

- **`libhtomp.so` 在 `/opt/hpcc/htgpu_llvm/lib`**：torchaudio 等 mars 扩展 wheel 的 RUNPATH
  指向构建机路径，真机须经 `htgpu_llvm/lib` 解析；缺失 → `OSError: libhtomp.so: cannot open
  shared object file`（任何 torch 音频/inductor 导入链即炸）。这是非交互 ssh  shell 必须
  `source env_mars.sh` 的根本原因（~/.bashrc 的 HPCC 块不被非交互 shell 加载）。
- **`bin/ffmpeg` wrapper**：`/usr/bin/ffmpeg` 需要 miniconda 自带的 xcb 库
  （`libxcb-shm.so.0` 等）；wrapper 仅局部注入该库路径，不污染全局环境。
- **torch inductor 补丁**：平台 torch build 的 `_inductor/config.py` 缺 `hpcc` 模块级导出 →
  `patch_torch_inductor_hpcc.sh` 向 venv 内追加导入（venv 局部，重建 venv 须重打）。