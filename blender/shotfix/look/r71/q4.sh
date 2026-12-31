#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; timeout 900 bash -c 'until [ -f log/render_logs/m5_look71_films3_power.json ]; do sleep 2; done'; sleep 2
bash scratch/m5_review/r71/run71.sh phone "still s3e" "still s3f" "film f3b,f3c,f3d,f3e --seeds 138"
