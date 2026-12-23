# PORT-HISTORY — 版本移植记录

> 逐版本表格化记录移植状态（§6A.11 / §5A）。whisperX → Mars HTHPCC。

## 版本一览

| 版本 | 分支 | 状态 | wheel（py3-none-any） | 说明 |
|---|---|---|---|---|
| 3.8.6 | `3.8.6` / `main` | 已发布 ✅ | `whisperx-3.8.6+whisperx3.8.6.hpcc3.10.2.6-py3-none-any.whl` | 上游 v3.8.6 tag；纯 Python 包零功能源码改动；依赖栈对齐 Mars 构建；离线依赖化 + 运行环境三件修复 |

## v3.8.6 移植要点

- **whisperX 源码零功能改动**：上游为设备中立纯 Python 包。移植面 =
  ① 依赖栈对齐平台 Mars 构建（torch 2.13.1 / torchaudio 2.4.1 / torchvision 0.25 /
  torchcodec 0.6 / triton 3.6 / ctranslate2-mars 4.9.4）；
  ② `pyproject.toml` torch 家族 pin 放宽（`torch~=2.8.0`→`torch>=2.8.0` 等，带注释，唯一上游文件改动）；
  ③ 离线依赖化（wheelhouse 107 + 补 soundfile/cffi/pycparser + 本地模型/数据资产）；
  ④ 运行环境三件修复（torch inductor hpcc 导出补丁、HPCC 库路径 env、ffmpeg xcb wrapper，
  均固化 `mars/scripts/`，不改上游源码）。
- **发布产物**：GitHub `mzyuan-metax/whisperx-mars`（commit 8bc678a，release tag + wheel 附件）
  + Gitee 镜像 + Projects 回写。wheel sha256 `fb176ebd…f22e`（16485145 B）。
- **验证**：真机全量测试通过（`AGENTS.md` §6）——imports 16/16、transcribe（CPU/GPU 文本一致，
  GPU ≈3.9×）、alignment（≈70×）、CLI 五格式 e2e、pyannote VAD、纯逻辑单测；函数 API 60/64（94%）、
  CLI 参数 45/51（88%），4 项不支持均离线环境限制（`KNOWN-ISSUES.md`）。

## 转支持记录（§5A「初判不支持 → 转支持」表）

| 项名 | 初判日期/版本 | 转支持日期/版本 | 根因 | 适配方案 | 验证结果 | 提交 |
|---|---|---|---|---|---|---|
| —（暂无） | — | — | — | — | — | — |

> 尚无流转项。4 项不支持经评估为离线环境限制（gated HF / torch.hub 在线），非移植能力缺口，
> 故不属「初判不支持待深挖」范畴；详见 `KNOWN-ISSUES.md`。

## 上游追踪

- 上游：whisperX（时间精确语音识别：faster-whisper/CTranslate2 批量推理 + pyannote VAD +
  wav2vec2 词级强制对齐 + 可选说话人日志）。内部版本线跟随上游 tag（当前 3.8.6）。
- 分支拓扑（§1A）：`main` = 上游基线 + Mars 适配；`3.8.6` = 该版本分支。新版本移植时各自建分支。

## 反哺去向（§0.10 追溯）

| 日期 | 类别 | 目标技能 | 经验摘要 | 状态 |
|---|---|---|---|---|
| 2026-12-24 | ② | `mars-hpcc-offline-build` | 新增「运行环境坑（torch 音频/媒体链）」节：libhtomp.so 运行解析（`htgpu_llvm/lib` + 非交互 shell 须 source env 脚本）、torch inductor hpcc 导出 venv 补丁、ffmpeg xcb wrapper、gpu-run `-t` 须覆盖排队+全套时长（实测 900s 不足）；缺口队列 +1（全套 1800s 校准入档） | 已反哺——资产库 `mars-hpcc-agents` `c7125d4`（GitHub+Gitee），脱敏门禁通过、CHANGELOG 已登记 |
| 2026-12-24 | ③ | `mars-hpcc-github` | 测试 runner 可复现门禁提案：AGENTS 宣称的测试结论必须可被入库 `mars/tests/` runner 复现、runner 相对路径须对实际仓库结构自检（本仓 run_all.sh upstream_pytest 路径 bug 教训：宣称 12/12 但入库 runner rc=4 不可复现）；另 §0B 悬空引用（§6A.18–19 不存在）修正提案 | 已反哺——用户批准 A+B（2026-12-24，§0.11 审批闸）；落地 `mars-hpcc-github` §5A/§8（runner 可复现门禁）+ §0B（引用修正为 §6A.11–14,17）；资产库 `d437dcd`（GitHub+Gitee） |