#!/bin/bash
P=/home/antiai-aiclub/Projects/sugar-push; cd /home/antiai-aiclub/Code/music-deslop
/usr/bin/time -v uv run --frozen python -m postfilter.infer --in $P/audio/track/sugar-push-master-2026-12-31.wav --out $P/audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav --ckpt ../music-deslop-data/release/m6f_10k.safetensors --source suno > $P/log/render_logs/m5_master3_postfilter.log 2>&1; echo "DESLOP rc $?"
