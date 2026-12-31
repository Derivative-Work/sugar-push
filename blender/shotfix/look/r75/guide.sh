#!/bin/bash
# guide.sh: S4.5a's guide render (64 samples, as look_render.sh's), in two halves at a time, then in one folder where look.py looks for it
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75/guide; mkdir -p $O
h() { scratch/m5_review/r75/prev.sh guide/$1 64 $2 > $O/$1.log 2>&1 && echo "RENDER OK $1" || echo "RENDER FAIL $1"; }
h a 1796-1855 & sleep 12; h b 1856-1915 & wait
D=renders/m5/look/render/S4.5a; mkdir -p $D/codex/S4.5a && ln $O/a/codex/S4.5a/*.png $O/b/codex/S4.5a/*.png $D/codex/S4.5a/ && ls $D/codex/S4.5a | wc -l
