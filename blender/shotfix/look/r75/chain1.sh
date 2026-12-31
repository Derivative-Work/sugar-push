#!/bin/bash
# chain1.sh: when S4.5a's plain render and rings are done: its light, prep, and the stills with seeds 138 and 139
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75
until [ -f log/render_logs/m5_look75_plain_power.json ]; do sleep 3; done
[ $(ls $O/plain/codex/S4.5a | wc -l) = 120 ] && [ $(ls $O/rings/lit/S4.5a | wc -l) -gt 0 ] || { echo "plain or rings missing"; exit 1; }
mkdir -p $O/light/S4.5a && ln $O/plain/codex/S4.5a/*.png $O/light/S4.5a/ && .venv/bin/python scripts/m5/look_cuts.py > /dev/null && .venv/bin/python scripts/m5/look.py prep S4.5a || exit 1
echo "PREP OK $(date +%T)"
for s in 138 139; do SEED=$s TAG=s$s scripts/m5/look.sh stills S4.5a; done; echo "STILLS DONE $(date +%T)"
