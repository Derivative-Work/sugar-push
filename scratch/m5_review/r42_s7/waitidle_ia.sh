#!/bin/bash
# waitidle_ia.sh <quiet s> <give up s> : waitidle.sh for Ignore All. Waits until no other project renders (othbusy.sh empty) AND no
# worker with its cwd in ignore-all or twelve-months has run for <quiet s> in a row; checks every 30 s. A worker is any process there
# but shells, Claude sessions, tmux, pagers, Codex's standing app-server; their wait_idle.sh counts (they are queued for the machine).
# Run it from / so that their wait_idle.sh doesn't count this one.
O=/home/antiai-aiclub/Projects/sugar-push/scratch/m3_dance/r42/othbusy.sh
need=$1; end=$(( $(date +%s) + $2 )); q=0; last=""
wk() { for d in /proc/[0-9]*; do p=${d#/proc/}
  c=$(readlink $d/cwd 2>/dev/null) || continue
  case "$c" in */Projects/ignore-all*|*/Projects/twelve-months*) ;; *) continue;; esac
  a=$(tr '\0' ' ' < $d/cmdline 2>/dev/null | cut -c1-110); n=$(cat $d/comm 2>/dev/null)
  case "$a" in *app-server*) continue;; *wait_idle.sh*|*power_run.sh*|*run_m*.sh*) case "$a" in *shell-snapshots*) ;; *) echo "$p $a"; continue;; esac;; esac
  case "$n" in claude|bash|sh|zsh|tmux*|htop|less|tail|sleep|git|cat|"") continue;; esac
  case "$(readlink $d/exe 2>/dev/null)" in */share/claude/versions/*) continue;; esac
  echo "$p $n $a"; done; }
[ "$need" = now ] && { $O; wk; exit; }
while [ $(date +%s) -lt $end ]; do
  b="$($O 2>/dev/null)$(wk)"
  if [ -z "$b" ]; then q=$((q + 30)); else q=0; last="$(date +%T) $b"; fi
  [ $q -ge $need ] && { echo "IDLE for ${need}s at $(date +'%F %T'); last busy: ${last:-none seen}"; uptime; exit 0; }
  sleep 30
done
echo "STILL BUSY at $(date +%T):"; $O; wk; exit 1
