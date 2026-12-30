#!/bin/bash
# chain3.sh: what chain2.sh left (stopped by hand after S11.3ak6): the other cuts prepared one after another (12 GB cage), then every cut's stills
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json
M="S11.1k0 S11.1k6 S11.2k5 S11.2k4 S11.3k3 S11.6ak2 S11.6ak6 S11.8"; F="S11.3ak5 S11.3ak0 S11.3ak4 S11.3ak6 S11.5 S11.6 S11.8a"; C="S11.4 S11.7 S11.7a"
for s in S11.5 S11.6 S11.8a $C ${M#* }; do t=$(date +%s); scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s > renders/m5/look68/prep_$s.log 2>&1 && echo "PREP OK $s $(( $(date +%s) - t )) s" || { echo "PREP FAIL $s"; tail -n 2 renders/m5/look68/prep_$s.log; }; done
export TAG=r68; ARM=sf bash scripts/m5/look.sh stills S11.1k0 $F > renders/m5/look68/stills_sf.log 2>&1; ARM=st bash scripts/m5/look.sh stills $M > renders/m5/look68/stills_st.log 2>&1; ARM=sc bash scripts/m5/look.sh stills $C > renders/m5/look68/stills_sc.log 2>&1
grep -h "rror\|GUARD\|Power, whole" renders/m5/look68/stills_s?.log | cut -c1-200; ls -d renders/m5/look/out/S11* | wc -l
