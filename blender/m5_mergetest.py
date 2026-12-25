"""The merge test's inputs (human interventions 109: does the generator keep the merged hands?): a frame of an animatic shot at route (b)'s
size, 1280 x 704, through blender/m5_animatic.py as it is (only the size changed, in memory, as blender/m5_looktest.py does).
Usage: blender -b --factory-startup -t 6 --python blender/m5_mergetest.py -- --what shot --shot S12.2a --frames 7300-7300 --samples 24 --out <dir>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m5_animatic as M  # noqa: E402
M.AN["size"] = [1280, 704]
M.main()
