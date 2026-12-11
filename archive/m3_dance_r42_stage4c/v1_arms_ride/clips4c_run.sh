#!/bin/bash
# stage 4c: R1's and R2's wide clips, each once its body dump is written (clip4c.sh takes the launch lock and blgate itself)
cd /home/antiai-aiclub/Projects/sugar-push/scratch/m3_dance/r42
for v in R1 R2; do
  until [ -s out/body3u_QH8d_${v}_lead2_follow3_60.npz ] && grep -q "WROTE" logs/body3u_QH8d_$v.log 2>/dev/null; do sleep 10; done
  case $v in R1) L="R1: his lean from hips and spine, his feet as danced";; R2) L="R2: a smaller lean and his steps 10 cm toward her";; esac
  env SKINPUSH=/home/antiai-aiclub/Projects/sugar-push/scratch/m3_dance/r42/cfg/skinpush3y_follow3.json OPAQUE_SKIN=lead2,follow3 SHADOW4A=samples=64,jitter=1 ./clip4c.sh QH8d_$v reach4c_wide QH8d_${v}_wide3m_60_halfspeed_1225_1320 1225 1320 wide "$L"
done
echo CLIPS4C_DONE
