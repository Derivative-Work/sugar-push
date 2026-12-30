#!/bin/bash
# capped.sh <GB> <command...>: in a memory cage of its own (the desktop died on 2026-12-29 when nine Blenders filled the 38 GB): what overruns is killed in there, nothing else
g=$1; shift; exec systemd-run --user --scope --quiet -p MemoryMax=${g}G -p MemorySwapMax=2G "$@"
