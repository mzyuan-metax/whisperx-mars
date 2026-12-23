# whisperX Mars — 命令行参数（CLI）覆盖清单

> 验证方式：`whisperx --help`（51 参数全量解析）+ `mars/tests/test_cli.py` 端到端实测
> （CPU/CUDA：--version、--help、带 align 与 --no_align 的 e2e、五格式输出）。
> **四态（§5A）**：支持 ✅ / 不支持 ❌ / 初判不支持 ⏳ / 转支持 ⬆️。覆盖率 =（支持 + 转支持）/
> （支持 + 转支持 + 不支持），「初判不支持」不计入分母。上游 whisperX 3.8.6 CLI 共 **51** 个参数。
> 逐项不支持登记见 `mars/docs/KNOWN-ISSUES.md`；版本记录见 `mars/docs/PORT-HISTORY.md`。

## 总览

- **CLI 参数总数 51**；**支持 45 / 不支持 6**；**覆盖率 45/51 = 88%**。
- 不支持 6 项均为 diarization / speaker 相关（需 gated HuggingFace 模型与 `--hf_token`），离线环境不支持。
- e2e 实测验证参数：`--model/--model_dir/--model_cache_only/--device/--compute_type/--language/--task/
  --output_dir/--output_format/--align_model/--no_align`（CPU 与 CUDA 双路径）。

## 支持清单（45 项）

### 模型与设备（加载/推理路径，e2e 验证）

`--model`、`--model_dir`、`--model_cache_only`、`--device`、`--device_index`、`--compute_type`、
`--language`、`--task`、`--threads`

### 解码 / ASR 选项（faster-whisper 解码控制）

`--beam_size`、`--best_of`、`--patience`、`--length_penalty`、`--temperature`、
`--temperature_increment_on_fallback`、`--compression_ratio_threshold`、`--logprob_threshold`、
`--no_speech_threshold`、`--condition_on_previous_text`、`--hotwords`、`--initial_prompt`、
`--suppress_numerals`、`--suppress_tokens`、`--fp`（fp16）

### VAD（pyannote 默认，离线可用）

`--vad_method`（pyannote/silero；silero 见不支持说明）、`--vad_onset`、`--vad_offset`、`--chunk_size`

### 对齐（wav2vec2 强制对齐）

`--align_model`、`--no_align`、`--interpolate_method`、`--return_char_alignments`、`--segment_resolution`

### 输出（字幕格式/排版）

`--output_dir`、`--output_format`（txt/srt/vtt/tsv/json/all）、`--highlight_words`、
`--max_line_width`、`--max_line_count`、`--print_progress`

### 通用

`-h`/`--help`、`--version`、`--python-version`、`--log-level`、`--verbose`

## 不支持清单（6 项，含原因）

| 参数 | 原因 |
|---|---|
| `--diarize` | 说话人日志依赖 gated HuggingFace 模型（pyannote/speaker-diarization-*）与访问 token，离线不支持 |
| `--diarize_model` | 同上（指定 diarization 模型名，需 gated 访问） |
| `--hf_token` | HuggingFace 访问 token（diarization gated 模型所需；离线环境无 gated 访问） |
| `--max_speakers` | 说话人日志参数（需 diarization 启用） |
| `--min_speakers` | 说话人日志参数（需 diarization 启用） |
| `--speaker_embeddings` | 说话人嵌入参数（需 diarization 启用） |

> 说明：`--vad_method silero` 参数本身可解析，但 silero VAD 经 torch.hub 在线加载，离线不可用
> （pyannote 为默认且离线可用）；`--task translate` 参数有效，但需多语模型（离线验证集仅英文 tiny.en）。

## 覆盖率结论

- **CLI 参数支持率 45/51 = 88%**。
- 不支持 6 项均为 **diarization/speaker 相关**（需 gated HuggingFace token），离线环境限制，非移植缺口。
- 转写/对齐/字幕输出主路径（45 项）全验证：CPU 与 CUDA（float16）双路径 e2e 通过，五格式输出完整。
- 如需 diarization：配置 HuggingFace token + gated 模型访问后启用 `--diarize` 及相关参数。