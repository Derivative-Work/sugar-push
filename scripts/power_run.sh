#!/usr/bin/env bash
# A heavy run (a ComfyUI batch, Blender renders or a round of the rig's windows, a Remotion render, WhisperX, the
# post-filter) with GPU and UPS power logged every 1 s (scripts/power_lib.sh, after Ration Your RAM and Twelve Months),
# and RAM, swap and VRAM every 2 s into log/render_logs/<name>_mem.log. Each command is a stage, run in order with
# bash -c from the directory this is called from; a stage that fails (or is stopped by PID) ends the run, and the
# logging still stops and sums up. The production log quotes the "Power, whole run" line.
# Runs that overlap share one machine, so a round of parallel windows is one run here, not one per window.
# A name is used once: the run refuses if any log/render_logs/<name>_* file exists (nothing is overwritten).
# Usage: scripts/power_run.sh <name> '<command>' ['<command>' ...]
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
name=$1; shift
POWER_NAME=$name
. "$here/power_lib.sh"
if compgen -G "$POWER_DIR/${name}_*" > /dev/null; then
  echo "power_run.sh: $POWER_DIR/${name}_* exists; pick a new name" >&2; exit 2
fi
mkdir -p "$POWER_DIR"
MEM="$POWER_DIR/${name}_mem.log"
power_start "$name"
(
  echo "time avail_mb swap_used_mb vram_mb" > "$MEM"
  while true; do
    echo "$(date +%T) $(awk '/MemAvailable/ {a=int($2/1024)} /SwapTotal/ {t=$2} /SwapFree/ {f=$2} END {print a, int((t-f)/1024)}' /proc/meminfo) $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)" >> "$MEM"
    sleep 2
  done
) &
SAMPLER=$!
status=0
for stage in "$@"; do
  echo "=== $(date +%T) $stage"
  power_stage_begin
  bash -c "$stage"; status=$?
  power_stage_end "$stage"
  [ "$status" -ne 0 ] && { echo "Stopped at this stage (exit $status)"; break; }
done
kill "$SAMPLER" 2>/dev/null; wait "$SAMPLER" 2>/dev/null
awk 'NR>1 { if (min=="" || $2<min) min=$2; if ($3>swap) swap=$3; if ($4>vram) vram=$4 }
     END { printf "Memory: lowest available %.1f GB, peak swap %.1f GB, peak VRAM %.1f GB\n", min/1024, swap/1024, vram/1024 }' "$MEM"
power_stop "$name"
exit "$status"
