#!/bin/bash
# capped.sh <GB> <command...>: in a memory cage of its own (the desktop died on 2026-12-29 when nine Blenders filled the 38 GB): what overruns is killed in there, nothing else.
# snap moves each Blender out of this cage into a scope of its own, so cage_watch.sh puts a limit on those as well: <GB> / LANES each (LANES=1 for a single Blender)
g=$1; shift; "$(dirname "$(readlink -f "$0")")/cage_watch.sh" $$ $((g * 1024 / ${LANES:-2})) 8 >> "${CAGE_LOG:-/dev/null}" 2>&1 &
exec systemd-run --user --scope --quiet -p MemoryMax=${g}G -p MemorySwapMax=2G "$@"
