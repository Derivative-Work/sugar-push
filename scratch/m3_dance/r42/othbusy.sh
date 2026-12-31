#!/bin/bash
# othbusy.sh (stage 6 step 6): prints what of other projects is rendering now (any Blender not started from sugar-push, a Remotion render,
# a headless Chrome, an ffmpeg or a ComfyUI/torch job not ours); prints nothing when the machine is free of them
for p in $(pgrep -x blender; pgrep -f "snap/blender/.*/blender" ); do
  [ -r /proc/$p/environ ] || continue        # (gone already: a process that ended between the listing and the read)
  w=$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -E '^PWD=' | cut -d= -f2)
  [ -d /proc/$p ] || continue
  case "$w" in */sugar-push*) ;; *) echo "blender $p $w $(ps -o etime=,args= -p $p 2>/dev/null | cut -c1-100)";; esac
done | sort -u
pgrep -fa "remotion render|chrome-headless-shell|ComfyUI/main.py" | grep -v "othbusy\|pgrep" | cut -c1-120
for p in $(pgrep -x ffmpeg); do w=$(readlink /proc/$p/cwd); case "$w" in */sugar-push*) ;; *) echo "ffmpeg $p $w";; esac; done
