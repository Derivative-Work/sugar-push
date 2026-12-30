#!/bin/bash
# q3.sh: test stills of the melt with the couple described anew: the crowd nearer to our own render (arm sc), the two close shots as before (st)
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look
ARM=sc WINDOWS="4467-4483" TAG=m4b1 bash scripts/m5/look.sh stills S8.1 > $O/stills_m4b1.log 2>&1; echo "1 $(date +%T)"
WINDOWS="4689-4705" TAG=m4b2 bash scripts/m5/look.sh stills S8.3 > $O/stills_m4b2.log 2>&1; echo "2 $(date +%T)"
WINDOWS="4850-4866" TAG=m4b3 bash scripts/m5/look.sh stills S8.4 > $O/stills_m4b3.log 2>&1; echo "Q3 done $(date +%T)"
