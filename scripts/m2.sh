#!/usr/bin/env bash
# M2 in one command: the timing map, the shot times, the SRTs and the review video, from the draft.
# Rerun after the human's repaints and re-recorded instructor (human interventions 7), or any change to
# lyrics/as_sung.txt, config/timing.json or config/shot_cues.json. WhisperX alignment needs the GPU for a few seconds.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export NLTK_DATA=$PWD/.venv/nltk_data
.venv/bin/python -I scripts/timing_map.py > timing/timing_map.log 2>&1 || { tail -20 timing/timing_map.log; exit 1; }
grep -v -i -e 'warning' -e mel_basis -e torchcodec timing/timing_map.log | grep -E '^(segment|gaps|[0-9]+ beats|events|count-in)' || true
.venv/bin/python -I scripts/shot_times.py > timing/shot_times.log
tail -3 timing/shot_times.log
.venv/bin/python -I scripts/export_srt.py
.venv/bin/python -I scripts/m2_review.py
