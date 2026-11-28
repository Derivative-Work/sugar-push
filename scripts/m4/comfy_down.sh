#!/bin/bash
# Stop the ComfyUI comfy_up.sh started (its sampler ends with it).
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
P=$(cat renders/m4/logs/comfy.pid 2> /dev/null) && kill "$P" 2> /dev/null; sleep 4
echo "ComfyUI stopped; $(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo) GB available; GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
