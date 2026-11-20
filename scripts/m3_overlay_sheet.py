"""M3 overlay kit: the list of review stills and previews, and the two contact sheets.

  .venv/bin/python -I scripts/m3_overlay_sheet.py jobs    -> renders/m3/remotion/jobs.json (for remotion/render.mjs)
  .venv/bin/python -I scripts/m3_overlay_sheet.py sheet   -> review/m3_overlays.jpg, review/m3_overlays_bridge.jpg

Overlays (transparent PNGs) are shown twice, over mid-grey and over the dark busy plate (scripts/m3_overlay_bg.py);
opaque pieces (cards, textures, the status page) once. Every cell is labelled with its shot ID.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "renders/m3/remotion"
ST = OUT / "stills"

# (composition id, frame, file stem, sheet label, kind: o = overlay (two plates), x = opaque, t = texture, b = bridge, props)
STILLS = [
    ("OpeningCard-S1-1", 60, "S1.1_opening_card", "S1.1 opening card (repo link: placeholder)", "o", None),
    ("YearStamp-S1-2", 10, "S1.2_year_2015", "S1.2 year stamp 2015", "o", None),
    ("SlotLine-S1-2", 6, "S1.2_slot_reveal_f6", "S1.2 slot line glows on (f6, demo cam)", "o", None),
    ("SlotLine-S1-2", 40, "S1.2_slot_f40", "S1.2 slot line (f40, demo cam)", "o", None),
    ("Rec-S1-4", 10, "S1.4_rec", "S1.4 REC", "o", None),
    ("Rec-S2-2", 60, "S2.2_rec_tracking", "S2.2 REC tracking her (demo path)", "o", None),
    ("Stat-S2-4", 20, "S2.4_stat_71", "S2.4 stat 71 / 100", "o", None),
    ("Rotate-S3-1", 30, "S3.1_rotate", "S3.1 ROTATE (also S6.1)", "o", None),
    ("Counts-S4-1", 5, "S4.1_count_1", "S4.1 count 1", "o", None),
    ("Counts-S4-1", 30, "S4.1_count_2", "S4.1 count 2", "o", None),
    ("Counts-S4-2", 10, "S4.2_sugar", "S4.2 SUGAR on 3", "o", None),
    ("Counts-S4-2", 50, "S4.2_push", "S4.2 PUSH on 4", "o", None),
    ("Counts-S4-3", 14, "S4.3_5and", "S4.3 5& (builds on the syllables)", "o", None),
    ("Counts-S4-3", 40, "S4.3_5and6", "S4.3 5&6", "o", None),
    ("Banner-S4-6", 30, "S4.6_banner", "S4.6 notification banner", "o", None),
    ("YearStamp-roll-S5-1-S5-2", 30, "S5.1_year_2019", "S5.1 year 2019", "o", None),
    ("Stat-S5-1", 20, "S5.1_stat_50", "S5.1 stat 50 / 100", "o", None),
    ("YearStamp-roll-S5-1-S5-2", 76, "S5.1_year_roll_2022", "S5.1 year roll (2022, f76)", "o", None),
    ("DoorSign-S5-2", 30, "S5.2_door_sign_overlay", "S5.2 door sign overlay (demo pin)", "o", None),
    ("YearStamp-roll-S5-1-S5-2", 100, "S5.2_year_2025", "S5.2 year 2025 (S6 same)", "o", None),
    ("Modal-S5-6", 70, "S5.6_modal", "S5.6 retention modal (Yes/No invented)", "o", None),
    ("Counts-S11-1", 30, "S11.1_count_2_pips", "S11.1 count 2 + beat pips", "o", None),
    ("Counts-S11-2", 70, "S11.2_push_pips", "S11.2 PUSH on 4 + beat pips", "o", None),
    ("YearStamp-S7-1", 10, "S7.1_year_2026", "S7.1 year 2026", "o", None),
    ("LowerThird-S7-1", 30, "S7.1_lower_third", "S7.1 lower third", "o", None),
    ("LowerThird-S7-3", 30, "S7.3_lower_third", "S7.3 lower third", "o", None),
    ("Stat-S7-3", 20, "S7.3_stat_7in10", "S7.3 stat 7 in 10", "o", None),
    ("SlotLine-S8-2", 0, "S8.2_slot_f0", "S8.2 slot line f0 (demo cam)", "o", None),
    ("SlotLine-S8-2", 120, "S8.2_slot_f120", "S8.2 slot line f120 (demo cam)", "o", None),
    ("LowerThird-S8-3", 30, "S8.3_lower_third", "S8.3 lower third", "o", None),
    ("Caption-S9-1", 30, "S9.1_caption", "S9.1 caption", "o", None),
    ("Caption-S9-3", 30, "S9.3_caption", "S9.3 caption", "o", None),
    ("Caption-S10-3", 30, "S10.3_caption", "S10.3 caption (top left, over the bridge)", "o", None),
    ("Rotate-S12-3", 240, "S12.3_rotate_final", "S12.3 final Rotate.", "o", None),
    ("StatusPage-S9-6", 0, "S9.6_status_page", "S9.6 status page (callback)", "x", None),
    ("StatusScreen-texture", 0, "tex_status_screen_1920x1200", "S9.6 laptop texture 1920x1200", "t", None),
    ("DoorSign-texture", 0, "tex_door_sign_1600x1200", "S5.2 door sign texture 1600x1200", "t", None),
    ("EndCard-S12-4", 0, "S12.4_end_card_p1", "S12.4 end card, page 1 (marked wording)", "x", {"page": 0, "interventions": "[n]"}),
    ("EndCard-S12-4", 0, "S12.4_end_card_p2", "S12.4 end card, page 2 (marked wording)", "x", {"page": 1, "interventions": "[n]"}),
    # the bridge (its own sheet)
    ("Bridge-S10-1", 0, "S10.1_bridge_empty", "S10.1 the folding chair at the slot's end", "b", None),
    ("Bridge-S10-1", 60, "S10.1_bridge_sits", "S10.1 she sits (on 'sat')", "b", None),
    ("Bridge-S10-3", 20, "S10.3_bridge_ringing", "S10.3 the phone rings on her lap; caption", "b", None),
    ("Bridge-S10-3", 60, "S10.3_bridge_answered", "S10.3 she answers (on 'calls')", "b", None),
    ("Bridge-S10-4", 0, "S10.4_bridge_shoes", "S10.4 close on her laced dance shoes", "b", None),
    ("Bridge-S10-5", 38, "S10.5_bridge_toe_up", "S10.5 toe lifts (f38)", "b", None),
    ("Bridge-S10-5", 44, "S10.5_bridge_tap_1", "S10.5 tap: 1 (f44)", "b", None),
    ("Bridge-S10-5", 60, "S10.5_bridge_tap_2", "S10.5 tap: 2 (f60)", "b", None),
]

VIDEOS = [
    ("Preview-YearRoll", "preview_S5.1-S5.2_year_roll.mp4", "S5.1"),
    ("Preview-Chorus1Counts", "preview_S4.1-S4.3_chorus1_counts.mp4", "S4.1"),
    ("SlotLine-S8-2", "preview_S8.2_slot_line_demo.mp4", "S8.2"),
]


def jobs():
    stills = [{"id": i, "frame": f, "out": str(ST / f"{stem}.png"), **({"props": p} if p else {})} for i, f, stem, _, _, p in STILLS]
    videos = [{"id": i, "out": str(OUT / "mp4" / name), "codec": "h264", **({"props": {"bg": "busy"}} if i.startswith("SlotLine") else {})}
              for i, name, _ in VIDEOS]
    (OUT / "jobs.json").write_text(json.dumps({"stills": stills, "videos": videos}, indent=1))
    print(OUT / "jobs.json", len(stills), "stills,", len(videos), "videos")


def font(n):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", n)
    except OSError:
        return ImageFont.load_default()


def fit(im, w, h):
    im = im.copy()
    im.thumbnail((w, h), Image.LANCZOS)
    return im


def sheet_main():
    grey = Image.open(OUT / "bg/mid_grey.png").convert("RGBA")
    busy = Image.open(OUT / "bg/busy_dark.png").convert("RGBA")
    tw, th, pad, lab = 432, 243, 10, 30
    cols = 6
    cells = []  # (label, [thumb images])
    for _, _, stem, label, kind, _ in STILLS:
        if kind == "b":
            continue
        im = Image.open(ST / f"{stem}.png").convert("RGBA")
        if kind == "o":
            pair = [Image.alpha_composite(bg, im) for bg in (grey, busy)]
            cells.append((label, [fit(p.convert("RGB"), tw, th) for p in pair]))
        else:
            cells.append((label, [fit(im.convert("RGB"), tw, th)]))
    # flow layout: a pair takes two slots, an opaque piece one; a pair never splits across rows
    rows, row, used = [], [], 0
    for c in cells:
        n = len(c[1])
        if used + n > cols:
            rows.append(row); row, used = [], 0
        row.append(c); used += n
    rows.append(row)
    W = cols * (tw + pad) + pad
    head = 64
    H = head + len(rows) * (th + lab + pad) + pad
    sh = Image.new("RGB", (W, H), (22, 22, 24))
    d = ImageDraw.Draw(sh)
    d.text((pad + 4, 16), "Sugar Push M3 overlay kit: each overlay over mid-grey (left) and the dark busy test plate (right); "
           "opaque pieces once. Demo cameras, paths and pins are made up.", fill=(235, 235, 235), font=font(22))
    for r, row in enumerate(rows):
        x = pad
        y = head + r * (th + lab + pad)
        for label, ims in row:
            x0 = x
            for im in ims:
                sh.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
                x += tw + pad
            d.text((x0 + 4, y + th + 5), label, fill=(230, 230, 230), font=font(18))
    out = ROOT / "review/m3_overlays.jpg"
    for q in (84, 78, 72, 66):
        sh.save(out, quality=q, optimize=True)
        if out.stat().st_size < 1_450_000:
            break
    print(out, sh.size, f"q{q}", f"{out.stat().st_size / 1e6:.2f} MB")


def sheet_bridge():
    items = [(stem, label) for _, _, stem, label, kind, _ in STILLS if kind == "b"]
    tw, th, pad, lab, cols = 800, 450, 12, 34, 3
    rows = (len(items) + cols - 1) // cols
    head = 70
    W, H = cols * (tw + pad) + pad, head + rows * (th + lab + pad) + pad
    sh = Image.new("RGB", (W, H), (22, 22, 24))
    d = ImageDraw.Draw(sh)
    d.text((pad + 4, 18), "Sugar Push M3: the bridge's clean vector world (S10), design stills. Flat, vector-sharp; "
           "close-ups are crops of the same drawing.", fill=(235, 235, 235), font=font(24))
    for i, (stem, label) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), head + r * (th + lab + pad)
        sh.paste(fit(Image.open(ST / f"{stem}.png").convert("RGB"), tw, th), (x, y))
        d.text((x + 4, y + th + 6), label, fill=(230, 230, 230), font=font(20))
    out = ROOT / "review/m3_overlays_bridge.jpg"
    sh.save(out, quality=88, optimize=True)
    print(out, sh.size, f"{out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if sys.argv[1:] == ["jobs"]:
        jobs()
    elif sys.argv[1:] == ["sheet"]:
        sheet_main()
        sheet_bridge()
    else:
        sys.exit(__doc__)
