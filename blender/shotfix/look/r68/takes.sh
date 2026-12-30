#!/bin/bash
# takes.sh: the final chorus's takes: first the slip's three small ones, then every cut's
cd /home/antiai-aiclub/Projects/sugar-push; bash scratch/m5_review/r68/drift.sh try > renders/m5/look68/slip_try.log 2>&1; tail -1 renders/m5/look68/slip_try.log | cut -c1-200; sleep 3
TAG=r68 bash scripts/m5/look.sh take S11.1k0 S11.1k6 S11.2k5 S11.2k4 S11.3ak5 S11.3ak0 S11.3ak4 S11.3ak6 S11.4 S11.5 S11.6 S11.6ak2 S11.6ak6 S11.7 S11.7a S11.8 S11.8a > renders/m5/look68/takes.log 2>&1; tail -1 renders/m5/look68/takes.log | cut -c1-300
