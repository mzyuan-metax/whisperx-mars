# whisperX Mars — 函数 API 覆盖清单

> 验证方式：`mars/scripts/list_api.py`（API 面内省，真机 venv-whisperx）+ `mars/tests/`
> 实测（test_imports / test_transcribe / test_alignment / test_vad / test_cli / test_pure_logic）。
> **四态（§5A）**：支持 ✅ / 不支持 ❌ / 初判不支持 ⏳ / 转支持 ⬆️。覆盖率 =（支持 + 转支持）/
> （支持 + 转支持 + 不支持），「初判不支持」不计入分母。上游 whisperX 3.8.6 公共 API 共 **64** 项。
> 逐项不支持登记与解除条件见 `mars/docs/KNOWN-ISSUES.md`；版本移植记录见 `mars/docs/PORT-HISTORY.md`。

## 总览

- **API 总数 64**（15 个模块）；**支持 60 / 不支持 4**；**覆盖率 60/64 = 94%**。
- 不支持 4 项均为离线环境限制（diarization 需 gated HuggingFace 模型与 token ×3、silero VAD 需 torch.hub 在线 ×1），非移植缺口。
- 实测验证：imports 16/16、transcribe（CPU/CUDA 文本正确）、alignment（词级时间戳）、VAD（pyannote 离线）、CLI e2e、纯逻辑单测全过。

## 支持清单（60 项，按模块）

### whisperx（顶层 lazy API，7 项）

| API | 验证 |
|---|---|
| `load_model` | ✓ transcribe（CPU/CUDA tiny.en） |
| `load_audio` | ✓ test_audio（jfk.wav 11s 16k + 重采样 + mel） |
| `load_align_model` | ✓ alignment（wav2vec2-base-960h HF 本地目录） |
| `align` | ✓ 词级时间戳（单调、score∈[0,1]） |
| `setup_logging` / `get_logger` | ✓ 日志配置 |
| `assign_word_speakers` | ✗ 见不支持（diarize 门控） |

### whisperx.asr（4 项）

`FasterWhisperPipeline`（✓ transcribe 链路）、`WhisperModel`（✓ ct2-mars 后端加载）、
`load_model`（✓ 全参数签名）、`find_numeral_symbol_tokens`（✓ 纯逻辑）。

### whisperx.alignment（8 项）

`align`（✓）、`load_align_model`（✓）、`backtrack`/`get_trellis`/`merge_repeats`/`merge_words`（✓ CTC 对齐核心，纯逻辑单测）、
`Point`/`Segment`（✓ 数据类）。

### whisperx.audio（3 项）

`load_audio`（✓ ffmpeg 解码 + 重采样）、`log_mel_spectrogram`（✓ mel (80,3000)）、`pad_or_trim`（✓）。

### whisperx.diarize（4 项）

`IntervalTree`（✓ 纯逻辑单测，O(log n) 重叠查询）、`Segment`（✓ 数据类）；
`DiarizationPipeline` / `assign_word_speakers` ✗ 见不支持（gated HF）。

### whisperx.transcribe（1 项）

`transcribe_task`（✓ CLI e2e 调用）。

### whisperx.utils（17 项）

写出器 `WriteJSON`/`WriteSRT`/`WriteVTT`/`WriteTSV`/`WriteTXT`/`WriteAudacity`/`SubtitlesWriter`/`ResultWriter`/`get_writer`
（✓ CLI 五格式输出实测）；工具 `format_timestamp`/`interpolate_nans`/`exact_div`/`compression_ratio`/`make_safe`/
`optional_float`/`optional_int`/`str2bool`（✓ 纯逻辑单测）。

### whisperx.log_utils（2 项） / whisperx.SubtitlesProcessor（3 项） / whisperx.schema（7 项） / whisperx.conjunctions（2 项）

`get_logger`/`setup_logging`（✓）；`SubtitlesProcessor`/`format_timestamp`/`normal_round`（✓ 单测）；
schema 数据类 `TranscriptionResult`/`AlignedTranscriptionResult`/`SegmentData`/`SingleSegment`/`SingleAlignedSegment`/
`SingleWordSegment`/`SingleCharSegment`（✓ 结构验证）；`get_comma`/`get_conjunctions`（✓ 单测）。

### whisperx.vads（3 项）

`vads.vad.Vad`（✓ 基类）、`vads.pyannote.Pyannote`/`Binarize`/`VoiceActivitySegmentation`/`load_vad_model`
（✓ pyannote VAD 离线实测，仓内自带权重，1 段/10.68s 语音）；`vads.silero.Silero` ✗ 见不支持。

## 不支持清单（4 项，含原因）

| API | 原因 |
|---|---|
| `whisperx.assign_word_speakers`（顶层） | 说话人日志依赖 gated HuggingFace 模型（pyannote/speaker-diarization-*）与访问 token，离线环境不支持 |
| `whisperx.diarize.assign_word_speakers` | 同上（同一函数的模块级入口） |
| `whisperx.diarize.DiarizationPipeline` | 同上（gated HF 模型 + token） |
| `whisperx.vads.silero.Silero` | silero VAD 经 `torch.hub.load('snakers4/silero-vad')` 在线加载，离线环境无缓存不可用（pyannote VAD 为默认且离线可用） |

## 覆盖率结论

- **函数 API 支持率 60/64 = 94%**。
- 不支持 4 项均为**离线环境限制**（diarization gated HF ×3、silero torch.hub 在线 ×1），非移植/硬件缺口；
  pyannote VAD（默认）离线可用，转写/对齐/CLI 主路径全验证。
- 如需 diarize/silero：配置 HuggingFace token + 联网获取 gated 模型 / silero 权重缓存后启用。