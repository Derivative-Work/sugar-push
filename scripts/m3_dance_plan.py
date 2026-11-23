"""Build the dance plan's settled footwork once, the whips in parallel, into cache/dance_plan/.

Run with Blender's own Python, so the numbers are the ones the solve gets (scripts/m3_dance.sh does this):
    DANCE_SIZES_TO=cache/dance_plan/sizes.json blender -b --factory-startup --python blender/dance.py -- --span verse1
    DANCE_PLAN_JOBS=20 "$BLENDER_PY" scripts/m3_dance_plan.py cache/dance_plan/sizes.json
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))
import dance_steps as DS  # noqa: E402

sizes = json.loads(Path(sys.argv[1]).read_text())
dims = {int(p): d for p, d in sizes["dims"].items()}
t0 = time.time()
cfg = DS.default_cfg()
P = DS.Plan(cfg, DS.Grid(swing=cfg["swing"]), dims=dims, end_beat=sizes["end_beat"])
path = P._feet_cache_path()
print(f"plan {time.time() - t0:.1f} s  {path}  {'restored' if any('restored' in l for l in P.log) else 'built'}", flush=True)
