#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; timeout 900 bash -c 'until [ -f log/render_logs/m5_look71_films2_power.json ]; do sleep 2; done'; sleep 2
bash scratch/m5_review/r71/run71.sh films3 "film f2a,f2b,f1a,f1b,f3a,f6a --seeds 138" "film f2a,f1a,f1b,f3a,f6a --seeds 139"
