#!/bin/bash
# look3_run.sh <look3.py arguments of run> ... : one or more "run" calls of scripts/m5/look3.py (each argument is one call's arguments), ComfyUI up before and down after, as
# r48/endvid_run2.sh: every 15 s it asks whether another project works again, and after two busy answers in a row it stops our own job and ComfyUI by PID (exit 3). Takes that exist are
# skipped, so the same call goes on where it stopped. A shot whose inputs aren't here yet is waited for up to 3 h. Through scripts/power_run.sh.
cd /home/antiai-aiclub/Projects/sugar-push; W=$PWD/scratch/m5_review/r42_s7/waitidle_ia.sh
busy() { (cd / && bash $W now 0 2>/dev/null) | grep -v 'wait_idle.sh' | while read -r l; do p=$(grep -o '[0-9]\+' <<< "$l" | head -n 1)
  c=$(readlink /proc/$p/cwd 2>/dev/null) || continue; case "$c" in */Projects/sugar-push*) ;; *) echo "$l";; esac; done; }
# HEAVY=1 (human interventions 122: light CPU work in Ignore All may go on beside us): only heavy work of another project counts: its Blender, its ComfyUI, its process on the GPU with 300 MiB or more, a Remotion
# render older than two minutes.
if [ -n "$HEAVY" ]; then busy() {
  for p in $(pgrep -x blender; pgrep -f "ComfyUI/main.py"; pgrep -f "remotion render"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' '$2 >= 300 {print $1}'); do
    c=$(readlink /proc/$p/cwd 2>/dev/null) || continue; case "$c" in */Projects/sugar-push*) continue;; esac
    a=$(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | cut -c1-110); case "$a" in *"remotion render"*) [ "$(ps -o etimes= -p $p 2>/dev/null | tr -d ' ')" -ge 120 ] 2>/dev/null || continue;; *pgrep*) continue;; esac
    echo "$p $a ($c)"; done | sort -u; }; fi
b=$(busy); [ -n "$b" ] && { echo "LOOK3 BUSY before the start: $b"; exit 3; }
[ $(df -BG --output=avail ~ | tail -n 1 | tr -dc 0-9) -lt 32 ] && { echo "LOOK3 DISK"; exit 4; }
trap 'bash scripts/m4/comfy_down.sh' EXIT
bash scripts/m4/comfy_up.sh m5look3 || exit 1
rc=0
for a in "$@"; do
  .venv/bin/python -I ${LOOK3:-scripts/m5/look3.py} $a & J=$!; q=0; s=0
  while kill -0 $J 2>/dev/null; do sleep 15; b=$(busy); if [ -n "$b" ]; then q=$((q+1)); else q=0; fi
    [ $q -ge 2 ] && { echo "LOOK3 STOP: another project works again: $b"; kill $J; s=1; break; }; done
  wait $J; r=$?; [ $s = 1 ] && exit 3; [ $r != 0 ] && { echo "LOOK3 failed: $a ($r)"; rc=$r; }
done
echo "LOOK3 done rc $rc"; exit $rc
