#!/bin/bash
# go11.sh: after go10.sh: the joined hands' stills, two strengths
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=sf69 ARM=sf bash scripts/m5/look.sh stills S12.3h 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
TAG=st69 ARM=st WINDOWS="7418-7434 7594-7610" bash scripts/m5/look.sh stills S12.3h 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
