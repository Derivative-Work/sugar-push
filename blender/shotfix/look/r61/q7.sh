#!/bin/bash
# q7.sh: after q6: S6.2c again on its guide with the hall's dark floor
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look
TAG=c2m bash scripts/m5/look.sh stills S6.2c > $O/stills_c2m.log 2>&1
.venv/bin/python scripts/m5/look.py set S6.2c; TAG=c2b bash scripts/m5/look.sh take S6.2c > $O/take_c2b.log 2>&1
scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish S6.2c > $O/finish_S6.2c.log 2>&1; echo "Q7 done $(date +%T)"
