#!/bin/bash
# r70/go5.sh: after go4.sh: the man in the T-shirt with real hair and skin (human interventions 155): looser stills, two seeds
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=hair139 ARM=sf SEED=139 bash scripts/m5/look.sh stills S11.6ak6 S11.1k6 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
TAG=hair140 ARM=sf SEED=140 bash scripts/m5/look.sh stills S11.6ak6 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
