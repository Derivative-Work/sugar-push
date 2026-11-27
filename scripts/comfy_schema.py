"""Dump ComfyUI's node schemas (inputs and outputs per node class) without starting the server or touching the GPU,
so scripts/m4_look.py can check its API graphs offline (`m4_look.py validate`).

Run with ComfyUI's own Python, the GPU hidden and ComfyUI in CPU mode (no model is loaded; about 1-2 GB of RAM):
    CUDA_VISIBLE_DEVICES= ~/ComfyUI/.venv/bin/python -I scripts/comfy_schema.py cache/comfy_schema.json
Writes {class: {"required": {name: type}, "optional": {...}, "outputs": [types]}} plus the ComfyUI version.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

COMFY = Path(os.environ.get("COMFYUI_DIR", Path.home() / "ComfyUI"))
out = Path(sys.argv[1]).resolve()
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.chdir(COMFY)
sys.path.insert(0, str(COMFY))
sys.argv = ["main.py", "--cpu", "--disable-all-custom-nodes"] if os.environ.get("NO_CUSTOM") else ["main.py", "--cpu"]

import comfy.options  # noqa: E402
comfy.options.enable_args_parsing()   # as main.py: the flags above are read (--cpu: no CUDA context)
import nodes  # noqa: E402

asyncio.run(nodes.init_extra_nodes(init_custom_nodes=not os.environ.get("NO_CUSTOM"), init_api_nodes=False))


def kind(spec):
    t = spec[0] if isinstance(spec, (list, tuple)) else spec
    return "COMBO" if isinstance(t, (list, tuple)) else str(t)


schema = {}
for name, cls in nodes.NODE_CLASS_MAPPINGS.items():
    try:
        it = cls.INPUT_TYPES()
        outs = list(getattr(cls, "RETURN_TYPES", ()) or ())
        schema[name] = {"required": {k: kind(v) for k, v in it.get("required", {}).items()},
                        "optional": {k: kind(v) for k, v in it.get("optional", {}).items()},
                        "outputs": [str(o) for o in outs]}
        combos = {k: list(v[0]) for k, v in it.get("required", {}).items()
                  if isinstance(v, (list, tuple)) and v and isinstance(v[0], (list, tuple))}
        if combos:
            schema[name]["combos"] = {k: v[:200] for k, v in combos.items()}
    except Exception as e:  # a node whose schema needs the server
        schema[name] = {"error": repr(e)[:200]}
try:
    import comfyui_version
    ver = comfyui_version.__version__
except Exception:
    ver = "?"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"comfyui": ver, "nodes": schema}, indent=0))
print(f"{len(schema)} node classes, ComfyUI {ver} -> {out}")
