#!/bin/bash
# q3.sh: the ring of S9.8 (one picture, everybody stands still), then the second round of stills
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look L=renders/m5/look64; mkdir -p $L/rings; o=$L/rings/S9.8_1
scripts/power_run.sh m5_look64_ring98 "LANES=1 CAGE_LOG=$L/cage.log scripts/m5/capped.sh 22 blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r58/look58_ring.json --waves clone_ --wear codex:scratch/codex/look55/s9b/couple_codex.blend --hands scratch/m5_review/r64/hands_S9.8.json --rings config/m5_rings.json --ringpass 1 --traced 64 --what shot --shot S9.8 --frames 5538-5538 --out $o" > $o.log 2>&1; find $o -name "*.png" | head; grep "Power, whole" $o.log | cut -c1-200
ARM=sf TAG=b6a bash scripts/m5/look.sh stills S9.1 S9.6 > $O/stills_b6a.log 2>&1; ARM=sf SEED=140 TAG=b6b bash scripts/m5/look.sh stills S9.3 > $O/stills_b6b.log 2>&1; WINDOWS="5053-5069 5108-5124" ARM=st TAG=b6c bash scripts/m5/look.sh stills S9.2 > $O/stills_b6c.log 2>&1
WINDOWS="5295-5311 5329-5345" ARM=st TAG=b6d bash scripts/m5/look.sh stills S9.5 > $O/stills_b6d.log 2>&1; WINDOWS="5343-5359" ARM=sc TAG=b6e bash scripts/m5/look.sh stills S9.5 > $O/stills_b6e.log 2>&1
grep -h "Power, whole\|rror" $O/stills_b6?.log | cut -c1-200; echo "Q3 done $(date +%T)"
