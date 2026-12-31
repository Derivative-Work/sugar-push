#!/bin/bash
# pop.sh: the pop-up at 1:02 higher, clear of his head: slice 1's text layer again, the second piece again (then roughg.sh joins)
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75/old/g_first; R=renders/m5/look/reel; mkdir -p $O
mv renders/m5/animatic/overlays_full/slice1_overlay.mov $O/; mv $R/rough_g.mp4 renders/m5/look75/audit_g $O/; mv $R/rough_parts/rough_g/1078-2396.mp4 $O/
bash scratch/m5_review/r71/overlays_full.sh slice1 && exec scratch/m5_review/r75/roughg.sh
