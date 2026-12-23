# KNOWN-ISSUES — whisperX Mars 已知问题与限制登记

> 构建/运行踩坑与规避的完整清单见根 `AGENTS.md` §5（10 条：torch inductor hpcc 导出、
> libhtomp.so 路径、ffmpeg xcb wrapper、pyannote pin 偏差、omegaconf/julius/nltk 规避等）。
> 功能边界见 `AGENTS.md` §7。本文件按四态规范（§5A）登记不支持/初判不支持项 + 交叉引用。

## 不支持项（4 项，均为离线环境限制，非移植缺口）

| 项 | 状态 | 不支持原因（具体） | 解除条件 |
|---|---|---|---|
| `whisperx.assign_word_speakers`（顶层） | 不支持 ❌ | 说话人日志依赖 gated HuggingFace 模型（pyannote/speaker-diarization-*）与访问 token，air-gapped 环境不可得 | 配置 HF token + 联网获取 gated 模型 |
| `whisperx.diarize.assign_word_speakers` | 不支持 ❌ | 同上（同一函数的模块级入口） | 同上 |
| `whisperx.diarize.DiarizationPipeline` | 不支持 ❌ | 同上（gated HF 模型 + token） | 同上 |
| `whisperx.vads.silero.Silero` | 不支持 ❌ | silero VAD 经 `torch.hub.load('snakers4/silero-vad')` 在线加载，离线无缓存；pyannote VAD（默认）仓内自带权重离线可用 | 离线缓存 silero 权重，或改用 pyannote VAD |

- 4 项的**函数逻辑均上游原生完整**（whisperX 源码零功能改动）——缺口纯属离线环境无
  gated/在线资源，**非移植缺口、非硬件/编译器缺口**。
- 转写 / 对齐 / CLI 五格式 / pyannote VAD 主路径均离线验证通过（`AGENTS.md` §6）。

## 初判不支持（⏳ 待深挖）

- **无**。（4 项不支持均已定论为离线环境限制；无经初步评估判负但尚未经深度调研的项。）

## 转支持（⬆️）

- **无**。（尚无「初判不支持 → 深度适配 → 转支持」流转项；版本移植记录见 `PORT-HISTORY.md`。）

## 交叉引用

- 构建/运行踩坑（10 条）：根 `AGENTS.md` §5。
- 功能边界（silero/diarization/en 在线对齐默认路径/`--task translate` 未验证/inductor 补丁/pip check 偏差）：根 `AGENTS.md` §7。
- 版本移植记录：`PORT-HISTORY.md`。
- 逐项 API/CLI 支持清单（四态）：`../reports/api-coverage.md`、`../reports/cli-coverage.md`。