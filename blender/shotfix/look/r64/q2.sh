#!/bin/bash
# q2.sh: laid out, prepared, the first stills
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; S="S9.1 S9.2 S9.3 S9.4 S9.5 S9.6 S9.7 S9.8 S9.9"
.venv/bin/python scratch/m5_review/r64/asm.py || exit 1
for s in $S; do .venv/bin/python scripts/m5/look.py prep $s > $O/prep_$s.log 2>&1 && echo "P OK $s" || { echo "P FAIL $s"; tail -3 $O/prep_$s.log; exit 1; }; done
ARM=st TAG=b5a bash scripts/m5/look.sh stills S9.1 S9.6 S9.8 S9.9 > $O/stills_b5a.log 2>&1; ARM=sf TAG=b5b bash scripts/m5/look.sh stills S9.3 S9.4 > $O/stills_b5b.log 2>&1; ARM=sc TAG=b5c bash scripts/m5/look.sh stills S9.2 S9.5 S9.7 > $O/stills_b5c.log 2>&1
grep -h "Power, whole\|rror" $O/stills_b5?.log | cut -c1-200; for x in $S; do echo "$x $(ls -d $O/out/${x}t_* 2>/dev/null | wc -l)"; done; echo "Q2 done $(date +%T)"
