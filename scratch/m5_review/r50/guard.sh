#!/bin/bash
# guard.sh '<command>' : runs it, asking every 15 s whether another project works again; after two busy answers in a row it stops our own command's process group by PID (exit 3)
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
b=$(busy); [ -n "$b" ] && { echo "GUARD BUSY before the start: $b"; exit 3; }
setsid bash -c "$1" & J=$!; q=0
while kill -0 $J 2>/dev/null; do sleep 15; b=$(busy); if [ -n "$b" ]; then q=$((q+1)); else q=0; fi
  [ $q -ge 2 ] && { echo "GUARD STOP: another project works again: $b"; kill -TERM -- -$J; exit 3; }; done
wait $J
