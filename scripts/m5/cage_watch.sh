#!/bin/bash
# cage_watch.sh <pid> <GB each> <swap GB each>: snap moves every Blender into a scope of its own, out of capped.sh's cage (found 2026-12-30: "MemoryMax=28G" never held a Blender);
# this puts a limit on the scope of each Blender started below <pid>, every 3 s, until <pid> is gone. Only Blenders below <pid> are touched
root=$1; g=$2; w=$3
below() { local p=$1; while [ -n "$p" ] && [ "$p" -gt 1 ]; do [ "$p" = "$root" ] && return 0; p=$(awk '/^PPid:/{print $2}' /proc/$p/status 2>/dev/null); done; return 1; }
while kill -0 $root 2>/dev/null; do
  for p in $(pgrep -x blender); do
    below $p || continue; c=$(cut -d: -f3 /proc/$p/cgroup 2>/dev/null); u=${c##*/}; case $u in snap.blender.*.scope) ;; *) continue;; esac
    [ "$(cat /sys/fs/cgroup$c/memory.max 2>/dev/null)" = max ] && systemctl --user set-property --runtime "$u" MemoryMax=${g}M MemorySwapMax=${w}G && echo "$(date +%T) caged $p $u ${g}M"
  done; sleep 3; done
