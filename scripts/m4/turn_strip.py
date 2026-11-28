"""M4 turn-direction check (the human's "the tucks are going the wrong direction"): S8.4's Follow every 3 frames from
1738 to 1783, cropped where the lead's strip cropped her (x 520-720, y 40-300), one row per source, the Blender
render first. Her facing is then read row by row against the Blender row (facing the camera at 1738-1747, toward the
left of the frame at 1750, her back at 1753-1759, toward the right from 1762: a turn to her right, clockwise).
Usage: .venv/bin/python -I scripts/m4/turn_strip.py out.jpg label=path [label=path ...]
  (a path is an MP4 of the window or a folder of Blender frames <frame>.png)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

A0 = 1676                      # S8.4's window start (config/m4_look.json shots.S8.4.window)
FRAMES = list(range(1738, 1784, 3))
BOX = (520, 40, 720, 300)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def frame(src, f):
    p = Path(src)
    if p.is_dir():
        return Image.open(p / f"{f:04d}.png").convert("RGB")
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-vf", f"select=eq(n\\,{f - A0})", "-vframes", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True)
    import io
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def main():
    out, *rows = sys.argv[1:]
    rows = [r.split("=", 1) for r in rows]
    tw, th = BOX[2] - BOX[0], BOX[3] - BOX[1]
    lw = 150
    im = Image.new("RGB", (lw + tw * len(FRAMES), 18 + th * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 13)
    for c, fr in enumerate(FRAMES):
        d.text((lw + c * tw + 4, 2), str(fr), fill=(230, 230, 230), font=f)
    for r, (lab, src) in enumerate(rows):
        d.text((6, 18 + r * th + 6), lab, fill=(255, 230, 120), font=f)
        for c, fr in enumerate(FRAMES):
            im.paste(frame(src, fr).crop(BOX), (lw + c * tw, 18 + r * th))
    im.save(out, quality=88)
    print("->", out)


if __name__ == "__main__":
    main()
