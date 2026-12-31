#!/bin/bash
# r70/go9.sh: the man in the T-shirt, really generated again (go8.sh had joined his old generated files)
cd /home/antiai-aiclub/Projects/sugar-push
TAG=r70c bash scripts/m5/look.sh take S11.6ak6 S11.1k6 2>&1 | grep "rror\|GUARD\|DISK\|JOIN\|Power, whole"
export M5_LOOK=config/m5_look.json; for s in S11.6ak6 S11.1k6; do scripts/m5/capped.sh 12 nice .venv/bin/python scripts/m5/look.py finish $s 2>&1 | tail -1; done
