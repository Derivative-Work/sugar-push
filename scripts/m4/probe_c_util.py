"""Part C helpers (decisions 54): decoding the probe's ID renders (blender/m4_crowd_take.py --what probe)."""
import json
from pathlib import Path

import numpy as np

ROOM_CODE = 4095


def decode(png, meta):
    """An ID render's code per pixel (0: nobody), from its json's codes (and the hall's landmarks, ROOM_CODE)."""
    from PIL import Image
    im = np.asarray(Image.open(png).convert("RGB")).astype(np.int16)
    q = im // 16
    near = (np.abs(im - (q * 16 + 8)).max(-1) <= 3) & (im.max(-1) >= 4)
    code = (q[..., 0].astype(np.int32) << 8) | (q[..., 1].astype(np.int32) << 4) | q[..., 2].astype(np.int32)
    valid = {int(i) for i in meta["codes"]} | ({ROOM_CODE} if meta.get("room_code") else set())
    ok = near & np.isin(code, list(valid))
    ids = np.zeros(im.shape[:2], np.int32)
    ids[ok] = code[ok]
    return ids


def load(png, js):
    meta = json.loads(Path(js).read_text())
    return decode(png, meta), meta
