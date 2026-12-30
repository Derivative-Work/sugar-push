#!/bin/bash
# q11t.sh: the new lead's hair as short coils: four frames; after q8t (before the feet)
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look61/coils_test$2; mkdir -p $T
HEAVY=1 scripts/power_run.sh m5_look61_coils_t$2 "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'for x in \"S6.9 3950,3974\" \"S6.3 3400,3424\"; do set -- \$x; blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --coils lead1 --traced 64 --what shot --shot \$1 --frames \$2 --out $T/\$1 > $T/\$1.log 2>&1; done'"; echo "Q11T$2 done $(date +%T)"
