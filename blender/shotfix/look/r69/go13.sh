#!/bin/bash
# go13.sh: after the wide's full pass: the joined hands' stills on the lit guide, their set, the take
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=lit69 ARM=st bash scripts/m5/look.sh stills S12.3m 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
M5_LOOK=config/m5_look.json nice .venv/bin/python scripts/m5/look.py set S12.3m 2>&1 | tail -n 1 | cut -c1-150
TAG=lit69 bash scripts/m5/look.sh take S12.3m 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole\|m5l5"
