#!/usr/bin/env bash
# Run from any directory. Build intermediates stay in work, next to out.
set -euo pipefail
cd "$(dirname "$0")/../.."
export FASTEXIT=1 PYTHONDONTWRITEBYTECODE=1 COMPRESS=1
export XDG_CACHE_HOME="$PWD/work/cache"
export TMPDIR="$PWD/work"
mkdir -p "$XDG_CACHE_HOME" out/stills
B=tools/blender-5.2.6-linux-x64
py="$B/5.2/python/bin/python3.13"
src="${SOURCE:-S2.2_couple.blend}"
export BLEND="${BLEND:-out/couple_codex.blend}"
run_blender() {
    local scene="$1" script="$2"
    shift 2
    "$B/blender" -b --factory-startup -t "${THREADS:-22}" --disable-autoexec "$scene" \
        --python-exit-code 1 -P "out/make/$script.py" -- "$@"
}
reference_samples() {
    time run_blender "$src" extract
    time g++ -std=c++17 -O3 -ffast-math -fPIC -shared -fopenmp -o work/cloth.so out/make/cloth.cpp
    time "$py" out/make/tailor.py
    time "$py" out/make/finish.py
    time run_blender "$src" collars
    time "$py" out/make/hems.py
    time "$py" out/make/lengths.py
}
build_couple() {
    reference_samples
    time run_blender "$src" build
}
check_couple() {
    if [[ ! -f work/long.npy || ! -f work/baked1 ]]; then reference_samples; fi
    time "$py" out/make/swing.py
    time run_blender "$BLEND" verify
    time run_blender "$BLEND" vent
    time g++ -std=c++17 -O3 -fPIC -shared -o work/visibility.so out/make/visibility.cpp
    time run_blender "$BLEND" visibility
}
still_frames() {
    SIZE=100 MB=0 SAMPLES=64 PREFIX=out/stills/frame_ run_blender "$BLEND" render "$@"
}
preview_motion() {
    local first="${1:-521}" last="${2:-619}"
    mkdir -p work/preview
    SIZE=60 MB=1 SAMPLES=12 PREFIX=work/preview/shot_ run_blender "$BLEND" render $(seq "$first" "$last")
    ffmpeg -v error -y -framerate 30 -start_number "$first" -i 'work/preview/shot_%d.png' \
        -frames:v "$((last-first+1))" -an -pix_fmt yuv420p -c:v libx264 -crf 15 -preset medium \
        -movflags +faststart out/preview.mp4
}
action="${1:-build}"
if [[ $# -gt 0 ]]; then shift; fi
case "$action" in
    build) build_couple ;;
    check) check_couple ;;
    stills) if [[ $# == 0 ]]; then set -- 521 560 590 619; fi; still_frames "$@" ;;
    preview) preview_motion "$@" ;;
    angles) run_blender "$BLEND" angles ;;
    all) build_couple; check_couple; still_frames 521 560 590 619; preview_motion; run_blender "$BLEND" angles ;;
    *) echo "Expected build, check, stills, preview, angles or all" >&2; exit 2 ;;
esac
