#!/bin/bash
# redo1.sh: after chain3.sh: the stills to do again, and the slip's wrong man
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Power, whole run" renders/m5/look68/stills_sc.log 2>/dev/null; do sleep 5; done; sleep 4
bash scratch/m5_review/r68/redo.sh m5_look68_redo1 S11.3kc:6463:sf:139:d S11.6:6674:sf:138 S11.6:6674:sf:140 S11.5:6593:sf:140 S11.8a:7056:sf:140 S11.1k6:6311:st:140 S11.1k6:6335:st:140 S11.2k4:6392:sf:139 S11.2k4:6416:sf:139 > renders/m5/look68/redo1.log 2>&1; tail -3 renders/m5/look68/redo1.log | cut -c1-300
