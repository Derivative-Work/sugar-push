#!/bin/bash
# r70/codex_bridge.sh: Codex's own version of the bridge (human interventions 155), shut in scratch/codex/look55, in a memory cage of 10 GB, for at most four hours
cd /home/antiai-aiclub/Projects/sugar-push; LANES=1 CAGE_LOG=renders/m5/look70/codex_cage.log scripts/m5/capped.sh 10 timeout -k 30 14400 bash scratch/codex/run_codex.sh m5_04_bridge "$PWD/scratch/codex/look55/bridge/BRIEF.md"; ls scratch/codex/look55/bridge/out | head -20; ls scratch/codex/look55/bridge/out/frames 2>/dev/null | wc -l; tail -3 scratch/codex/m5_04_bridge_err.txt | cut -c1-300
