"""Contact sheets for the ballroom's lighting board (M3): review/m3_ballroom.jpg (every view in 2015, 2025, 2026,
then the dark states) and review/m3_ballroom_props.jpg (the props up close), each tile labelled with its view, year
and state and the shots it serves (from config/ballroom.json). Plain Python (PIL), no Blender; adapted from All
Systems Operational's scripts/board_sheet.py at 701009f.

Usage: .venv/bin/python -I blender/ballroom_sheet.py renders/m3/ballroom [review/m3_ballroom.jpg] [review/m3_ballroom_props.jpg]
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "ballroom.json").read_text())
src = Path(sys.argv[1])
src = src if src.is_absolute() else ROOT / src
out_board = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "review/m3_ballroom.jpg")
out_props = ROOT / (sys.argv[3] if len(sys.argv) > 3 else "review/m3_ballroom_props.jpg")
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)


def sheet(tiles, out, cols=3, tw=480, quality=86, title=""):
    th, cap, pad, head = round(tw * 9 / 16), 36, 6, 30 if title else 0
    rows = -(-len(tiles) // cols)
    im = Image.new("RGB", (cols * (tw + pad) + pad, head + rows * (th + cap + pad) + pad), (16, 16, 18))
    d = ImageDraw.Draw(im)
    if title:
        d.text((pad + 2, 8), title, font=BOLD, fill=(235, 235, 235))
    for k, (path, line1, line2) in enumerate(tiles):
        if path is None:
            continue
        x, y = pad + (k % cols) * (tw + pad), head + pad + (k // cols) * (th + cap + pad)
        im.paste(Image.open(path).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + cap))
        d.text((x + 2, y + 3), line1, font=BOLD, fill=(255, 255, 255))
        d.text((x + 2, y + 20), line2, font=FONT, fill=(185, 185, 185))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=quality, optimize=True)
    print(out, im.size, f"{out.stat().st_size / 1e6:.2f} MB", len([t for t in tiles if t[0]]), "tiles")


cams = CFG["cameras"]
B = CFG["board"]
tiles = []
for v in B["views"]:
    for y in B["years"]:
        p = src / "board" / f"{v}_{y}_lit.png"
        shots = ", ".join(cams[v].get("shots", []))
        tiles.append((p if p.exists() else None, f"{v} · {y} · lit", shots))
dark = []
for v, y, st in B["dark"]:
    p = src / "board" / f"{v}_{y}_{st}.png"
    dark.append((p if p.exists() else None, f"{v} · {y} · {st}", ", ".join(cams[v].get("shots", []))))
tiles += dark
if any(t[0] for t in tiles):
    sheet(tiles, out_board, title="Sugar Push M3 · ballroom lighting board · Eevee 960x540 · views by year, then the dark states")
ptiles = []
for v, y, *opt in B["props"]:
    p = src / "props" / f"{v}_{y}.png"
    extra = "".join(f" · {k} {val}" for k, val in (opt[0] if opt else {}).items())
    ptiles.append((p if p.exists() else None, f"{v} · {y}{extra}", cams[v].get("what", "")[:62]))
if any(t[0] for t in ptiles):
    sheet(ptiles, out_props, title="Sugar Push M3 · ballroom props up close (lit)")
