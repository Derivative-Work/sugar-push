# GPU and UPS power logging for heavy runs, after Ration Your RAM and Twelve Months (same author, MIT; read only there).
# The GPU through nvidia-smi (utilization, memory, power) and the UPS through scripts/ups_log.py (apcupsd on the VM host,
# 192.168.122.1: the whole machine's draw, other projects' work included), both every 1 s, from a few seconds before
# the work to a few after, into log/render_logs/<name>_gpu.csv and <name>_ups.csv; stage times into <name>_stages.tsv;
# the energy and peaks into <name>_power.json (scripts/power_summary.py). Sourced by scripts/power_run.sh.
# Paths are absolute, so it works from any directory (the rig's scratch folders included).
# Usage: POWER_NAME=<name>; power_start <name>; power_stage_begin; ...; power_stage_end '<stage>'; power_stop <name>

POWER_REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
POWER_DIR="$POWER_REPO/log/render_logs"
POWER_LEAD_S=3

power_start() {
  mkdir -p "$POWER_DIR"
  printf 'start\tend\tstage\n' > "$POWER_DIR/$1_stages.tsv"
  nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,power.draw --format=csv -l 1 \
    >> "$POWER_DIR/$1_gpu.csv" 2>/dev/null &
  POWER_GPU_PID=$!
  python3 -I "$POWER_REPO/scripts/ups_log.py" -o "$POWER_DIR/$1_ups.csv" 2>/dev/null &
  POWER_UPS_PID=$!
  sleep "$POWER_LEAD_S"
}

power_stage_begin() { POWER_STAGE_T0=$(date --iso-8601=seconds); }

power_stage_end() {
  printf '%s\t%s\t%s\n' "$POWER_STAGE_T0" "$(date --iso-8601=seconds)" "$1" >> "$POWER_DIR/${POWER_NAME}_stages.tsv"
}

power_stop() {
  sleep "$POWER_LEAD_S"
  kill "${POWER_GPU_PID:-}" "${POWER_UPS_PID:-}" 2>/dev/null
  wait "${POWER_GPU_PID:-}" "${POWER_UPS_PID:-}" 2>/dev/null
  python3 -I "$POWER_REPO/scripts/power_summary.py" "$1"
}
