#!/bin/bash
# upload.sh: the files of renders/release/ into the DRAFT release v1.0 (private repository; not published), two at a time, small ones first; again for any that fail
cd /home/antiai-aiclub/Projects/sugar-push/renders/release; R=Derivative-Work/sugar-push
up(){ for k in 1 2 3; do gh release upload v1.0 "$1" -R $R --clobber > /dev/null 2>&1 && { echo "UP $1 $(date +%T)"; return 0; }; sleep 5; done; echo "FAILED $1"; return 1; }; export -f up; export R
ls -S -r | xargs -P 2 -I{} bash -c 'up "{}"'; echo "UPLOAD DONE $(date +%T)"
