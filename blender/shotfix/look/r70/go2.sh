#!/bin/bash
# r70/go2.sh: after go1.sh: her at the coat stand (its light had been missing), and the door's take
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
nice .venv/bin/python scripts/m5/look.py set S1.1 2>&1 | tail -n 1 | cut -c1-150
TAG=r70b ARM=st bash scripts/m5/look.sh stills S1.3 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
TAG=r70 bash scripts/m5/look.sh take S1.1 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
