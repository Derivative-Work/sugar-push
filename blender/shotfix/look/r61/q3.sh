#!/bin/bash
# q3.sh: stills again where the first were wrong: a cap instead of hair, too bare clothes, an instrument, buildings on the floor; and the freer arm for the drifting faces
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; until grep -q "Power, whole" $O/stills_c2c.log; do sleep 3; done
S() { TAG=$1 bash scripts/m5/look.sh stills "${@:2}" > $O/stills_$1.log 2>&1; }
SEED=138 S c2d S6.3 S6.6 S6.7
SEED=138 WINDOWS="3974-3990" S c2e S6.9
ARM=sf S c2f S6.3
ARM=sf WINDOWS="3974-3990" S c2g S6.9
ARM=sf WINDOWS="3203-3219" S c2h S6.2
ARM=st S c2i S6.2c
ARM=sf S c2j S6.8
echo "Q3 done $(date +%T)"
