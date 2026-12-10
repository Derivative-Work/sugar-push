"""Round 28 checkpoint: stills of the hold's phases on QH8a6's bodies (the QH8d bake's frames, both arms re-posed), each from her side
(herback), his side (hisside), side075 and above, with joints.py on both arms, the shoulder models' margins and scripts/m5/contact.py's
read (hand plus forearm skin) beside them:
  start  count 2.75 (1232), the cup (start28_1232.json);
  mid    the fingers-to-fingers phase at about the pivot's middle, count 4.95 (1276; mid28_1276.json), the pivot point marked;
  endA   the prescribed end hold where both arms reach it while the couple is close, count 5.75 (1292; frames28.json);
  endB   the prescribed end at count 7.15 (1320): his arm reaches it, hers can't (her arm drawn at her least-bad elbow, past the
         injury line; frames28.json);
  endC   the nearest feasible end at 7.15: his hand turned off the prescription as little as both arms allow, her pivot 0-210 either
         way (near28_1320.json, near28_1320_b.json; with his hand as prescribed no pivot works there: theta28_1320.json).
  .venv/bin/python scratch/m3_dance/grip2/m28/checkpoint28.py [out=renders/m5/grip2/round28/checkpoint28.png]"""
import os; os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, textwrap
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
M28 = Path(__file__).resolve().parent; sys.path.insert(0, str(M28))
import body28 as B, hold28 as H, phase28 as P8, place28 as PL, end28 as E8, view28 as V
opt = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(k + "=")), d)
OUT = B.ROOT / opt("out", "renders/m5/grip2/round28/checkpoint28.png"); assert OUT.parent == B.ROOT / "renders/m5/grip2/round28"
SZ = (440, 330); TAGS = ("herback", "hisside", "side075", "above")


def text_panel(title, r, extra=()):
    im = Image.new("RGB", (560, SZ[1]), (18, 18, 18)); d = ImageDraw.Draw(im); y = 4
    def line(s, col=(230, 230, 230)):
        nonlocal y
        for t in textwrap.wrap(s, 92) or [""]: d.text((6, y), t, fill=col); y += 12
    line(title, (255, 220, 110))
    for e in extra: line(e, (200, 220, 255))
    for who in ("him", "her"):
        st = r["his_static" if who == "him" else "her_static"]; inj = r[f"{who}_injury"]
        line(f"{who}: joints.py injury {inj if inj else 'none'}; natural tier past {r[f'{who}_natural'] or 'none'}", (255, 120, 120) if inj else (170, 240, 170))
        line(f"   shoulder model {'ok' if st['ok'] else 'FAILS'}, margin {st['margin']} ({st['binding']})" + (f", elbow out {st['elbow_out_cm']} cm" if 'elbow_out_cm' in st else ""))
        a = r[f"{who}_angles"]; line("   " + ", ".join(f"{k.replace('shoulder_', 'sh ')} {v}" for k, v in a.items()))
    c = r.get("contact", {})
    if "error" in c: line(f"contact: {c['error']}")
    else:
        line(f"contact: touching {c['touching']} (nearest {c['nearest_mm']} mm), deepest {c['deepest_mm']} mm, {c['area_1mm_cm2']} cm2 within 1 mm", (170, 240, 170) if c["touching"] and c["deepest_mm"] <= 3 else (255, 120, 120))
        line(f"   never sandwiched {c['never_sandwiched']} {c['sandwiches'][:2] if c['sandwiches'] else ''}; his index never over {c['index_never_over']} ({c['his_index_on_her_back_cm2']} cm2)")
        line(f"   her parts within 1 mm: {c['by_part_cm2']}")
        if c["fingers_through"]: line(f"   fingers through: {c['fingers_through'][:2]}")
    if r.get("seat"): line(f"seat: {r['seat']}")
    return im


def row(ph, title, marks=(), extra=()):
    C = ph.C; cm = V.cams(ph.fr, ph.hands_mid(), ph.Gl[C.L.bi["Hips"]][:3, 3], ph.Gf[C.F.bi["Hips"]][:3, 3], TAGS); M = ph.meshes(); r = ph.reads()
    P = [V.render(M, cm[t], SZ, marks=marks, label=f"{title.split(':')[0]}  {t}  frame {ph.fr} count {(ph.fr - 1177) / 20:.2f}") for t in TAGS]
    S = Image.new("RGB", (SZ[0] * 4 + 560, SZ[1])); [S.paste(p, (i * SZ[0], 0)) for i, p in enumerate(P)]; S.paste(text_panel(title, r, extra), (SZ[0] * 4, 0)); return S, r


def main():
    C = B.Couple(); KL, KF = H.Kit(C.L, "Left"), H.Kit(C.F, "Right"); rows, reads = [], {}
    s = json.loads((M28 / "start28_1232.json").read_text())
    ph = P8.Phase(C, KL, KF, 1232, np.array(s["Rh"]), np.array(s["Wh"]), np.array(s["Eh"]), "his_cup", np.array(s["R_rel"]), np.array(s["W_rel"]), s["spec_f"])
    im, reads["start"] = row(ph, "START count 2.75: the cup (his palm forward, fingers up in a loose cup; her fingers hooked over his fingertips into the curl)", extra=[f"her hand: metacarpals toward his palm tipped down {s['chosen']['down']}, turned {s['chosen']['yaw']}, rolled {s['chosen']['roll']}"]); rows.append(im)
    m = json.loads((M28 / "mid28_1276.json").read_text()); t = m["th"][str(m["chosen"])]; Rm = np.array(m["Rh"])
    ph = P8.Phase(C, KL, KF, 1276, Rm, np.array(t["W"]), np.array(t["E"]), "his_flat", np.array(m["R_rel"]), np.array(m["W_rel"]), "her_flat")
    pw = Rm @ np.array(m["p"]) + np.array(t["W"])
    im, reads["mid"] = row(ph, "MID count 4.95: fingers to fingers, flat, her hand turned %d of the 180 about the normal of his index/middle proximal phalanges (yellow: the pivot)" % m["chosen"], marks=[(pw, (1, 1, 0), 6)],
                           extra=[f"his hand halfway along its {m['turn_total_deg']:.0f}-degree turn from the cup to the inverted end; seated {m['seat']['her_in_his_mm']:.1f}/{m['seat']['his_in_hers_mm']:.1f} mm deep, her q {m['seat']['anchor_cm']:.1f} cm off p"]); rows.append(im)
    F = {r["frame"]: r for r in json.loads((M28 / "frames28.json").read_text())["frames"]}
    R180, W180, p, q = E8.hand_end_rel(KL, KF); spec_end = H.SPEC["her_hook"]
    for fr, key, title in ((1292, "endA", "END A count 5.75: the prescribed end hold where both arms still reach it (the couple 0.81 m shoulder to shoulder)"),
                           (1320, "endB", "END B count 7.15: the prescribed end. His arm reaches it; HERS CAN'T (drawn at her least-bad elbow, past the injury line)")):
        e = F[fr]["180"]; st = E8.setup(C, fr); f, nn = E8.his_target(st["L"]); Rh = KL.Rw(f, nn)
        ph = P8.Phase(C, KL, KF, fr, Rh, np.array(e["W"]), np.array(e["E"]), "his_cup", R180, W180, spec_end, seat=(p, q))          # (seated; her elbow re-solved on her circle)
        pw = Rh @ p + np.array(e["W"]); im, reads[key] = row(ph, title, marks=[(pw, (1, 1, 0), 5)], extra=[f"shoulders {F[fr]['shoulders_m']:.2f} m apart; both arms feasible at {e.get('both', 0)} of {e.get('his_ok')} of his feasible wrists"]); rows.append(im)
    best = None
    for nm in ("near28_1320.json", "near28_1320_b.json"):          # (his hand turned off the prescription, her pivot 0-210 either way)
        if not (M28 / nm).exists(): continue
        for th, v in json.loads((M28 / nm).read_text())["nearest"].items():
            if v and (best is None or max(v["angles"].values()) < max(best[1]["angles"].values())): best = (int(th), v)
    if best:
        th, v = best; Rh = np.array(v["his_R"]); Wh = np.array(v["his_W"]); R_rel = Rh.T @ np.array(v["her_R"]); W_rel = Rh.T @ (np.array(v["her_W"]) - Wh)
        ph = P8.Phase(C, KL, KF, 1320, Rh, Wh, np.array(v["his_E"]), "his_cup", R_rel, W_rel, spec_end, seat=(p, q)); a = v["angles"]
        im, reads["endC"] = row(ph, f"END C count 7.15: the nearest feasible end: his hand {max(a.values()):.0f} degrees off the prescription, her pivot {th}", marks=[(Rh @ p + Wh, (1, 1, 0), 5)],
                                extra=[f"his palm {a['palm_off_away_deg']:.0f} off away-from-her, fingers {a['fingers_off_out_deg']:.0f} off out-to-his-side, thumb {a['thumb_off_down_deg']:.0f} off down",
                                       f"scan: his margin {v['his_margin']:.1f} ({v['his_binding']}), hers {v['her_margin']:.1f} ({v['her_binding']}); {v['both']} wrists"]); rows.append(im)
    S = Image.new("RGB", (rows[0].size[0], sum(r.size[1] for r in rows) + 24), (0, 0, 0)); ImageDraw.Draw(S).text((6, 6), "Round 28 checkpoint: the tuck's hold on QH8a6's bodies (QH8d bake), lead2 left hand (blue), follow3 right hand (rose); yellow ring: the pivot point", fill=(255, 255, 255))
    y = 24
    for r in rows: S.paste(r, (0, y)); y += r.size[1]
    S.save(OUT); (M28 / "checkpoint28_reads.json").write_text(json.dumps(reads, indent=1, default=str)); print("wrote", OUT)


if __name__ == "__main__":
    main()
