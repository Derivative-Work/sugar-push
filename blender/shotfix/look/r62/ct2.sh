#!/bin/bash
bash scratch/m5_review/r62/ph.sh 4306,4330 renders/m5/look62/t/ph4 --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/v3/couple_codex.blend --traced 48 &
bash scratch/m5_review/r62/ct.sh scratch/m5_review/r62/ct2one.txt; wait; bash scratch/m5_review/r62/ct.sh scratch/m5_review/r62/ct2two.txt
