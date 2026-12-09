"""Round 23: the exit turn (m23/exitturn23's path) for the rig: per count, HIS left hand bone turned as the joint check's search turned it
(about his forearm's axis through his wrist by theta, then about his palm's normal through his palm's middle by theta2), as
  - hand_in_spine2_3x3: his left hand bone's 3x3 in his Spine2 bone's frame after the turn (body3u's bones, world 3x3 columns);
  - delta_in_spine2_3x3: the turn itself in his Spine2 frame (new hand = delta @ the hand exit_hold plays, both in Spine2's frame);
  - hand_head_in_spine2_m: his hand bone's head (wrist) after the turn, relative to Spine2's head, in Spine2's frame (it moves only by the
    in-plane turn's pivot);
  - her_seat: her hand's seat on his palm (palm20 table key) and psi; 'released' from the release on.
Writes m23/exitexport23_<rows>_<beat><tag>.json.
  .venv/bin/python scratch/m3_dance/grip2/m23/exitexport23.py <rows> <beat> path=<exitturn23 path json> [tag=]"""
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; ROOT = M23.parents[3]; sys.path.insert(0, str(ROOT / "scripts/m5")); sys.path.insert(0, str(M23.parent / "m20"))
import joints as J, gridsum20 as GS
_a = list(sys.argv); QN, BEAT = _a[1], _a[2]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
P = json.loads((ROOT / opt("path")).read_text()); OUT = M23 / f"exitexport23_{QN}_{BEAT}{opt('tag', '')}.json"; assert OUT.parent == M23
Q = GS.qrows(QN)[f"lead2/follow3 at {BEAT}"]; Z = np.load(ROOT / f"scratch/m3_dance/r42/rx/{Q['window'].split('/')[-1]}/joints.npz"); FZ = [int(x) for x in Z["frames"]]
B = np.load(ROOT / f"scratch/m3_dance/r42/out/body3u_{QN}_lead2_follow3_{BEAT}.npz", allow_pickle=True); FB = [int(x) for x in B["frames"]]; NB = [str(x) for x in B["lead_names"]]
jh, js = NB.index("mixamorig:LeftHand"), NB.index("mixamorig:Spine2"); rows = []; last = None
for p in P["path"]:
    f = p["frame"]
    if f not in FB or f not in FZ: continue
    i, k_ = FB.index(f), FZ.index(f); k = np.asarray(Z["kp_lead2"][k_], float); Ms, Hs = np.asarray(B["lead_M"][i][js], float), np.asarray(B["lead_head"][i][js], float); Mh, Hh = np.asarray(B["lead_M"][i][jh], float), np.asarray(B["lead_head"][i][jh], float)
    rel = p["her_seat"] == "released"
    th, th2 = (last if rel and last else (p["his_hand_turn_deg"], p["his_hand_in_plane_turn_deg"]))
    wh = k[7]; ax = (k[7] - k[6]) / np.linalg.norm(k[7] - k[6]); pn = np.cross(k[24 + 5] - k[24], k[24 + 17] - k[24]); pn = pn / np.linalg.norm(pn); pcm = 0.5 * (k[24] + k[24 + 9])
    Ra = J._rot(ax, th); pa = Ra @ (pcm - wh) + wh; Rb = J._rot(Ra @ pn, th2); Rr = Rb @ Ra; cR = Rb @ (wh - Ra @ wh - pa) + pa
    Mn = Rr @ Mh; Hn = Rr @ Hh + cR
    rows.append({"frame": f, "count": p["count"], "theta_forearm_deg": th, "theta_in_plane_deg": th2, "released": rel, "her_seat": p["her_seat"], "psi": p["psi"],
                 "hand_in_spine2_3x3": np.round(Ms.T @ Mn, 6).tolist(), "delta_in_spine2_3x3": np.round(Ms.T @ Rr @ Ms, 6).tolist(), "hand_head_in_spine2_m": np.round(Ms.T @ (Hn - Hs), 5).tolist(),
                 "hand_head_moved_m": round(float(np.linalg.norm(Hn - Hh)), 4)})
    if not rel: last = (th, th2)
O = {"_doc": __doc__.split("Writes")[0].strip(), "rows_file": QN, "beat": BEAT, "path": opt("path"), "release_count": P.get("release_count"), "apart_frames_to_hook": P.get("apart_frames_to_hook"), "rows": rows}
OUT.write_text(json.dumps(O)); print(OUT, len(rows), "rows; release", P.get("release_count"))
