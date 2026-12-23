# UPSTREAM-TRACK — 上游追踪

> whisperX 上游追踪与版本移植策略（§0B 发布阶段产物）。

## 上游

- **项目**：whisperX（时间精确语音识别：faster-whisper/CTranslate2 批量推理 + pyannote VAD +
  wav2vec2 词级强制对齐 + 可选说话人日志）。
- **上游仓库**：`m-bain/whisperX`（GitHub）。
- **内部版本线**：跟随上游 tag（当前移植 **3.8.6**）。

## 已移植版本

| 版本 | 分支 | 状态 |
|---|---|---|
| 3.8.6 | `3.8.6` / `main` | 已移植 + 已发布（wheel `whisperx-3.8.6+whisperx3.8.6.hpcc3.10.2.6-py3-none-any.whl`，sha256 `fb176ebd…f22e`） |

## 追踪策略（§1A 分支拓扑）

- `main` = 上游基线 + Mars 适配（纯 Python 移植：依赖对齐 + 环境三件修复，零源码功能改动）。
- 上游 tag 版本分支（如 `3.8.6`）各自承载该版本适配；**tag 分支不自动移植**——新版本独立建分支。
- 上游新版本发布时的移植流程：
  1. 评估依赖栈兼容性（torch 家族 / ctranslate2-mars / triton 平台构建 vs 上游 pin）；
  2. 建新版本分支；
  3. 移植（复用 `install_deps.sh` / `env_mars.sh` / `patch_torch_inductor_hpcc.sh` / ffmpeg wrapper；
     按上游 diff 调整 `pyproject.toml` pin）；
  4. 真机验证（`mars/tests/run_all.sh` 全量 + 覆盖率清单刷新）；
  5. 审计 + 发布（tag/Release/wheel + Gitee 镜像 + Projects 回写）。

## 已知上游依赖偏差（移植侧规避，非上游问题）

- pyannote-audio 4.0.4 声明 `torchaudio>=2.8.0`/`torchcodec>=0.7.0`，平台构建为 2.4.1/0.6 →
  `--no-deps` 安装（运行链路实测正常，`pip check` 偏差属已知，见根 `AGENTS.md` §5.4/§7）。