#!/bin/bash
# again.sh: the melt once more from the approved take's frames (kept in clean/S8.3_onehead), after a change to its settings
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json; O=renders/m5/look; n=$(ls -d $O/old/S8.3_melt* 2>/dev/null | wc -l)
.venv/bin/python scripts/m5/look_cuts.py > /dev/null; mkdir -p $O/old; mv $O/final/S8.3 $O/old/S8.3_melt$((n + 1)); mv $O/clean/S8.3_onehead $O/final/S8.3; scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py melt S8.3 2>&1 | tail -2
