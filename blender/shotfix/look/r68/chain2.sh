#!/bin/bash
# chain2.sh: after q1c.sh: the pieces laid out, prepared one after another (12 GB cage), then their stills: people st, the hall from above sc, objects and hands close up sf
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Power, whole run" renders/m5/look68/q1c.log 2>/dev/null; do sleep 5; done; sleep 5; export M5_LOOK=config/m5_look.json
HEAVY=1 bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look68_drift 'LANES=2 CAGE_LOG=renders/m5/look68/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r68/q1d.sh d' > renders/m5/look68/q1d.log 2>&1"; grep "J " renders/m5/look68/q1d.log
.venv/bin/python scratch/m5_review/r68/asm.py > renders/m5/look68/asm.log 2>&1 || { echo "ASM failed"; tail -n 2 renders/m5/look68/asm.log; exit 1; }
M="S11.1k0 S11.1k6 S11.2k5 S11.2k4 S11.3k3 S11.6ak2 S11.6ak6 S11.8"; F="S11.3ak5 S11.3ak0 S11.3ak4 S11.3ak6 S11.5 S11.6 S11.8a"; C="S11.4 S11.7 S11.7a"
for s in S11.1k0 $F $C ${M#* }; do t=$(date +%s); scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s > renders/m5/look68/prep_$s.log 2>&1 && echo "PREP OK $s $(( $(date +%s) - t )) s" || { echo "PREP FAIL $s"; tail -n 2 renders/m5/look68/prep_$s.log; }; done
export TAG=r68; ARM=sf bash scripts/m5/look.sh stills S11.1k0 $F > renders/m5/look68/stills_sf.log 2>&1; ARM=st bash scripts/m5/look.sh stills $M > renders/m5/look68/stills_st.log 2>&1; ARM=sc bash scripts/m5/look.sh stills $C > renders/m5/look68/stills_sc.log 2>&1
grep -h "rror\|GUARD\|Power, whole" renders/m5/look68/stills_s?.log | cut -c1-200; ls -d renders/m5/look/out/S11* | wc -l
