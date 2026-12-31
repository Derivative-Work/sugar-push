#!/bin/bash
# go10.sh: after go9.sh: a still on the turn of S12.1 (7103), its hands from our render; then its take again
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json; O=renders/m5/look G=assets/gen/m5/look V=$O/old/S12.1_lump; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=turn69 ARM=sc WINDOWS="7103-7119" bash scripts/m5/look.sh stills S12.1 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
cp $O/out/S12.1t_sc_s139/7111.png $V/still_7111_from7103.png; cp $V/still_7111.png $O/out/S12.1t_sc_s139/7111.png
mv $O/set/S12.1_raw $V/set_raw; mv $O/set/S12.1_room $V/set_room; mv $O/out/S12.1_set $V/out_set; mv $O/out/S12.1t_d_s139 $V/out_d; mv $O/out/S12.1t_d_s139_hd $V/out_d_hd; mv $O/final/S12.1 $V/final; mv $G/S12.1_7079-7159_d_s139.mp4 $V/
nice .venv/bin/python scripts/m5/look.py set S12.1 2>&1 | tail -n 1 | cut -c1-150
TAG=turn69 bash scripts/m5/look.sh take S12.1 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
