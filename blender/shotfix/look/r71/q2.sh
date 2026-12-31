#!/bin/bash
# waits for the run before it (its last line), then round 2
cd /home/antiai-aiclub/Projects/sugar-push; timeout 900 bash -c 'until [ -f log/render_logs/m5_look71_stills1_power.json ]; do sleep 2; done'; sleep 2
bash scratch/m5_review/r71/run71.sh films2 "film f2a,f2b --seeds 138" "still s1c,s3c" "still s3d"
