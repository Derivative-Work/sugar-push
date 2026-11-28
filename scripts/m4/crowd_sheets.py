"""M4 packed floor, part A: the review sheets and the casting table from renders/m4/crowd/ (PIL).
-> review/m4_crowd.jpg (2015 packed, four cameras), review/m4_crowd_years.jpg (wide_entrance by year),
   review/m4_crowd_roles.jpg (the couples that aren't a man leading a woman: ringed on the wides, then close, two
   three-quarter views each, rendered closeup_ev brighter), renders/m4/crowd/cast_table.md.
Usage: .venv/bin/python -I scripts/m4/crowd_sheets.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import crowd_layout as CL  # noqa: E402
import m4_camera as MC  # noqa: E402

C = ROOT / "renders" / "m4" / "crowd"
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
L = json.loads((C / "layout.json").read_text())
INFO = {v: json.loads((C / v / "blender.json").read_text()) for v in ("2015", "2025", "2026", "2026c")}
NAMES = {"MW": "a man leading a woman", "WM": "a woman leading a man", "WW": "a woman leading a woman",
         "MM": "a man leading a man"}


def sheet(cells, out, title, tw=960, th=528):
    im = Image.new("RGB", (tw * 2, 40 + (th + 30) * ((len(cells) + 1) // 2)), (18, 18, 18))
    d = ImageDraw.Draw(im)
    d.text((10, 10), title, fill=(240, 240, 240), font=FONT)
    for i, (src, cap) in enumerate(cells):
        x, y = (i % 2) * tw, 40 + (i // 2) * (th + 30)
        if src is not None:
            img = src if isinstance(src, Image.Image) else Image.open(src).convert("RGB")
            im.paste(img.resize((tw, th)), (x, y + 30))
        d.text((x + 8, y + 6), cap, fill=(255, 225, 120), font=FONT)
    im.save(out, quality=86)
    print("->", out.relative_to(ROOT))


def ringed(view, cam, pats):
    """The view's render with each couple in pats ringed and labelled (its built joints, renders/m4/crowd/<view>/
    joints.json, through the ballroom camera)."""
    img = Image.open(C / view / f"{cam}.png").convert("RGB")
    J = json.loads((C / view / "joints.json").read_text())
    B = CL.BALL["cameras"][cam]
    M = CL.look_at(B["loc"], B["target"])
    W, H = img.size
    d = ImageDraw.Draw(img)
    for k, pat in pats.items():
        pts = np.concatenate([np.array(p)[:14] for p in J[k]])
        px, z = MC.project(pts, M, B["lens"], (W, H))
        if (z <= 0.1).all():
            continue
        x0, y0 = px[:, 0].min() - 10, px[:, 1].min() - 22
        x1, y1 = px[:, 0].max() + 10, px[:, 1].max() + 10
        col = (90, 230, 255) if pat == "WM" else (255, 150, 230)
        d.ellipse((x0, y0, x1, y1), outline=col, width=3)
        tx, ty = x0, max(0, y0 - 20)
        d.rectangle((tx - 2, ty - 1, tx + 9 * len(f"{k} {pat}") + 4, ty + 17), fill=(0, 0, 0))
        d.text((tx, ty), f"{k} {pat}", fill=col, font=SMALL)
    return img


def cast_table():
    rows = ["| floor | couple | roles | lead: fig (sex) on rig fig (sex): height m (over the rig's), scale, dressing | "
            "follow: the same | source @ frame |", "|" + "---|" * 6]
    for view in ("2015", "2025"):
        for s in L["views"][view]["couples"]:
            cells = []
            for role in ("lead", "follow"):
                f = s[f"{role}_fit"]
                fig, rf = s[f"{role}_fig"], s[f"{role}_rig_fig"]
                cells.append(f"{fig} ({CL.sex(fig)}) on {rf} ({CL.sex(rf)}): {f['height_m']:.2f} ({f['height_vs_rig']:.3f}), "
                             f"×{f['scale']:.3f}, {f['method']}")
            rows.append(f"| {view} | {s['id']} | {s['pattern']} | {cells[0]} | {cells[1]} | "
                        f"{s['src'][0]}+{s['src'][1]} @ {s['src_frame']} |")
    t = "\n".join(rows) + "\n"
    (C / "cast_table.md").write_text(t)
    print("->", (C / "cast_table.md").relative_to(ROOT))
    return t


def caption(view, k):
    s = next(c for c in L["views"][view]["couples"] if c["id"] == k)
    lf, ff = s["lead_fit"], s["follow_fit"]
    return (f"{view} {k} {s['pattern']}: lead fig {s['lead_fig']} ({CL.sex(s['lead_fig'])}) on {s['src'][0]} "
            f"(fig {s['lead_rig_fig']}), {lf['height_m']:.2f} m; follow fig {s['follow_fig']} ({CL.sex(s['follow_fig'])})"
            f" on {s['src'][1]} (fig {s['follow_rig_fig']}), {ff['height_m']:.2f} m")


n = L["counts"]
DEN = L["views"]["2015"]["density"]
p15 = L["views"]["2015"]["patterns"]
p25 = L["views"]["2025"]["patterns"]
mix15 = ", ".join(f"{k} {v}" for k, v in sorted(p15.items()))
sheet([(C / "2015" / f"{c}.png", f"2015 packed, {c}" + (" (its crew space, 1 m round the camera, kept empty)" if c == "slot_mid" else ""))
       for c in ("wide_entrance", "mezzanine_down", "overhead", "slot_mid")], ROOT / "review" / "m4_crowd.jpg",
      f"Packed floor, part A2: 2015, frame {L['frame']}: {n['total']} couples, {DEN['m2_per_couple']} m² each, nearest "
      f"{DEN['nearest_median_m']} m (class {n['class']}, sides {n['side_W']} + {n['side_E']}, ends {n['ends']}); "
      f"+{INFO['2015']['perimeter_added']} round the floor")
sheet([(C / "2015" / "wide_entrance.png", f"2015: packed, {n['total']} couples, {DEN['m2_per_couple']} m² each"),
       (C / "2025" / "wide_entrance.png", f"2025: the class and {INFO['2025']['social_couples']} more "
        f"({7 + INFO['2025']['social_couples']} couples; " + ", ".join(f"{k} {v}" for k, v in p25.items()) + "), the perimeter thinned"),
       (C / "2026" / "wide_entrance.png", "2026: the class alone"),
       (C / "2026c" / "wide_entrance.png", f"2026, S8: the floor refilled by clones ({n['total']} couples, one build, one face)")],
      ROOT / "review" / "m4_crowd_years.jpg", f"The crowd by year, wide_entrance (S1.2's camera), chorus 1 frame {L['frame']}")
cells = [(ringed("2015", "wide_entrance", p15), "2015 wide_entrance: the couples that aren't a man leading a woman"),
         (ringed("2015", "mezzanine_down", p15), "2015 mezzanine_down"),
         (ringed("2025", "wide_entrance", p25), "2025 wide_entrance"), (None, "")]
for view, pats in (("2015", p15), ("2025", p25)):
    for k in sorted(pats, key=lambda k_: (pats[k_] != "WM", k_)):
        for t in ("a", "b"):
            cells.append((C / view / f"close_{k}_{t}.png", caption(view, k) if t == "a" else
                          f"{view} {k} {pats[k]} ({NAMES[pats[k]]}): the other side (both three-quarter, +1 stop)"))
sheet(cells, ROOT / "review" / "m4_crowd_roles.jpg",
      f"The crowd's roles (human interventions 27): {mix15}; ringed on the wides, then each close (each person's height "
      "as scaled; on their own skeleton unless marked)", th=600)
print(cast_table())
