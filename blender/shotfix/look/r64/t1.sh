#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look64/${T1:-t2}; I="bash scratch/m5_review/r64/i.sh"; O="--look51 scratch/m5_review/r64/look64_out.json --traced 64" K="--look51 scratch/m5_review/r64/look64_dark.json --traced 64"
$I street S9.1 S9.1 5010-5010 $T/S9.1 $O --waves clone_
$I horizon S9.3 S9.3 5133-5133 $T/S9.3 $O
#$I field S9.4 S9.4 5214-5214 $T/S9.4 $O
$I face S9.6 S9.6 5380-5380 $T/S9.6 $K
$I cut S9.2 S9.2 5100-5100 $T/S9.2 --look51 scratch/m5_review/r56/look56_clear.json --traced 64 --waves clone_ --wear codex:scratch/codex/look55/s9/couple_codex.blend
