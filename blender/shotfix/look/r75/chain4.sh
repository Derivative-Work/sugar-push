#!/bin/bash
# chain4.sh: S4.5a's second take: set, take, finish (after the first still is chosen: config "seeds" and "fix")
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75
[ -d renders/m5/look/set/S4.5a_room ] || { .venv/bin/python scripts/m5/look_cuts.py > /dev/null && .venv/bin/python scripts/m5/look.py set S4.5a; } || exit 1
TAG=t2 SEED=${1:-139} scripts/m5/look.sh take S4.5a
.venv/bin/python scripts/m5/look.py finish S4.5a && ls renders/m5/look/final/S4.5a | wc -l && echo "TAKE2 DONE $(date +%T)"
