# PORT-DIFF — whisperX 上游差异清单

> whisperX → Mars HTHPCC 移植的上游源码差异清单（§0B 适配阶段产物）。
> **whisperX 源码零功能改动**——上游为设备中立纯 Python 包，无 cu-bridge 编译、无符号迁移。

## 上游文件改动（仅 1 处）

| 文件 | 改动 | 原因 |
|---|---|---|
| `pyproject.toml` | torch 家族版本 pin 放宽：`torch~=2.8.0`→`torch>=2.8.0`（torchaudio/torchvision/torchcodec 同理，均带注释） | 平台 Mars 构建为 torch 2.13.1 / torchaudio 2.4.1 / torchvision 0.25 / torchcodec 0.6；上游精确 pin（`~=2.8.0`）与平台构建冲突 |

## 移植新增（全部在 `mars/` 下，零侵入上游源码树）

| 组件 | 位置 | 说明 |
|---|---|---|
| torch inductor hpcc 导出补丁 | `mars/scripts/patch_torch_inductor_hpcc.sh` | 平台 torch build 的 `_inductor/config.py` 缺 `hpcc` 模块级导出 → 脚本向 venv 内 torch 追加导入（venv 局部补丁，非上游源码；重建 venv 须重打） |
| HPCC 库路径 env | `mars/scripts/env_mars.sh` | LD_LIBRARY_PATH 补 `htgpu_llvm/lib`（解析 `libhtomp.so`，torchaudio 等 mars 扩展 wheel 的 RUNPATH 指向构建机路径） |
| ffmpeg xcb wrapper | `mars/scripts/ffmpeg-wrapper.sh`（→ `bin/ffmpeg`） | 为 `/usr/bin/ffmpeg` 注入 miniconda xcb 库路径（`libxcb-shm.so.0` 等），仅供 whisperX 音频加载子进程使用 |
| 离线依赖安装 | `mars/scripts/install_deps.sh` | 离线六步安装（wheelhouse 闭包 + pyannote-audio `--no-deps`） |
| API 面内省 | `mars/scripts/list_api.py` | 覆盖清单（`reports/`）的 API 内省工具 |

## 未改动（保持上游原样）

- `whisperx/` 包源码：**零功能改动**（含 `whisperx/assets/pytorch_model.bin` pyannote VAD 自带权重，离线可用）。
- `tests/` 上游 pytest：未改动（`test_word_timestamp_interpolation.py`，12 用例）。
- 无 `mars-hpcc-convert` 符号迁移（纯 Python 包，非命名迁移路线）。