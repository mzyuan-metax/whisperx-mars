#!/usr/bin/env python3
"""Pure-logic unit tests for whisperX helpers that need no models/network.

Covers: diarize.IntervalTree/Segment, conjunctions, utils (compression_ratio,
format_timestamp, interpolate_nans, make_safe, str2bool/optional_int/optional_float,
exact_div, language tables, get_writer), audio.pad_or_trim, alignment internals
(merge_repeats/merge_words/Point), SubtitlesProcessor (normal_round,
format_timestamp, process_segments).

Usage: python test_pure_logic.py
"""
import sys

def main():
    failed = []
    def check(name, cond):
        print(("OK   " if cond else "FAIL ") + name)
        if not cond:
            failed.append(name)

    # --- diarize.IntervalTree ---
    from whisperx.diarize import IntervalTree, Segment
    it = IntervalTree([(0.0, 2.0, "S1"), (1.5, 4.0, "S2"), (5.0, 6.0, "S1")])
    q = it.query(1.0, 3.0)  # returns [(speaker, overlap_duration), ...]
    check("IntervalTree.query overlaps", any(sp == "S1" for sp, _ in q) and any(sp == "S2" for sp, _ in q))
    check("IntervalTree.query empty region", it.query(100.0, 101.0) == [])
    empty = IntervalTree([])
    check("IntervalTree empty tree", empty.query(0.0, 1.0) == [])
    seg = Segment(0.0, 1.0, "S1")
    check("Segment dataclass", seg.start == 0.0 and seg.end == 1.0 and seg.speaker == "S1")

    # --- conjunctions ---
    from whisperx.conjunctions import get_comma, get_conjunctions
    check("get_comma en", get_comma("en") == ",")
    check("get_comma fallback", get_comma("xx") == ",")
    conj = get_conjunctions("en")
    check("get_conjunctions en", isinstance(conj, (set, list)) and len(conj) > 10 and "and" in conj)

    # --- utils ---
    from whisperx.utils import (compression_ratio, format_timestamp, interpolate_nans,
                                make_safe, str2bool, optional_int, optional_float, exact_div,
                                get_writer, LANGUAGES, PUNKT_LANGUAGES)
    check("compression_ratio", 0.0 < compression_ratio("hello hello hello world") < 2.0)
    check("format_timestamp", format_timestamp(3671.5) == "01:01:11.500")
    import numpy as np
    import pandas as pd
    interp = interpolate_nans(pd.Series([1.0, np.nan, 3.0]), method="nearest")
    check("interpolate_nans nearest", not interp.isna().any() and interp.iloc[1] == 1.0)
    interp_l = interpolate_nans(pd.Series([0.0, np.nan, 2.0]), method="linear")
    check("interpolate_nans linear", abs(interp_l.iloc[1] - 1.0) < 1e-9)
    check("make_safe", isinstance(make_safe("a/b:c"), str))
    check("str2bool True/False", str2bool("True") is True and str2bool("False") is False)
    check("optional_int", optional_int("None") is None and optional_int("5") == 5)
    check("optional_float", optional_float("None") is None and optional_float("1.5") == 1.5)
    check("exact_div", exact_div(10, 2) == 5)
    check("LANGUAGES table", len(LANGUAGES) > 90 and "en" in LANGUAGES)
    check("PUNKT_LANGUAGES table", isinstance(PUNKT_LANGUAGES, dict) and len(PUNKT_LANGUAGES) > 0)
    check("get_writer(json)", get_writer("json", "/tmp") is not None)

    # --- audio.pad_or_trim ---
    from whisperx.audio import pad_or_trim, N_SAMPLES
    out = pad_or_trim(np.zeros(1000, dtype=np.float32))
    check("pad_or_trim pads to N_SAMPLES", out.shape == (N_SAMPLES,))
    out2 = pad_or_trim(np.zeros(N_SAMPLES + 5000, dtype=np.float32))
    check("pad_or_trim trims to N_SAMPLES", out2.shape == (N_SAMPLES,))

    # --- alignment internals ---
    from whisperx.alignment import merge_words, merge_repeats, Point
    path = [Point(0, 0, 0.9), Point(0, 1, 0.8), Point(1, 2, 0.7), Point(1, 3, 0.6)]
    merged = merge_repeats(path, "aab")
    check("merge_repeats", len(merged) >= 1)
    words = merge_words(merged)
    check("merge_words", isinstance(words, list))
    check("alignment Point dataclass", Point(0, 0, 0.5).token_index == 0)

    # --- SubtitlesProcessor ---
    from whisperx.SubtitlesProcessor import SubtitlesProcessor, normal_round, format_timestamp as sp_ft
    check("normal_round", normal_round(2.5) == 3 and normal_round(2.4) == 2)
    check("SubtitlesProcessor.format_timestamp", sp_ft(61.5) == "00:01:01,500")
    segs = [
        {"start": 0.0, "end": 2.0, "text": "hello world",
         "words": [{"word": "hello"}, {"word": "world"}]},
        {"start": 2.0, "end": 4.0, "text": "second line",
         "words": [{"word": "second"}, {"word": "line"}]},
    ]
    sp = SubtitlesProcessor(segs, "en")
    subs = sp.process_segments()
    check("SubtitlesProcessor.process_segments", isinstance(subs, list) and len(subs) >= 2)
    check("SubtitlesProcessor word timestamps filled",
          all("start" in w and "end" in w for w in segs[0]["words"]))

    print("RESULT:", "passed" if not failed else f"failed: {failed}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()