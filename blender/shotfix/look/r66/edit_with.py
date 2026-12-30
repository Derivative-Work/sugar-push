"""edit_with.py <a-b> <out.mp4> <mbit> <cut>=<frames folder>: look_edit.py with another version of one cut's frames (nothing installed is touched)"""
import sys; from pathlib import Path
sys.path.insert(0, "scripts/m5"); import look_edit as E, cv2
s, d = sys.argv[4].split("="); o = E.picture
def picture(c, f):
    p = Path(d) / f"{f:04d}.png"
    return (cv2.imread(str(p))[:, :, :3], True) if c == s and p.exists() else o(c, f)
E.picture = picture; a, b = map(int, sys.argv[1].split("-")); E.main(a, b, Path(sys.argv[2]).resolve(), float(sys.argv[3]))
