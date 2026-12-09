"""Round 20 (human interventions 62, 64, 65; decisions 190-192): the tuck palm to palm into an inverted hold, one chain per couple.
From the palms entry (palm to palm, his fingers up) her hand turns 45 degrees clockwise as she sees it (round 19's column 2) over the counts
before her turn (the rise, keyed by count_u); then, keyed by her body's turn (turn_body_deg, her shoulders' yaw), her palm stays on his
while her hand turns on about his palm's normal by psi and slides a little on his palm (sr to her right, su up, cm), chosen from her
shoulder (reach_QG0) to keep her wrist within the palms' limits, smoothly; she ends facing him in the inverted hold, held to the tuck's end.
Her fingers lightly bent and together (fingers=, default 8,5,3), as on round 19's sheet.

Her hand's pose depends only on (psi, sr, su) and its seat along his palm's normal, not on the turn, so:
  table  part=i/n    the contact table: for each state on the grid (psi every 15 deg from psimin to psimax, sr and su on slides=), the
                     seat (bisected along his palm's normal to the contact measure's deepest point, target 1 mm) and its measure
                     (deepest, touch, gap, sandwiched, his index on her back): writes m20/table/<couple>__table.part<i>.json
  build              the reach path over the turn (a Viterbi every 10 degrees: past the palms' limits, then the gate's, then her wrist's
                     whole bend and her forearm's twist, from her shoulder at every tuck; only states the table finds resting and never
                     sandwiched; smooth in psi and the slides), keys every 1 degree (psi and slides by pchip, the seat a pchip through the
                     path's table seats), the rise chain (count_u 0..1), the start; writes m20/<out>/<couple>__main__palm.json, __rise.json
  .venv/bin/python scratch/m3_dance/grip2/m20/palm20.py <lead>__<follow> table|build "tucks=<k1;k2>" [part=i/n] [out=palm_<x>] [turnkey=turn_body_deg]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2"); import torch as _torch; _torch.set_num_threads(2)
import sys, json, math, time, re, glob
from pathlib import Path
M20 = Path(__file__).resolve().parent; G = M20.parent; ROOT = M20.parents[3]
sys.path.insert(0, str(G / "m4")); sys.path.insert(0, str(G / "m3")); sys.path.insert(0, str(G)); sys.path.insert(0, str(M20))
_a0 = list(sys.argv); COUPLE = _a0[1]; MODE = _a0[2]; l, f = COUPLE.split("__")
opt = lambda n, d=None: next((a.split("=", 1)[1] for a in _a0 if a.startswith(n + "=")), d)
JJ = json.loads((G / "m3/jobs.json").read_text()); i_ = next(i for i, j in enumerate(JJ) if j["pairing"] == [l, f] and j["pair"] == "main" and j["hold"] == "I" and j["tension"] == "stretch")
sys.argv = [_a0[0], str(G / "m3/jobs.json"), str(i_)]
from batch import *
from pose import sdist
from angle import mesh_mem
from scipy.spatial.transform import Rotation as Rn, Slerp
from scipy.interpolate import PchipInterpolator
import plan as PLN
H = build(JJ[i_]); t0 = time.time()
_TC, _tp0 = {}, PLN.tips; PLN.tips = lambda P_: _TC[id(P_)] if id(P_) in _TC else _TC.setdefault(id(P_), _tp0(P_))
PT = next(p for p in (G / "m12/palms_final" / f"{COUPLE}__main__palms.json", G / "m11/palms_final" / f"{COUPLE}__main__palms.json", G / "m6/palms_final" / f"{COUPLE}__main__palms.json") if p.exists())
q0 = load(json.loads(PT.read_text())["pose"]); NAME = f"{COUPLE}__main__palm"
def mats(q):
    with torch.no_grad():
        _, _, ML, MF = H.hands(dict(q, tilt=0))
    return {k: v.numpy() for k, v in ML.items()}, {k: v.numpy() for k, v in MF.items()}
def rel_of(q): ML, MF = mats(q); return np.linalg.inv(ML[H.L.side + "Hand"]) @ MF[H.F.side + "Hand"]
def palm_pt(q): ML, MF = mats(q); return 50.0 * (MF[H.F.side + "Hand"][:3, 3] + MF[H.F.side + "HandMiddle1"][:3, 3])
def his_palm(q): ML, MF = mats(q); return 50.0 * (ML[H.L.side + "Hand"][:3, 3] + ML[H.L.side + "HandMiddle1"][:3, 3])
def her_R(q): RL, RF = H.base(0.0, float(q["pitch"])); return Rn.from_rotvec(np.asarray(q["rot"].numpy(), float) * np.pi / 180).as_matrix() @ RF
def set_R(q, Rw):
    P = palm_pt(q); RL, RF = H.base(0.0, float(q["pitch"])); q = dict(q); q["rot"] = T_(Rn.from_matrix(Rw @ RF.T).as_rotvec() * 180 / np.pi); q["k"] = q["k"] + T_(P - palm_pt(q)); return q
def _rqp(qh_): return (M20 / f"reach_{qh_}.json") if (qh_.endswith("L") and (M20 / f"reach_{qh_}.json").exists()) else (ROOT / f"scratch/m3_dance/r42/out/reach_{qh_}.json")          # (round 21: a lifted rows file (lift21.py) from m20)
def moved(q, v): q = dict(q); q["k"] = q["k"] + T_(np.asarray(v, float)); return q
# ---- directions in the model: his fingers' line (UP), his palm's normal toward her (NHER), the way she looks (LOOK), her right (RIGHT)
ML0, MF0 = mats(q0); s_ = H.L.side; k66 = PLN.kp66(H.L, ML0, None); b0 = 24 if s_ == "Left" else 45
tips = np.array([k66[b0 + 4 + 4 * i] for i in (1, 2, 3, 4)]); mcps = np.array([k66[b0 + 1 + 4 * i] for i in (1, 2, 3, 4)])
UP = (tips - mcps).mean(0); UP /= np.linalg.norm(UP)
sy = -1.0 if s_ == "Left" else 1.0; NH = np.array([0.0, sy, 0.0]); NH = NH - UP * (NH @ UP); NH /= np.linalg.norm(NH)
NHER = NH if (palm_pt(q0) - his_palm(q0)) @ NH > 0 else -NH; LOOK = -NHER; RIGHT = np.cross(LOOK, UP); RIGHT /= np.linalg.norm(RIGHT)
FLAT = [float(x) for x in opt("fingers", "8,5,3").split(",")]
def flat(q):
    q = dict(q)
    for n_ in ("FIndex", "FMiddle", "FRing", "FPinky"): v_ = [float(x) for x in q[n_]]; q[n_] = T_([FLAT[0], FLAT[1], FLAT[2], v_[3]])
    return q
QF = flat(q0); PF = palm_pt(QF)
PHIS = None
def pivot_pt(piv):          # (the point her hand turns about: her palm's middle at the entry, his palm's middle, or half way)
    global PHIS
    if PHIS is None: PHIS = his_palm(q0)
    if piv == "fing":          # (round 25: about her fingers' line: her middle finger's middle joint at the entry (flat fingers), where her fingers lie on his)
        return 100.0 * mats(QF)[1][H.F.side + "HandMiddle2"][:3, 3]
    return PF if piv == "hers" else (PHIS if piv == "his" else (PF + PHIS) / 2)
def pose(psi, sr=0.0, su=0.0, nu=0.0, piv="hers"):          # (psi: her hand's turn about his palm's normal, clockwise as she sees it, about her palm's middle at the entry; sr, su: slide on his palm, cm to her right and up; nu: seat along his palm's normal, mm toward her)
    Rz = Rn.from_rotvec(LOOK * math.radians(psi)).as_matrix(); q = set_R(QF, Rz @ her_R(QF)); Pv = pivot_pt(piv); q = moved(q, Pv + Rz @ (PF - Pv) - palm_pt(q)); return moved(q, RIGHT * sr + UP * su + NHER * nu / 10.0)
def measure(q):
    m = CM.measure(dict(mesh_mem(H, q, TILT)), H.L.side, H.F.side, None, False); sc = m["sandwich"]
    return {"deepest": max(m["hers"]["deepest_mm"], m["his"]["deepest_mm"]), "touch": m["hers"]["area_1mm_cm2"], "gap": round(max(m["hers"]["nearest_mm"], 0.0), 2), "sandwiched": bool(sc["sandwiches"]), "index_on_back": sc["his_index_on_her_back_cm2"], "ok": bool(sc["ok"])}
def seat(psi, sr, su, piv="hers", target=float(opt("target", 1.0))):          # (bisect nu so that the measure's deepest point is about target mm: deeper toward him (negative nu))
    lo, hi = -14.0, float(opt("seathi", 10.0)); mh = measure(pose(psi, sr, su, hi, piv))
    if mh["deepest"] > target: return hi, mh          # (still deep 1 cm out: no rest here)
    ml = measure(pose(psi, sr, su, lo, piv))
    if ml["deepest"] <= target: return lo, ml          # (never reaches: floating)
    for _ in range(int(opt("bisect", 7))):
        mid = 0.5 * (lo + hi); mm = measure(pose(psi, sr, su, mid, piv))
        if mm["deepest"] > target: lo = mid
        else: hi = mid; mh = mm
    return hi, mh
if MODE == "sheet":          # (sheet chain=<palm json> out=<jpg name in renders/m5/grip2/round20>: the key sheet, from her side, his side, above and her right side, as round 19's)
    import view, geo
    from PIL import Image, ImageDraw, ImageFont
    CP = ROOT / opt("chain"); C = json.loads(CP.read_text()); OUTJ = (ROOT / "renders/m5/grip2/round20" / opt("jpg")).resolve(); assert OUTJ.parent == (ROOT / "renders/m5/grip2/round20").resolve()
    if opt("keyat"):          # (keyat=i,j,..: an exit chain's sheet: the start and these keys, labelled by count)
        cols = [("Count " + str(C["swivel"]["counts"][0]) + ": the inverted hold", load(json.loads((ROOT / C["from"]).read_text())["pose"]))] + [(f"Count {C['keys'][int(i)]['count']:.2f}: {C['keys'][int(i)]['at']}", load(C["keys"][int(i)]["pose"])) for i in opt("keyat").split(",")]
    else:
        RC = json.loads(CP.with_name(CP.stem + "__rise.json").read_text()); KT = {k_["turn_deg"]: k_ for k_ in C["keys"]}; TM = float(C["palm20"]["turn_max"])
        cols = [("The palms entry (the rise starts, count 3.0)", q0), ("Rise half way", load(RC["keys"][44]["pose"])), ("Her turn starts: her hand 45° clockwise", load(json.loads((ROOT / C["from"]).read_text())["pose"]))]
        for T in [float(x) for x in opt("turns", "45,90,135,180,270").split(",")] + [float(round(TM))]:
            k_ = KT[min(KT, key=lambda t_: abs(t_ - T))]; cols.append((f"Her body turned {k_['turn_deg']:g}°: her hand at {k_['psi_deg']:g}°" + (" (the inverted hold)" if T == float(round(TM)) else ""), load(k_["pose"])))
    Z = [dict(mesh_mem(H, q, TILT)) for _, q in cols]
    z0 = Z[0]; hk = np.asarray(z0["kL"])[24:45] if not np.isnan(np.asarray(z0["kL"])[24]).any() else np.asarray(z0["kL"])[45:66]
    y = hk[9] - hk[0]; y /= np.linalg.norm(y); t = hk[5] - hk[17]; t -= y * (t @ y); t /= np.linalg.norm(t); n = np.cross(y, t)
    if (np.asarray(z0["B"]).mean(0) - np.asarray(z0["A"]).mean(0)) @ n < 0: n = -n
    R = np.cross(-n, y); R /= np.linalg.norm(R); ctr = (np.asarray(z0["A"]).mean(0) + np.asarray(z0["B"]).mean(0)) / 2 - y * 0.005
    ROWS = [("From her side (behind her hand, looking toward him)", n, y), ("From his side (behind his hand, looking toward her)", -n, y), ("From above (her side at the top)", y + n * 0.02, n), ("From her right side", R, y)]
    TW = TH = int(opt("tile", 330)); SPAN = 0.27; HEAD, LEFTW = 120, 170
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20); f_ = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15); fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    S = Image.new("RGB", (LEFTW + TW * len(cols), HEAD + TH * len(ROWS) + 40), (24, 24, 24)); D = ImageDraw.Draw(S)
    D.text((10, 8), f"Round 20: {COUPLE} " + (f"the exit from the inverted hold ({C['to_note']})" if opt("keyat") else "tuck, palm to palm into the inverted hold (human interventions 65)") + ". His left hand tan, her right hand pink.", fill=(240, 240, 240), font=fb)
    D.text((10, 36), ("Keyed by count (20 frames a count). The inverted hold is held to the release; her hand leaves his, turns in the air (her forearm carrying the turn) and lands by the hand-off's path in reverse." if opt("keyat") else "Her hand's angle on his palm: clockwise as she sees it, 0 = palm to palm with fingers up. Keyed by her body's turn (her shoulders' yaw, clockwise from above)."), fill=(200, 200, 200), font=f_)
    def wrap(s__, w=36):
        o_, ln = [], ""
        for wd in s__.split():
            if len(ln) + len(wd) + 1 > w: o_.append(ln); ln = wd
            else: ln = (ln + " " + wd).strip()
        return o_ + [ln]
    for ci, (lab, _) in enumerate(cols):
        for li, ln in enumerate(wrap(lab)[:3]): D.text((LEFTW + ci * TW + 6, 62 + li * 17), ln, fill=(255, 225, 120), font=f_)
    def proj(p_, eye, tgt, up):
        fw = np.asarray(tgt, float) - eye; fw /= np.linalg.norm(fw); r_ = np.cross(fw, up); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, fw); sc = TW / SPAN; d_ = np.asarray(p_) - tgt; return (TW / 2 + d_ @ r_ * sc, TH / 2 - d_ @ u_ * sc), float(d_ @ fw)
    for ri, (rlab, edir, up) in enumerate(ROWS):
        for li, ln in enumerate(wrap(rlab, 16)): D.text((8, HEAD + ri * TH + 16 + li * 19), ln, fill=(160, 220, 255), font=f_)
        eye = ctr + edir / np.linalg.norm(edir) * 0.4
        for ci, z in enumerate(Z):
            im = view.view([(np.asarray(z["A"]), geo.tri(z["AF"]), (.85, .6, .45)), (np.asarray(z["B"]), geo.tri(z["BF"]), (.95, .78, .78))], eye, ctr, (TW, TH), SPAN, up=tuple(up)); d = ImageDraw.Draw(im)
            (x0, y0), _ = proj(ctr - y * 0.09 - R * 0.025, eye, ctr, up); (x1, y1), _ = proj(ctr - y * 0.09 + R * 0.04, eye, ctr, up)
            if math.hypot(x1 - x0, y1 - y0) > 20:
                d.line([(x0, y0), (x1, y1)], fill=(120, 230, 120), width=3); v_ = np.array([x1 - x0, y1 - y0]) / math.hypot(x1 - x0, y1 - y0); p_ = np.array([-v_[1], v_[0]])
                d.polygon([(x1, y1), tuple(np.array([x1, y1]) - v_ * 12 + p_ * 7), tuple(np.array([x1, y1]) - v_ * 12 - p_ * 7)], fill=(120, 230, 120)); d.text((min(x0, x1), y1 + 6), "her right", fill=(120, 230, 120), font=fs)
            else: d.text((6, TH - 20), "her right: " + ("toward you" if proj(ctr + R * 0.05, eye, ctr, up)[1] < 0 else "away"), fill=(120, 230, 120), font=fs)
            S.paste(im, (LEFTW + ci * TW, HEAD + ri * TH))
    D.text((10, HEAD + TH * len(ROWS) + 12), f"Chain {CP.relative_to(ROOT)}" + ("" if opt("keyat") else f"; the rise {CP.stem}__rise.json (count_u). Her fingers lightly bent and together."), fill=(190, 190, 190), font=fs)
    S.save(OUTJ, quality=90); print(OUTJ, S.size); sys.exit(0)
if MODE == "faskcheck":          # (round 21, faskcheck chain=<turn chain> rows=<rig rows with forearm_played_in_his_hand_3x3> tuck="lead2/follow3 at 60" frames=f1,f2,..: at each frame her hand as the chain gives it at the row's turn (or the rows' her_hand_in_his_hand_4x4 with played4x4), measured rigid (her forearm's share riding her hand bone) and with her palm skinned by the rig's played forearm (faskin17); prints both)
    import wrist17 as W_; import faskin17 as FS_; RELA_, NLA_, TLA_ = W_.rest_axes(COUPLE)
    Cq = json.loads((ROOT / opt("chain")).read_text()); KC_ = sorted([(float(k_["turn_body_deg"]), k_) for k_ in Cq["keys"]], key=lambda x: x[0]); RW = {r_["frame"]: r_ for r_ in json.loads((ROOT / opt("rows")).read_text())[opt("tuck")]["rows"]}
    m0 = measure(load(KC_[0][1]["pose"])); FS_.install(H, W_, RELA_, NLA_, TLA_)
    for f_ in [int(x) for x in opt("frames").split(",")]:
        r_ = RW[f_]; T_ = float(r_.get("turn_body_deg") or 0.0); k_ = min(KC_, key=lambda x: abs(x[0] - T_))[1]; q = load(k_["pose"])
        FS_.CUR["row"] = None; a_ = measure(q); FS_.CUR["row"] = {"forearm_rot": r_["forearm_played_in_his_hand_3x3"]}; b_ = measure(q); FS_.CUR["row"] = None
        fw_, dw_, ang_, _ = W_.reading(rel_of(q)[:3, :3], r_["forearm_played_in_his_hand_3x3"], RELA_, NLA_, TLA_)
        print("FC", f_, "turn", round(T_, 1), "key", k_["turn_deg"], "psi", k_.get("psi_deg"), "rigid deepest", a_["deepest"], "played-forearm deepest", b_["deepest"], "wrist", round(fw_, 1), round(dw_, 1), flush=True)
    sys.exit(0)
if MODE == "seatpose":          # (round 22, seatpose key=<table key> out=<json under m20>: a contact table's seat as a pose file (palm20's pose() at the table's nu), for rise-mode carriers)
    import glob as _g; TT_ = {}
    for f_ in sorted(_g.glob(str(M20 / "table" / f"{COUPLE}__table*.part*.json"))): TT_.update(json.loads(Path(f_).read_text()))
    k_ = opt("key"); t_ = TT_[k_]; pv_ = k_.split(":")[0] if ":" in k_ else "hers"; ps_, sr_, su_ = (float(x) for x in k_.split(":")[-1].split(","))
    q = pose(ps_, sr_, su_, float(t_["nu"]), pv_); OUTS_ = M20 / opt("out"); assert OUTS_.resolve().parent.parent == M20.resolve() and OUTS_.suffix == ".json"
    OUTS_.write_text(json.dumps({"pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist(), "note": f"the contact table's seat {k_} (nu {t_['nu']} mm)"})); print("SEAT", k_, OUTS_); sys.exit(0)
if MODE == "tipsof":          # (round 21, tipsof chain=<chain json> [key=0] out=<json under m20>: her five fingertips (thumb, index, middle, ring, little) in her hand bone's frame at a key's pose, for the whole-hand read's fingertip steps (handread21 tips=))
    C = json.loads((ROOT / opt("chain")).read_text()); q = load(C["keys"][int(opt("key", 0))]["pose"]); ML, MF = mats(q); k = PLN.kp66(H.F, MF, None); bb = 24 if H.F.side == "Left" else 45; Mi = np.linalg.inv(MF[H.F.side + "Hand"])
    T5 = [np.round((Mi @ np.r_[k[bb + 4 + 4 * i], 1.0])[:3], 5).tolist() for i in range(5)]; OUTT = M20 / opt("out"); assert OUTT.parent == M20 and OUTT.suffix == ".json"
    OUTT.write_text(json.dumps({"chain": opt("chain"), "key": int(opt("key", 0)), "her_fingertips_in_her_hand_bone_m": T5, "order": ["thumb", "index", "middle", "ring", "little"]})); print("TIPS", T5); sys.exit(0)
if MODE == "holdon":          # (round 21, the coordinator's C2: holdon from=<turn chain> to=<chain whose hold to end in> [c0=5.75] [c1=6.2] [cend=6.9] out=palm_<x>: the inverted hold goes on BY COUNT, not by her turn (whose rows play to and fro over 391-403 in the hold): from the first chain's last state (psi and palm middle) to the second's, smoothstep over counts c0..c1, then held to cend; keys every 0.05 count, turn_deg = (count - c0) x 100 (a pseudo-degree, like the exits'); writes <out>/lead2__follow3__main__holdon.json)
    OUTP = M20 / opt("out", "palm_h"); OUTP.mkdir(exist_ok=True); assert re.fullmatch(r"palm_[a-z0-9_]+", OUTP.name)
    c0, c1, ce = float(opt("c0", 5.75)), float(opt("c1", 6.2)), float(opt("cend", 6.9))
    PA = json.loads((ROOT / opt("from")).read_text())["palm20"]["path_every_10deg"][-1]; PB = json.loads((ROOT / opt("to")).read_text())["palm20"]["path_every_10deg"][-1]
    assert PA["pivot"] == PB["pivot"] == "hers", (PA["pivot"], PB["pivot"])
    def hq(w):
        w2 = w * w * (3 - 2 * w); q = pose(PA["psi"] + (PB["psi"] - PA["psi"]) * w2); return moved(q, np.asarray(PA["pc"], float) + (np.asarray(PB["pc"], float) - np.asarray(PA["pc"], float)) * w2 - palm_pt(q))
    q0h = hq(0.0); NAMEH = "lead2__follow3__main__holdon"; fromp = OUTP / f"{NAMEH}__start.json"
    fromp.write_text(json.dumps({"pose": rel(q0h), "her_hand_in_his_hand_bone": np.round(rel_of(q0h), 5).tolist(), "note": f"the turn chain's last state ({PA['psi']} deg) at count {c0}"}))
    keys = []
    for cnt in np.arange(c0 + 0.05, ce + 1e-6, 0.05):
        w = min(max((cnt - c0) / (c1 - c0), 0.0), 1.0); q = hq(w); w2 = w * w * (3 - 2 * w)
        keys.append({"at": f"count {cnt:.2f}" + (" held" if w >= 1.0 else ""), "count": round(float(cnt), 5), "count_u": round(float((cnt - c0) / (ce - c0)), 6), "turn_deg": round(float((cnt - c0) * 100.0), 4), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist(), "psi_deg": round(PA["psi"] + (PB["psi"] - PA["psi"]) * w2, 2)})
    out = {"name": NAMEH, "from": str(fromp.relative_to(ROOT)), "to": opt("to"), "swivel": {"kind": "palm20 holdon: the inverted hold goes on by count", "counts": [c0, ce], "turn_on_counts": [c0, c1], "psi_from_to": [PA["psi"], PB["psi"]], "palm_middle_from_to_cm": [PA["pc"], PB["pc"]],
           "axis_in_his_hand_bone": (np.linalg.inv(ML0[s_ + "Hand"])[:3, :3] @ LOOK).tolist(), "note": "keyed by count (turn_deg = (count - c0) x 100); from c0 it replaces the turn chain (whose last state it starts from); held from c1 to the tuck's end, where the exit starts"},
           "keys": keys, "between": [], "order": [["key", k_["at"], "-"] for k_ in keys], "ends": {}}
    (OUTP / f"{NAMEH}.json").write_text(json.dumps(out)); print("T", NAMEH, len(keys), "keys", PA["psi"], "->", PB["psi"], "pc step cm", round(float(np.linalg.norm(np.asarray(PB["pc"]) - np.asarray(PA["pc"]))), 2)); sys.exit(0)
if MODE == "keyedit":          # (round 24, keyedit chain=<chain json> field=u_time|count prof=<json: [{"t", "a", "b"}]> [extra=t1,t2,..] [shift=<json [{"t", "v_his_cm": [x,y,z]}]>] out=<folder under m20>: every key's hand turned at her wrist by a about its own long axis (wrist to middle knuckle) and then b about her palm's normal (airjoint23's turns, interpolated by the key's field), optionally shifted (cm, in his hand bone's frame); extra= adds keys after the last, copies of it at those field values, turned as the profile says; the rest of the chain and its folder's other files copied)
    import shutil as _sh
    SRC = ROOT / opt("chain"); CH_ = json.loads(SRC.read_text()); FLD = opt("field", "u_time"); OUTK = M20 / opt("out"); assert OUTK.parent == M20 and re.fullmatch(r"(build|exit|palm)_[a-z0-9_]+", OUTK.name), OUTK; OUTK.mkdir(exist_ok=True)
    PR = sorted(json.loads((ROOT / opt("prof")).read_text()), key=lambda x: x["t"]); SH = sorted(json.loads((ROOT / opt("shift")).read_text()), key=lambda x: x["t"]) if opt("shift") else None
    KNk = np.asarray(json.loads((G / "m23/knuckles23.json").read_text())[opt("beat", "60")]["wrist_index_middle_little_mcp_in_her_hand_bone_m"], float)
    AWXk = np.asarray([float(x) for x in opt("awayaxis", "0.5979,-0.5166,0.6129").split(",")], float); AWXk = AWXk / np.linalg.norm(AWXk)          # (off his palm toward her, his hand bone's frame)
    def prof(t):
        ts = [x["t"] for x in PR]; return float(np.interp(t, ts, [x["a"] for x in PR])), float(np.interp(t, ts, [x["b"] for x in PR]))
    def shiftv(t):
        if SH is None: return np.zeros(3)
        ts = [x["t"] for x in SH]; return np.array([np.interp(t, ts, [x["v_his_cm"][j] for x in SH]) for j in range(3)])
    def edit(k_, t):
        a_, b_ = prof(t); v_ = shiftv(t)
        if abs(a_) < 1e-6 and abs(b_) < 1e-6 and not v_.any(): return dict(k_)
        q = load(k_["pose"]); MLq, MFq = mats(q); Mh = MFq[H.F.side + "Hand"]; wr0 = Mh[:3, 3] * 100.0
        hax = Mh[:3, :3] @ (KNk[2] - KNk[0]); hax = hax / np.linalg.norm(hax); kl = Mh[:3, :3] @ (KNk[3] - KNk[1]); pn = np.cross(hax, kl); pn = pn / np.linalg.norm(pn)
        Rw = Rn.from_rotvec(pn * math.radians(b_)).as_matrix() @ Rn.from_rotvec(hax * math.radians(a_)).as_matrix() @ her_R(q); q2 = set_R(q, Rw)          # (set_R turns her hand about her palm's middle)
        v_ = v_ + float(opt("rolllift", 0.0)) * abs(math.sin(math.radians(a_))) * AWXk          # (rolllift=cm: lifted off his palm by cm x |sin(roll)|, as airjoint23 rolllift=)
        wr1 = mats(q2)[1][H.F.side + "Hand"][:3, 3] * 100.0; q2 = moved(q2, (wr0 - wr1 if opt("pivot", "wrist") == "wrist" else 0.0) + MLq[H.L.side + "Hand"][:3, :3] @ v_)          # (pivot=palm: keep set_R's palm-middle pivot)
        return dict(k_, pose=rel(q2), her_hand_in_his_hand_bone=np.round(rel_of(q2), 5).tolist(), keyedit={"turn_long_axis_deg": round(a_, 2), "turn_palm_normal_deg": round(b_, 2), "shift_his_cm": np.round(v_, 2).tolist()})
    KS = [edit(k_, float(k_[FLD])) for k_ in CH_["keys"]]; last = CH_["keys"][-1]
    for t in ([float(x) for x in opt("extra").split(",")] if opt("extra") else []):
        k2 = dict(last); k2[FLD] = t; k2["at"] = f"{last['at']} (held, {FLD} {t:g})"; KS.append(edit(k2, t))
    out_ = dict(CH_, keys=KS, keyedit={"from": opt("chain"), "field": FLD, "prof": PR, "shift": SH, "extra": opt("extra")}); held = [o_ for o_ in CH_.get("order", []) if o_[1] not in [k_["at"] for k_ in CH_["keys"]]]
    out_["order"] = [["key", k_["at"], "-"] for k_ in KS] + held
    for f_ in SRC.parent.glob("*.json"):
        if f_.name != SRC.name and not (OUTK / f_.name).exists(): _sh.copy(f_, OUTK / f_.name)
    (OUTK / SRC.name).write_text(json.dumps(out_)); print("KE", OUTK / SRC.name, len(KS), "keys;", sum(1 for k_ in KS if "keyedit" in k_), "edited"); sys.exit(0)
if MODE == "holdpath":          # (round 23, holdpath path=<m23/seatpath23 json> [c0=] [cend=] out=palm_<x>: the hold-on by count from the joint check's seat path (seatpath23: her hand's resting seat per frame, chosen so an injury-free elbow exists at every frame): a key every 0.05 count from c0 to cend, each the seat of the path's frame at that count (the nearest count at or before), built by pose() at its table seat; the format of holdon's (from= start pose, keys by count))
    OUTP = M20 / opt("out", "palm_hp"); assert re.fullmatch(r"palm_[a-z0-9_]+", OUTP.name); OUTP.mkdir(exist_ok=True)
    SP = json.loads((ROOT / opt("path")).read_text()); PTH = sorted(SP["path"], key=lambda x: x["count"])
    TABh = {}
    for fp in sorted((M20 / "table").glob(f"{COUPLE}__table*.part*.json")): TABh.update(json.loads(fp.read_text()))
    c0, ce = float(opt("c0", PTH[0]["count"])), float(opt("cend", PTH[-1]["count"]))
    def seat_at(c): cand = [x for x in PTH if x["count"] <= c + 1e-6]; return (cand[-1] if cand else PTH[0])["seat"]
    def qseat(k_):
        pv, rest = (k_.split(":") if ":" in k_ else ("hers", k_)); a_ = [float(x) for x in rest.split(",")]; return pose(a_[0], a_[1], a_[2], TABh[k_]["nu"], pv)
    q0h = qseat(seat_at(c0)); NAMEH = "lead2__follow3__main__holdon"; fromp = OUTP / f"{NAMEH}__start.json"
    fromp.write_text(json.dumps({"pose": rel(q0h), "her_hand_in_his_hand_bone": np.round(rel_of(q0h), 5).tolist(), "note": f"the seat path's seat at count {c0} ({seat_at(c0)})"}))
    keys = []; QC = {}
    for cnt in np.arange(c0 + 0.05, ce + 1e-6, 0.05):
        k_ = seat_at(float(cnt))
        if k_ not in QC: QC[k_] = qseat(k_)
        q = QC[k_]; keys.append({"at": f"count {cnt:.2f} seat {k_}", "count": round(float(cnt), 5), "count_u": round(float((cnt - c0) / (ce - c0)), 6), "turn_deg": round(float((cnt - c0) * 100.0), 4), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist(), "seat": k_})
    out = {"name": NAMEH, "from": str(fromp.relative_to(ROOT)), "swivel": {"kind": "palm20 holdpath: the hold-on by count from the joint check's seat path (round 23)", "counts": [c0, ce], "seat_path": opt("path"), "seats": [x["seat"] for x in keys],
           "axis_in_his_hand_bone": (np.linalg.inv(ML0[s_ + "Hand"])[:3, :3] @ LOOK).tolist(), "note": "keyed by count (turn_deg = (count - c0) x 100); each key is a resting table seat"},
           "keys": keys, "between": [], "order": [["key", k_["at"], "-"] for k_ in keys], "ends": {}}
    (OUTP / f"{NAMEH}.json").write_text(json.dumps(out)); print("T", NAMEH, len(keys), "keys", len(QC), "seats"); sys.exit(0)
if MODE == "exit":          # (exit beat=60|84 out=exit_<x>: the inverted hold's exit by a brief release (reach_QH4: turning back on his palm is out of reach after her turn). Keyed by count: the inverted hold (palm_g's end) held from c0 to cr; a release over relen counts to the hand-off's 'unhook 6/6' (10 mm apart), her hand lifted liftcm along his palm's normal on the way, her fingers blended; then the hand-off backwards (rig_table16 chain_I_to_palms_b<beat>: unhook 5/6 .. 1/6, touching, hooking in) to the rig's I (60) or M (84), spaced by its own u_time at ftime frames per unit; the target held to c1)
    BEAT = opt("beat"); OUTP = M20 / opt("out", "exit_b"); OUTP.mkdir(exist_ok=True); assert re.fullmatch(r"exit_[a-z0-9_]+", OUTP.name)
    c0, cr, relen, c1 = float(opt("c0", 6.9)), float(opt("cr", 7.25)), float(opt("relen", 0.25)), float(opt("c1", 8.95)); LIFTC = float(opt("liftcm", 1.2)); FT = float(opt("ftime", 28.0))
    PG = json.loads((M20 / f"{opt('pg', 'palm_g')}/lead2__follow3__main__palm.json").read_text()); KT = {k_["turn_deg"]: k_ for k_ in PG["keys"]}; qinv = load(KT[float(opt("invturn", 403.0))]["pose"])          # (round 21, pg=<palm folder>: the inverted hold from another turn chain (option (b)))
    if opt("holdfrom"): qinv = load(json.loads((ROOT / opt("holdfrom")).read_text())["pose"])          # (round 22, holdfrom=<pose json>: the inverted hold as a pose file (D's hold-on's last key))
    HC = json.loads((G / "rig_table16.json").read_text())["pairs"]["lead2"]["follow3"]["pairs"]["main"][f"chain_I_to_palms_b{BEAT}"]
    HK = sorted(HC["keys"], key=lambda k_: float(k_["u_time"])); i6 = [k_["at"] for k_ in HK].index("unhook 6/6"); q6 = load(HK[i6]["pose"]); tgt = json.loads((ROOT / HC["from"]).read_text()); qt = load(tgt["pose"])
    keys = []
    def put(q, cnt, lab): keys.append({"at": lab, "count": round(cnt, 5), "count_u": round((cnt - c0) / (c1 - c0), 6), "turn_deg": round((cnt - c0) * 100.0, 4), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist()})
    for cnt in np.arange(c0 + 0.05, cr + 1e-6, 0.05): put(qinv, float(cnt), "the inverted hold, held")
    Ra, Rb = her_R(qinv), her_R(q6); Pa, Pb = palm_pt(qinv), palm_pt(q6); NR = int(round(relen / 0.05)) * 2; STAGED = "staged" in _a0
    FING = [n_ for n_ in q6 if n_[0] in "LF" and n_[1:] in ("Index", "Middle", "Ring", "Pinky", "Thumb")]          # (both hands' fingers and thumbs blend: his hand's grip is the hand-off's at the far end)
    PRE = [float(x) for x in opt("precurl").split(",")] if opt("precurl") else None          # (round 21, precurl=k,f: her fingers move fraction f of the way from the release's end pose's curl to the hold's over the release's last k frames, and every hook key's fingers move f of their way to the hold's: the curl starts in the air and the hook's own finger travel shrinks to 1-f)
    FINGF = [n_ for n_ in FING if n_[0] == "F"]
    def curl_(q):
        if not PRE: return q
        q = dict(q)
        for n_ in FINGF: q[n_] = q[n_] + (qt[n_] - q[n_]) * PRE[1]
        return q
    def rel_pose(w):
        if STAGED:          # (staged: off his palm along its normal first (to liftcm by w = 0.25), turned in the air (0.25-0.75), then in to the hand-off's 'unhook 6/6' (0.75-1))
            wl = min(1.0, w / 0.25); wr_ = min(1.0, max(0.0, (w - 0.25) / 0.5)); wi = min(1.0, max(0.0, (w - 0.75) / 0.25)); wr2 = wr_ * wr_ * (3 - 2 * wr_)
            q = set_R(qinv, Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rb])))([wr2]).as_matrix()[0])
            for n_ in FING: q[n_] = qinv[n_] + (q6[n_] - qinv[n_]) * wr2
            lift_ = LIFTC * (math.sin(math.pi / 2 * wl) if w < 0.75 else (1 - wi)); P_ = Pa + (Pb - Pa) * wr2 + NHER * lift_; return moved(q, P_ - palm_pt(q))
        w2 = w * w * (3 - 2 * w); q = set_R(qinv, Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rb])))([w2]).as_matrix()[0])
        for n_ in FING: q[n_] = qinv[n_] + (q6[n_] - qinv[n_]) * w2
        return moved(q, Pa + (Pb - Pa) * w2 + NHER * LIFTC * math.sin(math.pi * w) - palm_pt(q))
    PL = [float(x) for x in opt("plan", "").split(",")] if opt("plan") else None          # (plan=L,h,E: the clear release: off his palm L cm along its normal, through a point h cm up his fingers' line, to E cm out from the hand-off's 'unhook 6/6' along its outward direction, then in to it (a cubic Bezier); her hand turned (smoothstep) between 0.15 and 0.85 of the way, both hands' fingers blended)
    OUTD = (Pb - his_palm(q0)); OUTD = OUTD / np.linalg.norm(OUTD)
    def plan_pose(w, L_, h_, E_):
        C0, C1, C2, C3 = Pa, Pa + NHER * L_ + UP * h_ * 0.5, Pb + OUTD * E_ + UP * h_ * 0.5, Pb
        P_ = (1 - w) ** 3 * C0 + 3 * (1 - w) ** 2 * w * C1 + 3 * (1 - w) * w * w * C2 + w ** 3 * C3; wr_ = min(1.0, max(0.0, (w - 0.15) / 0.7)); wr2 = wr_ * wr_ * (3 - 2 * wr_)
        q = set_R(qinv, Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rb])))([wr2]).as_matrix()[0])
        for n_ in FING: q[n_] = qinv[n_] + (q6[n_] - qinv[n_]) * wr2
        return moved(q, P_ - palm_pt(q))
    if "plansearch" in _a0:          # (plansearch: L, h, E on a grid, each path's poses measured at 11 points: the least gap in its middle (0.2-0.8), the deepest anywhere)
        for L_ in (2.0, 3.0, 4.5):
            for h_ in (0.0, 4.0, 8.0):
                for E_ in (1.0, 2.5):
                    ms = [measure(plan_pose(i / 10, L_, h_, E_)) for i in range(0, 11)]; mid = ms[2:9]
                    print("PS", L_, h_, E_, "min gap mid", min(m_["gap"] for m_ in mid), "deepest", max(m_["deepest"] for m_ in ms[1:]), "sandwich", any(m_["sandwiched"] for m_ in ms), [round(m_["gap"], 1) for m_ in ms], flush=True)
        sys.exit(0)
    if PL: rel_pose = lambda w: plan_pose(w, PL[0], PL[1], PL[2])
    if "probe" in _a0:          # (probe: the release's poses measured, then stop)
        for i in range(0, 21): m_ = measure(rel_pose(i / 20)); print("RP", i / 20, m_["deepest"], m_["gap"], m_["sandwiched"], flush=True)
        sys.exit(0)
    for i in range(1, NR + 1):
        w = i / NR; put(rel_pose(w), cr + relen * w, f"release {i}/{NR}")
    P2L = [float(x) for x in opt("plan2", "").split(",")] if opt("plan2") else None          # (plan2=L,TC: off his palm L cm along its normal, turned in the air while moving to L cm out from the hand-off's 'turn clear TC/24' (along the line from his palm's middle to hers there), then in to that pose; then the hand-off backwards from it: turn clear down to 1/24, unhook 6/6 (10 mm clear), hooking in)
    if P2L:
        L_, TC = P2L[0], int(P2L[1]); itc = [k_["at"] for k_ in HK].index(f"turn clear {TC}/24"); qtc = load(HK[itc]["pose"]); Pc = palm_pt(qtc); Rc = her_R(qtc); OD = Pc - his_palm(qtc); OD = OD / np.linalg.norm(OD)
        keys[:] = [k_ for k_ in keys if not k_["at"].startswith("release")]
        LD = NHER
        if opt("shmix"):          # (shmix=k: the lift heads k parts toward her shoulder (at the release's middle, reach_QH4) to one part along his palm's normal)
            _R4 = json.loads(_rqp(opt('qh', 'QH4')).read_text())[f"lead2/follow3 at {BEAT}"]["rows"]; _rm = min(_R4, key=lambda r_: abs(r_["count"] - (cr + relen / 2)))
            Sm = 100.0 * (ML0[s_ + "Hand"] @ np.r_[np.asarray(_rm["her_shoulder_in_his_hand"]), 1.0])[:3]; dS = (Sm - Pa) / np.linalg.norm(Sm - Pa); LD = NHER + dS * float(opt("shmix")); LD = LD / np.linalg.norm(LD)
        if "smoothpath" in _a0:          # (smoothpath: one spline through the start, the lift point, the bowed middle, the point out from 'turn clear TC/24' (along OD by L, or with appn=<cm> along his palm's normal by that) and that pose, timed by distance (even speed, eased at both ends); her hand turned (smoothstep) between 0.15 and 0.85)
            from scipy.interpolate import CubicSpline as _CS
            _P1, _P2 = Pa + LD * L_, (Pc + NHER * float(opt("appn")) + OD * float(opt("appod", 0.0)) if opt("appn") else Pc + OD * L_); _Pm = (_P1 + _P2) / 2 + NHER * float(opt("bulge", 0.0)) + UP * float(opt("bulgeup", 0.0))
            _CP = np.array([Pa, _P1, _Pm, _P2, Pc]); _d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_CP, axis=0), axis=1))]; _d = _d / _d[-1]; _spl = _CS(_d, _CP, bc_type="clamped", axis=0)
            def p2(w):
                x_ = w * w * (3 - 2 * w); P_ = _spl(x_); xr = min(1.0, max(0.0, (w - 0.15) / 0.7)); xr = xr * xr * (3 - 2 * xr)
                q = set_R(qinv, Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rc])))([xr]).as_matrix()[0])
                for n_ in FING: q[n_] = qinv[n_] + (qtc[n_] - qinv[n_]) * xr
                return moved(q, P_ - palm_pt(q))
            if "armpath" in _a0:          # (armpath: her hand's turn driven by her ARM: at each key her shoulder from reach_QH4 (the row at the key's count), her wrist from the palm path, her elbow on its circle nearest the eased line from the start's elbow to the end's (each picked inside the palms' limits, then nearest the rig's elbow), and her hand held in her forearm's frame, eased (slerp) from its start reading to its end one: the forearm carries the turn, the wrist only eases between two readings in its limits)
                import wrist17 as W_, reach17 as RH_
                RELA_, NLA_, TLA_ = W_.rest_axes("lead2__follow3"); _R4a = json.loads(_rqp(opt('qh', 'QH4')).read_text())[f"lead2/follow3 at {BEAT}"]["rows"]
                def row_c(cn): return min(_R4a, key=lambda r_: abs(r_["count"] - cn))
                MH = mats(qinv)[0][s_ + "Hand"]; MHi = np.linalg.inv(MH)
                def Kc(q): return her_R(q).T @ (MH[:3, :3] @ rel_of(q)[:3, :3])
                K0 = Kc(qinv); assert np.allclose(K0, Kc(qtc), atol=1e-3), "her_R and her hand bone differ by more than a constant"
                def pick(cn, M_):
                    r_ = row_c(cn); cs = RH_.candidates(np.asarray(r_["her_shoulder_in_his_hand"]), float(r_["upper_arm_m"]), float(r_["forearm_m"]), M_, W_, RELA_, NLA_, TLA_, step=5.0)
                    assert cs, f"out of reach at {cn}"; Er = np.asarray(r_["her_elbow_in_his_hand"]); return min(cs, key=lambda c: (round(c[5], 1), c[6] + 2.0 * float(np.linalg.norm(c[1] - Er))))
                def ffr(S, E, Wp):
                    fa = (Wp - E) / np.linalg.norm(Wp - E); hn = np.cross(E - S, Wp - E); xx = hn / np.linalg.norm(hn); xx = xx - fa * (xx @ fa); xx = xx / np.linalg.norm(xx); return np.stack([xx, fa, np.cross(xx, fa)], 1)
                Ma_, Mc_ = rel_of(qinv), rel_of(qtc); ca_, cc_ = pick(cr, Ma_), pick(cr + relen, Mc_); Ea_, Ec_ = ca_[1], cc_[1]
                Sa_, Sc_ = (np.asarray(row_c(c_)["her_shoulder_in_his_hand"]) for c_ in (cr, cr + relen))
                La_ = ffr(Sa_, Ea_, Ma_[:3, 3]).T @ Ma_[:3, :3]; Lc_ = ffr(Sc_, Ec_, Mc_[:3, 3]).T @ Mc_[:3, :3]
                def tw_sw(L):          # (her hand in her forearm's frame split as a twist about the forearm (y) then the wrist's swing: L = Ry(th) Sw)
                    qi = Rn.from_matrix(L).inv().as_quat(); th = -2.0 * math.atan2(qi[1], qi[3]); Sw = Rn.from_rotvec([0.0, -th, 0.0]) * Rn.from_matrix(L); return th, Sw
                tha_, Swa_ = tw_sw(La_); thc_, Swc_ = tw_sw(Lc_); dth_ = (thc_ - tha_ + math.pi) % (2 * math.pi) - math.pi; SS_ = Slerp([0, 1], Rn.concatenate([Swa_, Swc_]))
                class _SLc:
                    def __call__(self, xs): x0 = float(xs[0]); return Rn.from_rotvec([0.0, tha_ + dth_ * x0, 0.0]) * SS_([x0])[0]
                SL_ = _SLc() if "plainslerp" not in _a0 else Slerp([0, 1], Rn.from_matrix(np.stack([La_, Lc_])))
                print("ARMPATH forearm twist deg", round(math.degrees(dth_), 1), "wrist swing deg", round(math.degrees((Swa_.inv() * Swc_).magnitude()), 1), flush=True); SH_ = Slerp([0, 1], Rn.from_matrix(np.stack([Ma_[:3, :3], Mc_[:3, :3]])))
                oloc = Ma_[:3, :3].T @ ((MHi @ np.r_[Pa / 100.0, 1.0])[:3] - Ma_[:3, 3])
                print("ARMPATH start elbow past palms", round(ca_[5], 2), "end", round(cc_[5], 2), "elbow move cm", round(float(np.linalg.norm(Ec_ - Ea_)) * 100, 1), flush=True)
                SNAPW = [int(v_) for v_ in opt("snapwin").split(",")] if opt("snapwin") else None          # (snapwin=f0,f1: her hand follows his hand's own motion except through his snap: over frames f0..f1 his hand's world frame is eased (slerp, lerp) from f0's to f1's and her palm's path and elbow line ride that eased frame, put back in his hand's real frame)
                WPATH = "worldpath" in _a0 or SNAPW is not None          # (worldpath: the palm's path and the elbow's line laid in the WORLD (his hand bone's frame per frame fitted from the rig's capture, gridsum20.fit), each key then put back in his hand's frame: smooth in the world through his hand's own turns and snaps)
                if WPATH:
                    import gridsum20 as GS_
                    FRw_, KLw_, Rcw_, tcw_ = GS_.fit(BEAT, opt("qh", "QH4")); BASEF = {"60": 1315, "84": 1793}[BEAT]
                    def Tw(cn):
                        f_ = BASEF + int(round((cn - 6.9) / 0.05)); Rk, ok = GS_.kframe(KLw_[FRw_.index(f_), 24:45].astype(float)); R_ = Rk @ Rcw_; t_ = Rk @ tcw_ + ok; return R_, t_
                    def to_w(cn, pbn): R_, t_ = Tw(cn); return R_ @ pbn + t_
                    def from_w(cn, pw): R_, t_ = Tw(cn); return R_.T @ (pw - t_)
                    bone = lambda P_: (MHi @ np.r_[P_ / 100.0, 1.0])[:3]; ca0, cc0 = cr, cr + relen; NB_ = MHi[:3, :3] @ NHER
                    _P2b = bone(_P2); _P1b = bone(_P1); CPw = [to_w(ca0, bone(Pa)), to_w(ca0, _P1b), None, to_w(cc0, _P2b), to_w(cc0, bone(Pc))]
                    Rm_, _t = Tw((ca0 + cc0) / 2.0); CPw[2] = (CPw[1] + CPw[3]) / 2.0 + Rm_ @ NB_ * float(opt("bulge", 0.0)) / 100.0
                    CPw = np.array(CPw); _dw = np.r_[0, np.cumsum(np.linalg.norm(np.diff(CPw, axis=0), axis=1))]; _dw = _dw / _dw[-1]; _splw = _CS(_dw, CPw, bc_type="clamped", axis=0)
                    Eaw, Ecw = to_w(ca0, Ea_), to_w(cc0, Ec_)
                RW0, RW1 = (float(v_) for v_ in opt("rotwin", "0.15,0.85").split(","))          # (rotwin=a,b: her hand's turn and her elbow's travel between these fractions of the path (eased): the lift-off and the approach are straight moves)
                WW0, WW1 = (float(v_) for v_ in opt("worldwin", "0.3,0.7").split(","))          # (worldwin=a,b: worldpath's path is laid in the world between these fractions, in his hand's frame at the ends (lift-off, approach), eased between)
                def _ss(v_): v_ = min(1.0, max(0.0, v_)); return v_ * v_ * (3 - 2 * v_)
                TRAP = float(opt("trap", 0.0))          # (trap=a: the path timed by a trapezoid of speed, easing over the first and last fraction a of the release, even between: the peak is 1/(1-a) of the mean, not smoothstep's 1.5)
                def tw_(w):
                    if TRAP <= 0: return w * w * (3 - 2 * w)
                    a_ = TRAP; vm = 1.0 / (1.0 - a_)
                    if w < a_: return 0.5 * vm * w * w / a_
                    if w > 1 - a_: return 1.0 - 0.5 * vm * (1 - w) * (1 - w) / a_
                    return 0.5 * vm * a_ + vm * (w - a_)
                SWP = "swivelpath" in _a0          # (swivelpath: her elbow by its swivel on the circle, eased from the start's to the end's the short way, measured from a reference carried from the start (the start's elbow off the shoulder-wrist line): continuous, where the nearest point to a straight elbow line can jump across the circle)
                if SWP:
                    def circ(S, Wp, a_, b_):
                        dv = Wp - S; dn = float(np.linalg.norm(dv)); ax = dv / dn; dn = min(max(dn, abs(a_ - b_) + 1e-3), a_ + b_ - 1e-3); xc = (a_ * a_ - b_ * b_ + dn * dn) / (2.0 * dn); return ax, S + ax * xc, math.sqrt(max(a_ * a_ - xc * xc, 0.0))
                    _ra = row_c(cr); axa, Ca, _r = circ(Sa_, Ma_[:3, 3], float(_ra["upper_arm_m"]), float(_ra["forearm_m"])); REF = (Ea_ - Ca) - axa * ((Ea_ - Ca) @ axa); REF = REF / np.linalg.norm(REF)
                    def uvf(ax): u = REF - ax * (REF @ ax); u = u / np.linalg.norm(u); return u, np.cross(ax, u)
                    _rc = row_c(cr + relen); axc, Cc_, _r = circ(Sc_, Mc_[:3, 3], float(_rc["upper_arm_m"]), float(_rc["forearm_m"])); uc, vc = uvf(axc); PHC = math.atan2(float((Ec_ - Cc_) @ vc), float((Ec_ - Cc_) @ uc))
                    print("SWIVELPATH end swivel deg", round(math.degrees(PHC), 1), flush=True)
                def p2(w):
                    x_ = tw_(w); cn_ = cr + relen * w; xr = _ss((x_ - RW0) / (RW1 - RW0)) if (RW0, RW1) != (0.0, 1.0) else x_
                    if opt("rotease") and (RW0, RW1) != (0.0, 1.0):          # (rotease=a: her hand's turn even (not smoothstep) through the window, easing out over its last fraction 1-a only)
                        ae = float(opt("rotease")); u_ = min(1.0, max(0.0, (x_ - RW0) / (RW1 - RW0))) ** float(opt("rotpow", 1.0)); hh = (lambda v: v if v < ae else ae + (v - ae) - (v - ae) ** 2 / (2.0 * (1.0 - ae))); xr = hh(u_) / hh(1.0)          # (rotpow=p < 1: more of her hand's turn early)
                    P_ = _spl(x_); pb = (MHi @ np.r_[P_ / 100.0, 1.0])[:3]; Et = Ea_ + (Ec_ - Ea_) * xr
                    if SNAPW is not None:
                        f_ = BASEF + int(round((cn_ - 6.9) / 0.05))
                        if SNAPW[0] < f_ < SNAPW[1]:
                            R0_, t0_ = Tw(6.9 + (SNAPW[0] - BASEF) * 0.05); R1_, t1_ = Tw(6.9 + (SNAPW[1] - BASEF) * 0.05); u_ = (f_ - SNAPW[0]) / (SNAPW[1] - SNAPW[0])
                            Rs_ = Slerp([0, 1], Rn.from_matrix(np.stack([R0_, R1_])))([u_]).as_matrix()[0]; ts_ = t0_ + (t1_ - t0_) * u_
                            pb = from_w(cn_, Rs_ @ pb + ts_); Et = from_w(cn_, Rs_ @ Et + ts_); P_ = 100.0 * (MH @ np.r_[pb, 1.0])[:3]
                    elif WPATH:
                        al = _ss(x_ / WW0) if x_ < 0.5 else 1.0 - _ss((x_ - WW1) / (1.0 - WW1)); pbw = from_w(cn_, _splw(x_)); pb = pb + (pbw - pb) * al; P_ = 100.0 * (MH @ np.r_[pb, 1.0])[:3]
                        Et = from_w(cn_, Eaw + (Ecw - Eaw) * xr)
                    x_ = xr
                    r_ = row_c(cn_); S = np.asarray(r_["her_shoulder_in_his_hand"]); a_, b_ = float(r_["upper_arm_m"]), float(r_["forearm_m"]); Hh = SH_([x_]).as_matrix()[0]
                    for _it in range(5):
                        Wp = pb - Hh @ oloc; dv = Wp - S; dn = float(np.linalg.norm(dv)); ax = dv / dn; dn = min(max(dn, abs(a_ - b_) + 1e-3), a_ + b_ - 1e-3)
                        xc = (a_ * a_ - b_ * b_ + dn * dn) / (2.0 * dn); Cc = S + ax * xc; rr = math.sqrt(max(a_ * a_ - xc * xc, 0.0)); dE = (Et - Cc) - ax * ((Et - Cc) @ ax); E = Cc + rr * dE / np.linalg.norm(dE)
                        if SWP: u_, v_ = uvf(ax); ph_ = PHC * x_; E = Cc + rr * (math.cos(ph_) * u_ + math.sin(ph_) * v_)
                        _L = SL_([x_]); Hh = ffr(S, E, Wp) @ (_L.as_matrix()[0] if _L.as_matrix().ndim == 3 else _L.as_matrix())
                    q = set_R(qinv, MH[:3, :3] @ Hh @ K0.T)
                    for n_ in FING: q[n_] = qinv[n_] + (qtc[n_] - qinv[n_]) * x_
                    if PRE:          # (precurl: her fingers start toward the hold's curl over the release's last frames)
                        k0_ = PRE[0] / max(1.0, relen / 0.05); rp_ = _ss((w - (1.0 - k0_)) / k0_)
                        for n_ in FINGF: q[n_] = q[n_] + (qt[n_] - qtc[n_]) * PRE[1] * rp_
                    return moved(q, P_ - palm_pt(q))
        else:
          def p2(w):
              P1, P2 = Pa + LD * L_, Pc + OD * L_
              if w <= 0.2: x_ = w / 0.2; x_ = x_ * x_ * (3 - 2 * x_); q = dict(qinv); return moved(q, Pa + (P1 - Pa) * x_ - palm_pt(q))
              if w <= 0.75:
                  x_ = (w - 0.2) / 0.55; x2 = x_ * x_ * (3 - 2 * x_); q = set_R(qinv, Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rc])))([x2]).as_matrix()[0])
                  for n_ in FING: q[n_] = qinv[n_] + (qtc[n_] - qinv[n_]) * x2
                  return moved(q, P1 + (P2 - P1) * x2 + (NHER * float(opt("bulge", 0.0)) + UP * float(opt("bulgeup", 0.0))) * math.sin(math.pi * x_) - palm_pt(q))          # (bulge=, bulgeup=: the turning stretch bowed out further from his hand (cm, along his palm's normal and up his fingers' line))
              x_ = (w - 0.75) / 0.25; x_ = x_ * x_ * (3 - 2 * x_); q = dict(qtc); return moved(q, P2 + (Pc - P2) * x_ - palm_pt(q))
        if "probe2" in _a0:
            for i in range(0, 21): m_ = measure(p2(i / 20)); print("RP", i / 20, m_["deepest"], m_["gap"], m_["sandwiched"], flush=True)
            sys.exit(0)
        NR2 = int(round(relen / 0.05))
        for i in range(1, NR2 + 1): put(p2(i / NR2), cr + relen * i / NR2, f"release {i}/{NR2}")
        utc = float(HK[itc]["u_time"]); cc = cr + relen
        for k_ in reversed(HK[i6:itc]):
            put(curl_(load(k_["pose"])), cc + (utc - float(k_["u_time"])) * float(opt("backft", FT)) / 20.0, "back to the hook: " + k_["at"])          # (backft=: frames per unit of the hand-off's u for these keys, default ftime's; more spreads her hand's last turn over more frames)
        cr2 = cc + (utc - float(HK[i6]["u_time"])) * float(opt("backft", FT)) / 20.0; relen = cr2 - cr
    u6 = float(HK[i6]["u_time"]); cc = cr + relen
    for k_ in reversed(HK[:i6]):
        cnt = cc + (u6 - float(k_["u_time"])) * FT / 20.0; put(curl_(load(k_["pose"])), cnt, "hook in: " + k_["at"])
    cnt_t = cc + u6 * FT / 20.0; put(qt, cnt_t, "the target hold (" + ("I" if BEAT == "60" else "M") + ")")
    for cnt in np.arange(cnt_t + 0.05, c1 + 1e-6, 0.05): put(qt, float(cnt), "the target hold, held")
    NAME = f"lead2__follow3__b{BEAT}__exit"; fromp = OUTP / f"{NAME}__start.json"; fromp.write_text(json.dumps({"pose": rel(qinv), "her_hand_in_his_hand_bone": np.round(rel_of(qinv), 5).tolist(), "note": "the inverted hold (palm_g, 135 degrees)"}))
    out = {"name": NAME, "from": str(fromp.relative_to(ROOT)), "to": HC["from"], "to_note": "the rig's target hold: " + ("I re-formed for the left side pass (beat 66)" if BEAT == "60" else "M re-formed for the sugar push (beat 90)"),
           "swivel": {"kind": "exit by a brief release (palm20 exit)", "key_field": "count", "counts": [c0, cr, cr + relen, cnt_t, c1], "lift_cm": LIFTC, "handoff": f"chain_I_to_palms_b{BEAT} reversed from unhook 5/6", "axis_in_his_hand_bone": PG["swivel"]["axis_in_his_hand_bone"]},
           "keys": keys, "between": [], "order": [["key", "0 deg", "-"]] + [["key", k_["at"], "-"] for k_ in keys], "ends": {}}
    (OUTP / f"{NAME}.json").write_text(json.dumps(out)); print("T exit", NAME, len(keys), [(k_["at"], k_["count"]) for k_ in keys[::6]], flush=True); sys.exit(0)
if MODE == "keyfix":          # (keyfix out=palm_<x> ranges=a-b,..: every chain key in these turn ranges re-seated by bisection along his palm's normal (the measure's deepest point about 1 mm), then smoothed by a pchip through the re-seated and the untouched keys' normal offsets; rewrites the chain, the old one kept as <name>__prefix.json)
    OUTP = M20 / opt("out"); CPth = OUTP / f"{NAME}.json"; C = json.loads(CPth.read_text()); (OUTP / f"{NAME}__prefix.json").write_text(json.dumps(C))
    RG = [(float(r.split("-")[0]), float(r.split("-")[1])) for r in opt("ranges").split(",")]; FIX = {}
    for k_ in C["keys"]:
        T = k_["turn_deg"]
        if not any(a_ - 1e-6 <= T <= b_ + 1e-6 for a_, b_ in RG): continue
        q = load(k_["pose"]); lo, hi = -6.0, 6.0
        if measure(moved(q, NHER * hi / 10.0))["deepest"] > 1.0: FIX[T] = hi
        elif measure(moved(q, NHER * lo / 10.0))["deepest"] <= 1.0: FIX[T] = lo
        else:
            for _ in range(6):
                mid = 0.5 * (lo + hi)
                if measure(moved(q, NHER * mid / 10.0))["deepest"] > 1.0: lo = mid
                else: hi = mid
            FIX[T] = hi
        print("KF", T, round(FIX[T], 2), flush=True)
    Ts = [k_["turn_deg"] for k_ in C["keys"]]; off = np.array([FIX.get(T, 0.0) for T in Ts]); edge = [T for T in Ts if T not in FIX]
    for a_, b_ in RG:          # (the offsets eased in and out over 3 keys each side)
        for T in Ts:
            if a_ - 3 <= T < a_ and T not in FIX: off[Ts.index(T)] = FIX.get(a_, 0.0) * (1 - (a_ - T) / 4.0)
            if b_ < T <= b_ + 3 and T not in FIX: off[Ts.index(T)] = FIX.get(b_, 0.0) * (1 - (T - b_) / 4.0)
    for i_, k_ in enumerate(C["keys"]):
        if abs(off[i_]) > 1e-9: q = moved(load(k_["pose"]), NHER * off[i_] / 10.0); k_["pose"] = rel(q); k_["her_hand_in_his_hand_bone"] = np.round(rel_of(q), 5).tolist(); k_["keyfix_mm"] = round(float(off[i_]), 2)
    C["palm20"]["keyfix"] = {"ranges": RG, "seats_mm": FIX}; CPth.write_text(json.dumps(C, default=lambda o: o.item() if hasattr(o, "item") else str(o))); (OUTP / f"{NAME}__keyfix.done").write_text("keyfix done\n"); print("T keyfix", len(FIX), flush=True); sys.exit(0)
if MODE == "fingread":          # (round 21, fingread chain=<count-keyed exit json>: her and his fingertips' step per frame, each in its own hand's frame (as swstep20 reads them), from the keys' finger params lerped by count every frame (0.05); no contact measure. Prints the largest and every frame over 1.5 cm)
    C = json.loads((ROOT / opt("chain")).read_text())
    _cn = (lambda k_: float(k_["count"])) if "count" in C["keys"][0] else (lambda k_: 1.4 + 1.4 * float(k_["u_time"]))          # (round 21: a hand-off chain (keys by u_time over 28 frames from count 1.4) read the same way)
    KQ = [(float(C["swivel"]["counts"][0]) if "swivel" in C and "counts" in C["swivel"] else 1.4, load(json.loads((ROOT / C["from"]).read_text())["pose"]))] + sorted([(_cn(k_), load(k_["pose"])) for k_ in C["keys"]], key=lambda x: x[0])
    FN = [n_ for n_ in KQ[0][1] if n_[0] in "LF" and n_[1:] in ("Index", "Middle", "Ring", "Pinky", "Thumb")]
    def tips_at(cn):
        cs = [k_[0] for k_ in KQ]; j = max(0, min(len(KQ) - 2, int(np.searchsorted(cs, cn, side="right")) - 1)); t = 0.0 if cs[j + 1] == cs[j] else min(max((cn - cs[j]) / (cs[j + 1] - cs[j]), 0.0), 1.0)
        q = dict(KQ[j][1])
        for n_ in FN: q[n_] = KQ[j][1][n_] + (KQ[j + 1][1][n_] - KQ[j][1][n_]) * t
        ML, MF = mats(q); out = []
        for Hs, M_ in ((H.L, ML), (H.F, MF)):
            k = PLN.kp66(Hs, M_, None); bb = 24 if Hs.side == "Left" else 45; Mi = np.linalg.inv(M_[Hs.side + "Hand"]); out.append(np.array([(Mi @ np.r_[k[bb + 4 + 4 * i], 1.0])[:3] for i in range(5)]))
        return out
    cns = np.arange(KQ[0][0], KQ[-1][0] + 1e-6, 0.05); TT = [tips_at(float(c)) for c in cns]; rows_ = []
    for i in range(1, len(cns)):
        hs = float(np.linalg.norm(TT[i][0] - TT[i - 1][0], axis=1).max()) * 100; fs = float(np.linalg.norm(TT[i][1] - TT[i - 1][1], axis=1).max()) * 100
        rows_.append((round(float(cns[i]), 2), round(hs, 2), round(fs, 2)))
    print("FR max his", max(r[1] for r in rows_), "hers", max(r[2] for r in rows_), "| over 1.5:", [r for r in rows_ if r[1] > 1.5 or r[2] > 1.5], flush=True); sys.exit(0)
if MODE == "risebump":          # (risebump out=palm_<x> out2=palm_<y> bump=u0,u1,mm[;u0,u1,mm..]: a seated rise's keys stood off his palm along its normal by mm, eased in and out (sin^2) over count_u u0..u1, where her index or thumb tip would cross his ring and little fingertips; written to out2 with the same name; then every bumped key measured ("RB u deepest gap sandwiched"))
    SRC = M20 / opt("out"); DST = M20 / opt("out2"); assert re.fullmatch(r"palm_[a-z0-9_]+", DST.name) and DST.resolve().parent == M20.resolve(); DST.mkdir(exist_ok=True)
    RJ = json.loads((SRC / f"{NAME}__rise.json").read_text()); BUMPS = [[float(x) for x in b_.split(",")] for b_ in opt("bump").split(";")]
    def bmp(u):
        return sum(mm * math.sin(math.pi * (u - u0) / (u1 - u0)) ** 2 for u0, u1, mm in BUMPS if u0 <= u <= u1)
    for k_ in RJ["keys"]:
        b_ = bmp(float(k_["u"]))
        if b_ > 0: q = moved(load(k_["pose"]), NHER * b_ / 10.0); k_["pose"] = rel(q); k_["her_hand_in_his_hand_bone"] = np.round(rel_of(q), 5).tolist(); k_["bump_mm"] = round(b_, 3)
    RJ["swivel"]["bump"] = {"from": str((SRC / f"{NAME}__rise.json").relative_to(ROOT)), "bumps_u0_u1_mm": BUMPS}
    (DST / f"{NAME}__rise.json").write_text(json.dumps(RJ)); (DST / f"{NAME}__rise.seated").write_text("seated by palm20.py rise, bumped by risebump\n")
    for k_ in RJ["keys"]:
        if k_.get("bump_mm") and int(round(float(k_["u"]) * 90)) % 2 == 0: m_ = measure(load(k_["pose"])); print("RB", k_["u"], round(k_["bump_mm"], 2), m_["deepest"], m_["gap"], m_["sandwiched"], m_.get("index_on_back"), flush=True)
    print("T risebump", NAME, flush=True); sys.exit(0)
if MODE == "rise":          # (rise out=palm_<x>: the rise rebuilt and seated. From the palms entry to the chain's start: her hand's turn slerped; her fingers keep the entry's curl to w = fhold (default 0.5) and then ease to the start's; her palm's middle blended; every 5th key seated by bisection along his palm's normal (the measure's deepest point about 1 mm), the seat a pchip between)
    if opt("risefrom"):          # (round 21, risefrom=<pose json>: the rise starts from this pose (a hand-off's landing short of the palms entry) instead of the palms entry, and finishes the turn palm on palm to the chain's start)
        q0 = load(json.loads((ROOT / opt("risefrom")).read_text())["pose"])
    OUTP = M20 / opt("out"); CPth = OUTP / f"{NAME}.json"; C = json.loads(CPth.read_text()); qs0 = load(json.loads((ROOT / C["from"]).read_text())["pose"])
    R0, R1 = her_R(q0), her_R(qs0); P0, P1 = palm_pt(q0), palm_pt(qs0); FH = float(opt("fhold", 0.5))
    def raw(w):
        w2 = w * w * (3 - 2 * w); q = set_R(q0, Slerp([0, 1], Rn.from_matrix(np.stack([R0, R1])))([w2]).as_matrix()[0]); wf = min(1.0, max(0.0, (w - FH) / (1.0 - FH))) if FH < 1 else 0.0; wf = wf * wf * (3 - 2 * wf)
        for n_ in ("FIndex", "FMiddle", "FRing", "FPinky"): q[n_] = q0[n_] + (qs0[n_] - q0[n_]) * wf
        if opt("rpiv") == "his":          # (round 22, rpiv=his: her palm's middle swings about his palm's middle with her hand's turn (as the counterclockwise seats turn about his palm), the rest of the slide blended: no sliding under his index as she turns)
            Rw_ = Slerp([0, 1], Rn.from_matrix(np.stack([np.eye(3), R1 @ R0.T])))([w2]).as_matrix()[0]; Ph_ = his_palm(q0); P1r = Ph_ + (R1 @ R0.T) @ (P0 - Ph_)
            return moved(q, Ph_ + Rw_ @ (P0 - Ph_) + (P1 - P1r) * w2 - palm_pt(q))
        return moved(q, P0 + (P1 - P0) * w2 - palm_pt(q))
    def seat_q(q, target=float(opt("risetarget", 1.0))):          # (risetarget=: the rise's seat target (mm, the measure's deepest point); lower stands her hand a little further off where her fingers or thumb would cross his finger gaps)
        lo, hi = -10.0, 10.0
        if measure(moved(q, NHER * hi / 10.0))["deepest"] > target: return hi
        if measure(moved(q, NHER * lo / 10.0))["deepest"] <= target: return lo
        for _ in range(7):
            mid = 0.5 * (lo + hi)
            if measure(moved(q, NHER * mid / 10.0))["deepest"] > target: lo = mid
            else: hi = mid
        return hi
    DENSE = [int(x) for rg in (opt("dense", "") or "").split(",") if rg for x in range(int(rg.split("-")[0]), int(rg.split("-")[1]) + 1)]          # (dense=a-b,..: seat every key in these pseudo-degree ranges too)
    WS_ = sorted(set([0.0] + [i / 90.0 for i in range(5, 86, 5)] + [i / 90.0 for i in DENSE] + [1.0])); NUS_ = []
    for w in WS_:
        nu = 0.0 if w == 0.0 else (seat_q(raw(w)) if w < 1.0 else 0.0); NUS_.append(nu); print("RS", round(w, 3), round(nu, 2), round(time.time() - t0), "s", flush=True)
    fnu = PchipInterpolator(np.array(WS_), np.array(NUS_)); RISEKEYS = []
    for i in range(1, 91):
        w = i / 90.0; q = moved(raw(w), NHER * float(fnu(w)) / 10.0); RISEKEYS.append({"at": f"rise {i}", "count_u": round(w, 5), "turn_deg": float(i), "u": round(w, 5), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist()})
    rfp = OUTP / f"{NAME}__rise_start.json"; fromp = ROOT / C["from"]
    if opt("risefrom"): rfp = ROOT / opt("risefrom")          # (the rise's 'from' is the landing itself)
    (OUTP / f"{NAME}__rise.json").write_text(json.dumps({"name": NAME + "__rise", "from": str(rfp.relative_to(ROOT)), "to": str(fromp.relative_to(ROOT)), "to_note": "the rise: palms entry to her hand turned 45 degrees clockwise, keyed by count_u (played from about count 3.0 to her turn's start); turn_deg here is a pseudo-degree (count_u x 90) for the measure only; seated (round 20, rise mode)",
        "swivel": {"kind": "palm20 rise", "axis_in_his_hand_bone": (np.linalg.inv(ML0[s_ + "Hand"])[:3, :3] @ LOOK).tolist(), "fingers_hold_to_w": FH, "seats_mm": list(zip(WS_, NUS_))}, "keys": RISEKEYS, "between": [], "order": [["key", "0 deg", "-"]] + [["key", k_["at"], "-"] for k_ in RISEKEYS], "ends": {}}))
    (OUTP / f"{NAME}__rise.seated").write_text("seated by palm20.py rise\n"); print("T rise", len(RISEKEYS), flush=True); sys.exit(0)
PSI = np.arange(float(opt("psimin", -45)), float(opt("psimax", 315)) + 1e-6, float(opt("psistep", 15)))
SL = [float(x) for x in opt("slides", "-3,-1.5,0,1.5,3").split(",")]
PIVS = opt("pivots", "hers").split(",")
STATES = [(float(p_), sr, su, pv) for pv in PIVS for p_ in PSI for sr in SL for su in SL]
TD = M20 / "table"; TD.mkdir(exist_ok=True)
if MODE == "table":
    PI_, PN_ = [int(x) for x in opt("part", "0/1").split("/")]; out = {}
    for k_, st in enumerate(STATES):
        if k_ % PN_ != PI_: continue
        nu, m = seat(*st); out[(f"{st[3]}:" if st[3] != "hers" else "") + f"{st[0]:g},{st[1]:g},{st[2]:g}"] = {"nu": round(nu, 3), "pc": np.round(palm_pt(pose(st[0], st[1], st[2], nu, st[3])), 3).tolist(), **m}
        print("TB", st, round(nu, 2), m, round(time.time() - t0), "s", flush=True)
    (TD / f"{COUPLE}__table{opt('tag', '')}.part{PI_}.json").write_text(json.dumps(out)); print("T done", len(out), flush=True); sys.exit(0)
# ---- build
OUTN = opt("out", "palm_a"); assert re.fullmatch(r"palm_[a-z0-9_]+", OUTN), OUTN; OUTP = M20 / OUTN; assert OUTP.resolve().parent == M20.resolve(); OUTP.mkdir(exist_ok=True)
TAB = {}
for fp in sorted(TD.glob(f"{COUPLE}__table*.part*.json")): TAB.update(json.loads(fp.read_text()))
key = lambda st: (f"{st[3]}:" if st[3] != "hers" else "") + f"{st[0]:g},{st[1]:g},{st[2]:g}"
def unkey(k_): pv, rest = (k_.split(":") if ":" in k_ else ("hers", k_)); a_ = [float(x) for x in rest.split(",")]; return (a_[0], a_[1], a_[2], pv)
STATES = [unkey(k_) for k_ in TAB]
DEEP, GAPMAX = float(opt("deepmax", 2.0)), float(opt("gapmax", 1.0))
NEEDTOUCH = float(opt("needtouch", 0.05))          # (needtouch=0: a state standing off within gapmax rests too (the stand-off rule allows 6 mm))
def rests(st): t_ = TAB.get(key(st)); return t_ is not None and t_["deepest"] <= DEEP and t_["gap"] <= GAPMAX and (t_["touch"] > NEEDTOUCH or NEEDTOUCH <= 0) and not t_["sandwiched"] and t_["index_on_back"] <= 0.0
OKS = [st for st in STATES if rests(st)]; print("B table", len(TAB), "states,", len(OKS), "resting", flush=True)
if opt("sumin") is not None and MODE == "build":          # (round 21, sumin=cm: only seats at least this far up his fingers (su): the rig's bakes press her palm into his where she sits slid down toward his wrist (QH7yB, QH7yC))
    OKS = [st for st in OKS if st[2] >= float(opt("sumin")) - 1e-6 or st == (float(opt("psi0", 45)), 0.0, 0.0, "hers")]; print("B sumin", opt("sumin"), len(OKS), "resting", flush=True)
import wrist17 as W; import reach17 as RH
RELA, NLA, TLA = W.rest_axes(COUPLE); RQ = json.loads((ROOT / opt("reach", "scratch/m3_dance/r42/out/reach_QG0.json")).read_text()); TKS = opt("tucks").split(";"); TKEY = opt("turnkey", "turn_body_deg")
SWS = {}
for tk_ in TKS:
    rw = RQ[tk_]["rows"]; st0 = RQ[tk_].get("turn_body_start_frame", 0)
    SWS[tk_] = [dict(r, T=r.get(TKEY)) for r in rw if r.get(TKEY) is not None and r.get("handoff_u") is None and r["frame"] >= st0]
TMAX = max(r["T"] for tk_ in TKS for r in SWS[tk_] if r["count"] <= float(opt("tuckend", 6.9)) + 1e-6)
if opt("tcap"): TMAX = min(TMAX, float(opt("tcap")))          # (tcap=: her hand's path is chosen only to this turn; past it the inverted hold holds (lead0/follow0 at 48 turns on to 529 into its next move))
TEND = float(opt("tuckend", 6.9))          # (the tuck's end, count: past it the rig plays its stand-in hand-back)
def rows_for(T, tk_):          # (every row of the tuck, to its end, whose turn plays within half a node of T: after her turn peaks, the frames that hold near the end all count)
    h_ = float(opt("tstep", 10.0)) / 2.0; c = [r for r in SWS[tk_] if abs(r["T"] - T) <= h_ + 1e-6 and r["count"] <= TEND + 1e-6]
    if c: return c
    c = [r for r in SWS[tk_] if r["T"] >= T - 1e-6 and r["count"] <= TEND + 1e-6]; return c[:1] if c else [SWS[tk_][-1]]
def row_for(T, tk_): return rows_for(T, tk_)[0]
REL0 = {}
def rel_state(st):          # (her hand in his hand bone's frame for a state, at its table seat)
    if st not in REL0: REL0[st] = rel_of(pose(st[0], st[1], st[2], TAB[key(st)]["nu"], st[3]))
    return REL0[st]
TWL = float(opt("twistlim", 70.0)); wr = lambda x_: abs(((x_ + 180.0) % 360.0) - 180.0)
_LASTOUT = {}; WOUT = float(opt("wout", 0.0))          # (round 21, human interventions 67 / decisions 195: wout=<per cm>: an elbow-out term in the reach cost: each node pays wout per cm by which the most-out elbow inside the palms' limits (her elbow's offset from her shoulder-wrist line along her torso's sideways axis, world, from the rig's capture) falls short of outtarget= cm, at the node's worst row)
if WOUT:
    import gridsum20 as GS_
    _OQ = opt("outqh", "QH7"); _OT = float(opt("outtarget", 8.0)); _FITS = {}; _CAPS = {}
    for _b in ("60", "84"):
        _FITS[_b] = GS_.fit(_b, _OQ); _Qr = json.loads(_rqp(_OQ).read_text())[f"lead2/follow3 at {_b}"]
        _Z = np.load(ROOT / f"scratch/m3_dance/r42/rx/{_Qr['window'].split('/')[-1]}/joints.npz"); _CAPS[_b] = ([int(f_) for f_ in _Z["frames"]], _Z["kp_follow3"])
    _TWC = {}
    def _tw(f_):
        if f_ not in _TWC:
            b_ = "60" if f_ < 1500 else "84"; FR_, KL_, Rc_, tc_ = _FITS[b_]; Rk, ok = GS_.kframe(KL_[FR_.index(f_), 24:45].astype(float)); F2_, KF_ = _CAPS[b_]; k_ = KF_[F2_.index(f_)]; rt_ = (k_[2] - k_[5]) / np.linalg.norm(k_[2] - k_[5])
            _TWC[f_] = (Rk @ Rc_, Rk @ tc_ + ok, rt_)
        return _TWC[f_]
    def out_max(r_, cs, M_):
        R_, t_, rt_ = _tw(r_["frame"]); S_ = R_ @ np.asarray(r_["her_shoulder_in_his_hand"]) + t_; W_ = R_ @ M_[:3, 3] + t_; u_ = (W_ - S_) / np.linalg.norm(W_ - S_); best = -99.0
        for c in cs:
            if c[5] > 0.0: continue
            E_ = R_ @ c[1] + t_; d_ = (E_ - S_) - u_ * ((E_ - S_) @ u_); best = max(best, float(d_ @ rt_) * 100.0)
        return best
JCK = "jointcheck" in _a0 and COUPLE == "lead2__follow3"          # (round 23, jointcheck: a state where no elbow on her circle is free of injury (scripts/m5/joints.py) and inside the palms' limits, at a row, costs 1e4 per such row: her hand's turn is chosen so an injury-free elbow exists at every frame (m23/jointfree23.py))
if JCK:
    sys.path.insert(0, str(M20.parent / "m23")); from jointfree23 import JF as _JFc; _JQ = _JFc(Path(opt("reach")).stem.replace("reach_", "")); _JBAD = {}
def node_cost(st, rows_):
    ov = []; oms = []; nbad = 0
    for r_ in rows_:
        cs = RH.candidates(np.asarray(r_["her_shoulder_in_his_hand"]), float(r_["upper_arm_m"]), float(r_["forearm_m"]), rel_state(st), W, RELA, NLA, TLA, step=10.0)
        if JCK and _JQ.has(r_["frame"]): nbad += int(_JQ.free(r_, cs, rel_state(st), stop=True)["free_in_palms"] == 0)
        ov.append(min(((c[5], c[6], abs(c[2]) + abs(c[3]), max(0.0, wr(c[4]) - TWL)) for c in cs), key=lambda z: (z[0], z[1] + 0.2 * z[2] + 2.0 * z[3]), default=(999.0, 999.0, 999.0, 999.0)))
        if WOUT: oms.append(out_max(r_, cs, rel_state(st)))
    _oc = WOUT * max(0.0, _OT - min(oms)) if (WOUT and oms) else 0.0
    if WOUT: _LASTOUT[st] = (round(min(oms), 1), round(max(o[0] for o in ov), 1))
    if JCK: _JBAD[st] = nbad
    return 1e4 * nbad + _oc + 100.0 * max(o[0] for o in ov) + max(o[1] for o in ov) + 0.2 * max(o[2] for o in ov) + 2.0 * max(o[3] for o in ov) + float(opt("slidecost", 0.3)) * float(np.sum((np.asarray(TAB[key(st)]["pc"] if "pc" in TAB[key(st)] else palm_pt(pose(st[0], st[1], st[2], TAB[key(st)]["nu"], st[3]))) - PF) ** 2)), [round(o[0], 1) for o in ov]
TG = list(np.arange(0.0, TMAX + 1e-6, float(opt("tstep", 10.0)))) + ([TMAX] if TMAX % float(opt("tstep", 10.0)) else [])
START = (float(opt("psi0", 45)), float((opt("start0", "0,0").split(","))[0]), float((opt("start0", "0,0").split(","))[1]), opt("startpiv", "hers"));          # (round 22, startpiv=his: the start seat about his palm's middle (the counterclockwise entry, -45 at -3, 1.5))          # (start0=sr,su: the start's slide when (45, 0, 0) does not rest) assert START in OKS, ("the start state does not rest", TAB.get(key(START)))
NODES, PAST, JBN = [], [], []; FLATT = float(opt("flatfrom")) if opt("flatfrom") else None
for T in TG:
    rr = [r_ for tk_ in TKS for r_ in rows_for(T, tk_)]; c_, p_ = [], []
    for st in OKS: c, pp = node_cost(st, rr); c_.append(c if (T > 0 or st == START) else 1e9); p_.append(pp)
    if opt("psiat"):          # (round 21, psiat=T:lo:hi[,..]: at node T exactly her hand's angle lies in lo..hi (C2: her hand stays at 45 to turn 10 so the dip starts gently))
        for x_ in opt("psiat").split(","):
            t0_, lo_, hi_ = (float(y_) for y_ in x_.split(":"))
            if abs(T - t0_) < 1e-6: c_ = [c if lo_ - 1e-6 <= st[0] <= hi_ + 1e-6 else 1e9 for c, st in zip(c_, OKS)]
    if opt("endsu") and FLATT is not None and T >= FLATT - 1e-6:          # (round 21, endsu=cm: the inverted hold's seat (from flatfrom on) at this slide up his fingers)
        c_ = [c if abs(st[2] - float(opt("endsu"))) < 1e-6 else 1e9 for c, st in zip(c_, OKS)]
    if opt("psifloor"):          # (round 21, psifloor=T0:psi[,T1:psi1..]: from node T0 on her hand is at least psi (a forced shape, to measure it))
        for x_ in opt("psifloor").split(","):
            t0_, p0_ = (float(y_) for y_ in x_.split(":"))
            if T >= t0_ - 1e-6: c_ = [c if st[0] >= p0_ - 1e-6 else 1e9 for c, st in zip(c_, OKS)]
    NODES.append(np.array(c_)); PAST.append(p_); JBN.append([_JBAD.get(st_, 0) for st_ in OKS] if JCK else None); print("R", T, "best", round(min(c_), 1), OKS[int(np.argmin(c_))], round(time.time() - t0), "s", flush=True)
    if opt("outprobe") and any(abs(T - float(x_)) < 1e-6 for x_ in opt("outprobe").split(",")):          # (round 21, outprobe=T1,T2..: at these nodes print the ten cheapest states with their worst-row out (cm) and past-palms)
        print("OP", T, [(OKS[j], round(float(c_[j]), 1), _LASTOUT.get(OKS[j])) for j in np.argsort(c_)[:10]], flush=True)
        _bp = {}
        for j in np.argsort(c_):
            if OKS[j][3] == "hers" and OKS[j][0] not in _bp: _bp[OKS[j][0]] = (round(float(c_[j]) - (WOUT * max(0.0, _OT - _LASTOUT[OKS[j]][0]) if WOUT else 0.0), 1), _LASTOUT.get(OKS[j]))
        print("OPPSI", T, sorted(_bp.items()), flush=True)          # (per psi on her pivot: the cheapest state's cost without the out term, and its (out cm, past palms))
        print("OPHI", T, [(OKS[j], round(float(c_[j]), 1), _LASTOUT.get(OKS[j])) for j in np.argsort(c_) if OKS[j][0] >= 165.0 and OKS[j][0] <= 215.0][:10], flush=True)
WP, WS = float(opt("wpsi", 0.02)), float(opt("wslide", 0.5))
PC = np.array([TAB[key(st)]["pc"] if "pc" in TAB[key(st)] else palm_pt(pose(st[0], st[1], st[2], TAB[key(st)]["nu"], st[3])) for st in OKS], float); PS_ = np.array([(st[0] - 360.0 if ("wrapccw" in _a0 and st[0] > 180.0) else st[0]) for st in OKS])          # (round 22, wrapccw: angles past 180 as negative (his:285 is -75), so the counterclockwise side is one continuous range)
DPS = np.abs(PS_[:, None] - PS_[None, :]); DPC = np.sqrt(((PC[:, None, :] - PC[None, :, :]) ** 2).sum(-1))
TR = WP * DPS ** 2 + WS * DPC ** 2 + 1e9 * ((DPS > float(opt("dpsimax", 15.0)) + 1e-6) | (DPC > float(opt("dpcmax", 2.0))))
if "monotone" in _a0: TR = TR + 1e9 * (PS_[None, :] < PS_[:, None] - 1e-6)
if "ccwmono" in _a0: TR = TR + 1e9 * (PS_[None, :] > PS_[:, None] + 1e-6)          # (round 22, ccwmono: her hand only turns on counterclockwise, never back)
if opt("wrev"): TR = TR + float(opt("wrev")) * np.maximum(PS_[:, None] - PS_[None, :], 0.0) ** 2          # (round 21, wrev=: turning back (counterclockwise) costs this much more per square degree than turning on: one-way where it can be)          # (monotone: her hand only turns on (clockwise), never back)          # (smooth: the change of her hand's angle and of her palm's middle (cm) between nodes 10 degrees of her turn apart, with hard limits dpsimax= and dpcmax=)
DPCF = float(opt("dpcframe", 0.0))          # (round 21, dpcframe=<cm>: her palm's middle moves between two nodes at most this many cm a frame (or dpcmax, whichever is more), by the frames the faster tuck takes between them)
TRC = (WP * DPS ** 2 + WS * DPC ** 2 + 1e9 * (DPS > float(opt("dpsimax", 15.0)) + 1e-6) + (1e9 * (PS_[None, :] < PS_[:, None] - 1e-6) if "monotone" in _a0 else 0.0) + (float(opt("wrev")) * np.maximum(PS_[:, None] - PS_[None, :], 0.0) ** 2 if opt("wrev") else 0.0)) if DPCF else None
FLAT = float(opt("flatfrom")) if opt("flatfrom") else None; MONOF = float(opt("monofrom")) if opt("monofrom") else None
DPF = float(opt("dpsiframe", 0.0))          # (round 21, dpsiframe=<deg>: her hand's turn between two nodes at most this many degrees a frame, by the frames the faster tuck takes between them (her body turns about 13 degrees a frame at counts 4.35-4.8): the whole hand's limit with room for his)
def _fr(tk_, T_):
    rw = sorted(SWS[tk_], key=lambda r_: r_["frame"])
    for a_, b_ in zip(rw, rw[1:]):
        if a_["T"] <= T_ <= b_["T"] and b_["T"] > a_["T"]: return a_["frame"] + (T_ - a_["T"]) / (b_["T"] - a_["T"]) * (b_["frame"] - a_["frame"])
    return float(rw[-1]["frame"]) if T_ > rw[0]["T"] else float(rw[0]["frame"])
NFK = [max(0.3, min(_fr(tk_, TG[k + 1]) - _fr(tk_, TG[k]) for tk_ in TKS)) for k in range(len(TG) - 1)]
if DPF: print("DPF frames per node", [round(x_, 2) for x_ in NFK], flush=True)
cost = NODES[0].copy(); back = []
for k in range(1, len(TG)):
    tot = cost[:, None] + TR + ((1e9 * (DPS > DPF * NFK[k - 1] + 1e-6)) if DPF else 0.0); j = np.argmin(tot, axis=0)
    if DPCF: tot = cost[:, None] + TRC + ((1e9 * (DPS > DPF * NFK[k - 1] + 1e-6)) if DPF else 0.0) + 1e9 * (DPC > max(float(opt("dpcmax", 2.0)), DPCF * NFK[k - 1]) + 1e-6); j = np.argmin(tot, axis=0)
    if MONOF is not None and TG[k - 1] >= MONOF - 1e-6:          # (round 21, monofrom=T: from this node on her hand only turns on (clockwise), no to-and-fro)
        tot = tot + 1e9 * (PS_[None, :] < PS_[:, None] - 1e-6); j = np.argmin(tot, axis=0)
    if FLAT is not None and TG[k - 1] >= FLAT - 1e-6:          # (round 21, flatfrom=T: from this node on her hand holds one state (the inverted hold's rows play to and fro over these turns, so a change here would wobble her hand through the hold))
        tot = tot + 1e9 * (1.0 - np.eye(len(OKS))); j = np.argmin(tot, axis=0)
    cost = tot[j, np.arange(len(OKS))] + NODES[k]; back.append(j)
path = [int(np.argmin(cost))]
for k in range(len(TG) - 1, 0, -1): path.append(int(back[k - 1][path[-1]]))
path = path[::-1]; PS = [OKS[i] for i in path]
PATH = [{"turn": float(TG[k]), "psi": (PS[k][0] - 360.0 if ("wrapccw" in _a0 and PS[k][0] > 180.0) else PS[k][0]), "sr": PS[k][1], "su": PS[k][2], "pivot": PS[k][3], "pc": PC[path[k]].tolist(), "nu": TAB[key(PS[k])]["nu"], "table": TAB[key(PS[k])], "past_palms_per_tuck": PAST[k][path[k]], "joint_injury_rows": (JBN[k][path[k]] if JCK else None), "cost": round(float(NODES[k][path[k]]), 1)} for k in range(len(TG))]
print("P", json.dumps([(p["turn"], p["psi"], p["sr"], p["su"], round(p["nu"], 2), p["past_palms_per_tuck"]) for p in PATH]), flush=True)
TGa = np.array(TG); f_psi = PchipInterpolator(TGa, np.array([p["psi"] for p in PATH], float)); f_pc = PchipInterpolator(TGa, np.array([p["pc"] for p in PATH], float), axis=0)
f_sr = PchipInterpolator(TGa, np.array([p["sr"] for p in PATH], float)); f_su = PchipInterpolator(TGa, np.array([p["su"] for p in PATH], float)); f_nu = PchipInterpolator(TGa, np.array([p["nu"] for p in PATH], float))
PARTF = float(opt("partfrom", 1e9)); PARTL, PARTCM = float(opt("partlen", 20.0)), float(opt("partcm", 5.0))          # (partfrom=: a free spin's parting: from this turn her hand comes straight off his palm along its normal, partcm over partlen degrees, then holds)
PDIR = NHER
if PARTF < 1e8 and opt("partsh"):          # (round 21, partsh=k: the parting heads k parts toward her shoulder (the row at the parting's start) to one part along his palm's normal)
    _qp = pose(float(f_psi(min(PARTF, TG[-1])))); _qp = moved(_qp, f_pc(min(PARTF, TG[-1])) - palm_pt(_qp)); _r = row_for(PARTF, TKS[0])
    _Sm = 100.0 * (ML0[s_ + "Hand"] @ np.r_[np.asarray(_r["her_shoulder_in_his_hand"]), 1.0])[:3]; _ds = (_Sm - palm_pt(_qp)) / np.linalg.norm(_Sm - palm_pt(_qp))
    PDIR = NHER + _ds * float(opt("partsh")); PDIR = PDIR / np.linalg.norm(PDIR); print("PARTDIR", np.round(PDIR, 3).tolist(), "row", _r["frame"], flush=True)
def at(T):          # (her hand at the interpolated angle with its palm's middle on the interpolated path of the seated palm middles)
    Tp = T; T = min(max(T, 0.0), TG[-1], PARTF); q = pose(float(f_psi(T))); q = moved(q, f_pc(T) - palm_pt(q))
    if Tp > PARTF: x_ = min(1.0, (Tp - PARTF) / PARTL); q = moved(q, PDIR * PARTCM * x_ * x_ * (3 - 2 * x_))
    return q
keys = []; TO = float(opt("to", 420))
_CB = [[float(x_) for x_ in y_.split(",")] for y_ in opt("chainbump").split(";")] if opt("chainbump") else []          # (round 21, chainbump=T0,T1,mm[;..]: the chain's keys stood off his palm along its normal by mm, eased in and out (sin^2) over turns T0..T1, where the measure finds her palm too deep in his)
def _bump(T_): return sum(mm_ * math.sin(math.pi * (T_ - a_) / (b_ - a_)) ** 2 for a_, b_, mm_ in _CB if a_ <= T_ <= b_)
for T in np.arange(1.0, TO + 1e-6, 1.0):
    q = at(float(T)); q = moved(q, NHER * _bump(float(T)) / 10.0) if _CB else q; keys.append({"at": f"{T:g} deg", "turn_deg": float(T), TKEY: float(T), "u": round(float(T) / TO, 5), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist(),
                                   "psi_deg": round(float(f_psi(min(T, TG[-1]))), 2), "slide_cm": [round(float(f_sr(min(T, TG[-1]))), 2), round(float(f_su(min(T, TG[-1]))), 2)]})
qs0 = at(0.0); fromp = OUTP / f"{NAME}__start.json"; fromp.write_text(json.dumps({"pose": rel(qs0), "her_hand_in_his_hand_bone": np.round(rel_of(qs0), 5).tolist(), "note": "her hand turned 45 degrees clockwise on his palm, at her turn's start (the rise's end)"}))
# ---- the rise: from the palms entry (count_u 0) to the start (count_u 1): her hand's turn slerped, her fingers and her palm's middle blended, seated as at its end
RISEKEYS = []; R0, R1 = her_R(q0), her_R(qs0); P0, P1 = palm_pt(q0), palm_pt(qs0)
for i in range(1, 91):
    w = i / 90.0; w2 = w * w * (3 - 2 * w); q = set_R(q0, Slerp([0, 1], Rn.from_matrix(np.stack([R0, R1])))([w2]).as_matrix()[0])
    for n_ in ("FIndex", "FMiddle", "FRing", "FPinky"): q[n_] = q0[n_] + (qs0[n_] - q0[n_]) * w2
    q = moved(q, P0 + (P1 - P0) * w2 - palm_pt(q)); RISEKEYS.append({"at": f"rise {i}", "count_u": round(w, 5), "turn_deg": float(i), "u": round(w, 5), "pose": rel(q), "her_hand_in_his_hand_bone": np.round(rel_of(q), 5).tolist()})
rfp = OUTP / f"{NAME}__rise_start.json"; rfp.write_text(json.dumps({"pose": rel(q0), "her_hand_in_his_hand_bone": np.round(rel_of(q0), 5).tolist(), "note": "the palms entry"}))
(OUTP / f"{NAME}__rise.json").write_text(json.dumps({"name": NAME + "__rise", "from": str(rfp.relative_to(ROOT)), "to": str(fromp.relative_to(ROOT)), "to_note": "the rise: palms entry to her hand turned 45 degrees clockwise, keyed by count_u (played from about count 3.0 to her turn's start); turn_deg here is a pseudo-degree (count_u x 90) for the measure only",
    "swivel": {"kind": "palm20 rise", "axis_in_his_hand_bone": (np.linalg.inv(ML0[s_ + "Hand"])[:3, :3] @ LOOK).tolist()}, "keys": RISEKEYS, "between": [], "order": [["key", "0 deg", "-"]] + [["key", k_["at"], "-"] for k_ in RISEKEYS], "ends": {}}))
out = {"name": NAME, "from": str(fromp.relative_to(ROOT)), "to": str(PT.relative_to(ROOT)), "to_note": "ends in the inverted hold: the last key's pose holds to the tuck's end",
       "swivel": {"kind": "palm20: palm to palm into the inverted hold (human interventions 62, 64, 65)", "turn_key": TKEY, "turn_key_note": "keyed by her body's turn (her shoulders' yaw, clockwise from above, 0 at her turn's start); each key's turn_deg field holds the same value; past the last key the pose holds",
                  "axis_in_his_hand_bone": (np.linalg.inv(ML0[s_ + "Hand"])[:3, :3] @ LOOK).tolist(), "fingers_deg": FLAT, "psi_grid": [float(PSI[0]), float(PSI[-1]), float(opt("psistep", 15))], "slides_cm": SL},
       "palm20": {"parting": ({"from_turn": PARTF, "over_deg": PARTL, "cm": PARTCM, "note": "a free spin's parting: her hand straight off his palm along its normal; the rig releases her here"} if PARTF < 1e8 else None), "path_every_10deg": PATH, "psi_end_deg": PATH[-1]["psi"], "slide_end_cm": [PATH[-1]["sr"], PATH[-1]["su"]], "turn_max": TMAX, "tucks": TKS, "rise_keys_count_u": len(RISEKEYS)},
       "keys": keys, "between": [], "order": [["key", "0 deg", "-"]] + [["key", k_["at"], "-"] for k_ in keys], "ends": {}}
(OUTP / f"{NAME}.json").write_text(json.dumps(out, default=lambda o: o.item() if hasattr(o, "item") else str(o))); print("T", NAME, "keys", len(keys), "psi end", PATH[-1]["psi"], round(time.time() - t0), "s", flush=True)
