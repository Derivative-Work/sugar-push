"""Round 27, phase B: her shoulder model, for the continuous solve of her arm and her hand on his (human interventions 74, decisions 202).
Everything is read in her chest (thorax) frame after ISB (Wu et al. 2005, J Biomech 38:981-992): X forward, Y up, Z right, origin the
middle of her shoulders (joints.thorax). Her right arm only. Hard limits make a state or a step impossible; comfort terms are costs.

STATIC, per frame (hard):
  S1. scripts/m5/joints.py, unchanged: no injury limit and no loaded combination passed (sources there: AAOS / Greene & Heckman 1994,
      Clarkson 2000, Norkin & White 2016, Neer 1972, Hawkins & Kennedy 1980, Rowe & Zarins 1981), with at least MARGIN (1) degree of
      headroom, as the rig's 26b check asked.
  S2. The reach cone overhead. The humerus's reachable directions are a cone (the "sinus cone") that is widest in the scapular plane and
      narrows across the body and behind it as the arm rises (Engin & Chen 1986, J Biomech Eng 108:215-221; Klopcar, Tomsic & Lenarcic
      2007, J Biomech 40:86-91, the arm-reachable workspace from a shoulder-girdle model). Above about 120 degrees the arm gets there
      only with the girdle: the scapula rotates upward about 50 degrees, tilts back about 30 and turns out about 24 by full elevation
      (McClure et al. 2001, J Shoulder Elbow Surg 10:269-277, bone pins), about 1 degree of scapula to 2 of humerus overall (Inman,
      Saunders & Abbott 1944, J Bone Joint Surg 26:1-30), and the clavicle rises and retracts with it (Ludewig et al. 2009, J Bone
      Joint Surg Am 91:378-389). The rig's body doesn't move her girdle, so the cone is applied as a limit on the humerus's direction:
      across the body (past her mid-plane toward her left) at most ACROSS_LO (45, joints.py's) up to 90 of elevation, falling linearly
      to ACROSS_HI (20) at 150 and above. joints.py's behind limits (60 low, 45 at 90, 30 overhead) already narrow the same way.
  S3. The axial rotation's range depends on where the humerus points in that cone, not on elevation alone (Wang et al. 1998, J Biomech
      31:899-908: 94-157 degrees of range over the cone, least at the cone's edges). joints.py's internal and external limits stand;
      the comfort term C2 keeps her away from both, more so near the cone's edge (C1 counts S2's headroom as a margin too).
  S4. Her elbow never in across her front (human interventions 74, "Not acceptable"; out where the joints allow, human interventions
      66), defined on the elbow's centre E against her body:
        - never medial to her sternum's sagittal plane: E's right component >= 0;
        - beside her head, never over it or in front of her face: wherever E is above UPH (5 cm) over her shoulder line, its right
          component is at least her head's half width (half the ears' distance, 8.3 cm on follow3) plus HEADPAD (2 cm);
        - clear of her head: E at least ELB_HEAD (14 cm) from her head's centre (the ears' middle), her forearm's and upper arm's centre
          lines at least SEG_HEAD (12.5 cm) (a head about 9-10 cm round plus the limb's half thickness).
KINEMATIC, between frames (her arm against her body, at 30 frames a second; hard):
  K1. The humerus's direction turns against her chest by at most HUM_RATE (10 degrees a frame, 300 a second). Phase A: QH8b's arm
      reached 13.5, QH8c3's 20.6, while her chest turned at most 17.4 (renders/m5/grip2/round27/armlead27_QH8c3_QH8b.png).
  K2. The humerus turns about its own long axis by at most AX_RATE (12 degrees a frame), read by swing and twist (twist()): the
      angles' own difference jumps overhead, where the plane of elevation and the axial rotation are undefined (joints.py's gimbal).
  K3. Her elbow moves in her chest frame by at most ELB_REL (5 cm a frame); in the world by at most 9 cm (the brief; aim 8).
  K4. Her arm doesn't lead her turn: the elbow's azimuth about her vertical axis gains on her chest's yaw by at most LEAD_RATE (3
      degrees a frame) and LEAD_MAX (15) in all from count 2.75 (frame 1232), throughout, his raise included (the coordinator's
      checkpoint reply: the arm going round before her body does, 2.9-3.6, is likely part of what the human saw). Phase A found QH8c3's
      arm 2-2.4 times her chest's rate at 4.15-4.25 and 4.5-4.7 (+30 and +59 degrees), whipping back up to 65 degrees a frame between,
      and its swivel 50-70 degrees ahead over 2.9-3.6 while her chest was still.
COMFORT (costs): C1 headroom under 10 degrees to any limit of S1/S2 (squared); C2 axial rotation from neutral (joints.py's reading:
  neutral = the forearm forward with the arm at the side; overhead read on the flexion path, Codman's paradox); C3 the elbow outside 15-110
  of flexion; C4 the wrist off neutral (against the palms' natural limits, flexion 40, extension 65, radial 20, ulnar 25); C5 the forearm
  off neutral (against 64); C6 the elbow less than OUT_GOOD (18 cm) out to her right (human interventions 66); C7 the rates above 60% of
  K1-K3.
In code: arm_angles(T, S, E, W, I, Mi, Li) (joints.arm_frame vectorised, the right arm; checked against it by test()); margins(a) -> the
headroom to each limit; static(...) -> (ok, margin, why, comfort, geometry); kin(prev, cur) -> (ok, cost, why).
  .venv/bin/python scratch/m3_dance/grip2/m23/shoulder27.py test"""
import sys, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / "scripts/m5"))
import joints as J
MARGIN = 1.0; ACROSS_LO, ACROSS_HI = 45.0, 20.0; UPH, HEADPAD, ELB_HEAD, SEG_HEAD = 0.05, 0.02, 0.14, 0.125
HUM_RATE, AX_RATE, ELB_REL, ELB_WORLD, LEAD_RATE, LEAD_MAX = 10.0, 12.0, 0.05, 0.09, 3.0, 15.0; OUT_GOOD = 0.18
def _n(v): v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.maximum(n, 1e-12)
def _dot(a, b): return np.einsum("...i,...i->...", a, b)
def arm_angles(T, S, E, W, I, Mi, Li, carry=0.0):
    """joints.arm_frame for her right arm, vectorised over candidates (arrays (N,3), world, metres; T the chest frame 3x3). Straight elbows
    (under 20 degrees) read with the forearm's rotation `carry` (joints.py: carried from the nearest bent frame; 0 = neutral)."""
    L = lambda p: np.asarray(p, float) @ T          # (T.T @ p for each row)
    S, E, Wr, I, Mi, Li = (np.broadcast_to(L(p), np.broadcast_shapes(np.shape(S), np.shape(E), np.shape(W))) for p in (S, E, W, I, Mi, Li))
    u = S - E; f = _n(Wr - E); Yh = _n(u); k = _n(Li - I); h = _n(Mi - Wr)
    bend = np.degrees(np.arccos(np.clip(_dot(Yh, f), -1, 1))); flex = 180.0 - bend; straight = flex < J.STRAIGHT
    b_act = _n(u - f * _dot(u, f)[..., None])
    n0 = -b_act; k_p = _n(k - f * _dot(k, f)[..., None]); n0p = _n(n0 - f * _dot(n0, f)[..., None])
    pron_b = -np.degrees(np.arctan2(_dot(np.cross(n0p, k_p), f), _dot(n0p, k_p)))
    c = math.radians(carry); kr = k * math.cos(c) + np.cross(f, k) * math.sin(c) + f * _dot(f, k)[..., None] * (1 - math.cos(c))          # (Rodrigues: rot(f, carry) @ k)
    d_s = _n(-kr); d_s = _n(d_s - f * _dot(d_s, f)[..., None])
    hyper_m = straight & (flex > 1.0) & (_dot(b_act, d_s) < 0.0)
    pron = np.where(straight, carry, pron_b); hyper = np.where(hyper_m, flex, 0.0); flex = np.where(hyper_m, -flex, flex)
    d_flex = np.where(straight[..., None], d_s, b_act)
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
    fs = _n(-Yh * c30 + _n(d_flex - Yh * _dot(d_flex, Yh)[..., None]) * s30); fv = np.where(straight[..., None], fs, f)
    Zh = _n(np.cross(fv, Yh)); Xh = np.cross(Yh, Zh)          # (R's columns Xh, Yh, Zh in chest coordinates: R[i, j] = col_j[i])
    elev = np.degrees(np.arccos(np.clip(Yh[..., 1], -1, 1))); sb = -np.sin(np.radians(elev)); sb = np.where(np.abs(sb) < 1e-9, -1e-9, sb)
    plane = np.degrees(np.arctan2(Yh[..., 0] / sb, Yh[..., 2] / sb)); axial = np.degrees(np.arctan2(Xh[..., 1] / sb, -Zh[..., 1] / sb))
    low = elev < 10.0; plane = np.where(low, 0.0, plane); axial = np.where(low, np.degrees(np.arctan2(Zh[..., 0], Xh[..., 0])), axial)
    ax_isb = axial; w = np.clip((elev - J.OVERHEAD[0]) / (J.OVERHEAD[1] - J.OVERHEAD[0]), 0.0, 1.0)
    axial = ax_isb + w * ((((ax_isb + 90.0 - plane) + 180.0) % 360.0 - 180.0) - ax_isb)
    pn = _n(np.cross(h, k)); wflex = np.degrees(np.arctan2(-_dot(f, pn), _dot(f, h))); wdev = np.degrees(np.arctan2(_dot(f, k), _dot(f, h)))
    return {"shoulder_elevation": elev, "shoulder_plane": plane, "shoulder_axial": axial, "shoulder_axial_isb": ax_isb, "elbow_flexion": flex, "elbow_hyperextension": hyper,
            "pronation": pron, "wrist_flexion": wflex, "wrist_deviation": wdev, "straight": straight}
NAMES = ["elevation", "arm behind the body", "arm across the body", "internal rotation", "external rotation", "elbow flexion", "elbow hyperextension", "pronation", "supination",
         "wrist flexion", "wrist extension", "radial deviation", "ulnar deviation", "high elevation with internal rotation", "external rotation with the arm out and back",
         "arm behind raised with internal rotation", "reach cone across (S2)"]
def margins(a, cone=True):
    """headroom (degrees) to each of joints.py's injury limits and combinations (d26b's margin, vectorised), plus S2. -> (N, len(NAMES))"""
    e, p, ax = a["shoulder_elevation"], a["shoulder_plane"], a["shoulder_axial"]; L_ = J.LIM; lerp = lambda x0, x1, t: x0 + (x1 - x0) * np.clip(t, 0, 1)
    ir = lerp(L_["ir0"], L_["ir90"], e / 90.0); er = lerp(L_["er0"], L_["er90"], e / 90.0)
    behind_l = np.where(e <= 90, lerp(L_["behind0"], L_["behind90"], e / 90.0), lerp(L_["behind90"], L_["behind150"], (e - 90.0) / 60.0))
    se = np.sin(np.radians(e)); dx, dz = se * np.sin(np.radians(p)), se * np.cos(np.radians(p))
    behind = np.degrees(np.arcsin(np.clip(-dx, 0, 1))); across = np.degrees(np.arcsin(np.clip(-dz, 0, 1)))
    wf, wd = a["wrist_flexion"], a["wrist_deviation"]; WI = L_["wrist_injury"]; fl = a["elbow_flexion"]; pr = a["pronation"]
    across_l = lerp(ACROSS_LO, ACROSS_HI, (e - 90.0) / 60.0) if cone else np.full_like(e, 1e3)
    cols = [L_["elev_max"] - e, behind_l - behind, L_["across"] - across, ir - np.maximum(ax, 0), er - np.maximum(-ax, 0), L_["flex_max"] - np.maximum(fl, 0), L_["hyper"]["her"] - a["elbow_hyperextension"],
            L_["pron"] - np.maximum(pr, 0), L_["sup"] - np.maximum(-pr, 0), WI["flex"] - np.maximum(wf, 0), WI["ext"] - np.maximum(-wf, 0), WI["rad"] - np.maximum(wd, 0), WI["uln"] - np.maximum(-wd, 0),
            np.maximum(120.0 - e, 50.0 - ax), np.maximum.reduce([75.0 + ax, 60.0 - e, e - 120.0, 10.0 - behind]), np.maximum.reduce([25.0 - behind, 60.0 - e, 40.0 - ax]), across_l - across]
    return np.stack(cols, -1)
def elbow_geom(T, O, head, E, W, S):
    """S4's quantities: E's offsets in her chest frame (forward, up, right; m), and the clearances to her head (m)"""
    El = (np.asarray(E, float) - O) @ T
    def segd(A, B, P):
        ab = B - A; t = np.clip(_dot(P - A, ab) / np.maximum(_dot(ab, ab), 1e-12), 0, 1); return np.linalg.norm(A + ab * t[..., None] - P, axis=-1)
    return {"fwd": El[..., 0], "up": El[..., 1], "right": El[..., 2], "elb_head": np.linalg.norm(np.asarray(E, float) - head, axis=-1),
            "fore_head": segd(np.asarray(E, float), np.asarray(W, float), head), "upper_head": segd(np.asarray(S, float), np.asarray(E, float), head)}
def geom_ok(g, half_w):
    need = np.where(g["up"] > UPH, half_w + HEADPAD, 0.0)
    return (g["right"] >= need) & (g["elb_head"] >= ELB_HEAD) & (g["fore_head"] >= SEG_HEAD) & (g["upper_head"] >= SEG_HEAD)
def comfort(a, mg, g):
    m = np.delete(mg, NAMES.index("elbow hyperextension"), axis=-1).min(-1); m = np.minimum(m, np.where(a["elbow_hyperextension"] > 0, mg[..., NAMES.index("elbow hyperextension")], 1e3)); c = 0.5 * np.maximum(0.0, 10.0 - m) ** 2 + (a["shoulder_axial"] / 45.0) ** 2 + (np.maximum(15.0 - a["elbow_flexion"], 0) / 10.0) ** 2 + (np.maximum(a["elbow_flexion"] - 110.0, 0) / 10.0) ** 2
    wf, wd = a["wrist_flexion"], a["wrist_deviation"]; c = c + (np.where(wf > 0, wf / 40.0, wf / 65.0)) ** 2 + (np.where(wd > 0, wd / 20.0, wd / 25.0)) ** 2 + (a["pronation"] / 64.0) ** 2
    return c + 0.2 * np.maximum(0.0, (OUT_GOOD - g["right"]) * 100.0)
def static(T, O, head, half_w, S, E, W, I, Mi, Li, carry=0.0):
    a = arm_angles(T, S, E, W, I, Mi, Li, carry); mg = margins(a); g = elbow_geom(T, O, head, E, W, S); m = mg.min(-1)
    ok = (m >= MARGIN) & geom_ok(g, half_w); return ok, m, mg.argmin(-1), comfort(a, mg, g), g, a
def humerus_dir(T, S, E): return _n((np.asarray(E, float) - np.asarray(S, float)) @ T)
def humerus_frame(T, S, E, W):
    """the humerus's frame in her chest's coordinates (columns: X = Y x Z, Y = elbow to shoulder, Z = the arm's plane's normal, out), as
    joints.arm_frame builds it for a bent elbow; (..., 3, 3)"""
    S, E, W = (np.asarray(p, float) @ T for p in (S, E, W)); Yh = _n(S - E); f = _n(W - E); Zh = _n(np.cross(f, Yh)); Xh = np.cross(Yh, Zh); return np.stack([Xh, Yh, Zh], -1)
def twist(Ra, Rb):
    """K2: the humerus's turn about its own long axis between two frames (degrees), convention-free: swing a's long axis onto b's by the
    shortest rotation, then the angle about b's long axis from a's swung Z to b's Z (no gimbal overhead, unlike the angles' difference)"""
    ya, yb = Ra[..., :, 1], Rb[..., :, 1]; za, zb = Ra[..., :, 2], Rb[..., :, 2]; ax = np.cross(ya, yb); s = np.linalg.norm(ax, axis=-1); c = _dot(ya, yb)
    k = ax / np.maximum(s, 1e-12)[..., None]; zr = za * c[..., None] + np.cross(k, za) * s[..., None] + k * _dot(k, za)[..., None] * (1 - c)[..., None]
    zr = np.where((s < 1e-9)[..., None], za, zr); return np.degrees(np.arctan2(_dot(np.cross(zr, zb), yb), _dot(zr, zb)))
def test(n=4000, seed=0):
    rng = np.random.default_rng(seed); bad = 0; worst = {}
    for i in range(n):
        T = np.linalg.qr(rng.normal(size=(3, 3)))[0]
        if np.linalg.det(T) < 0: T[:, 2] *= -1
        S = rng.normal(size=3) * 0.1; E = S + _n(rng.normal(size=3)) * 0.3; W = E + _n(rng.normal(size=3)) * 0.24
        R = np.linalg.qr(rng.normal(size=(3, 3)))[0]; I, Mi, Li = W + R @ [0.02, 0.093, 0.029], W + R @ [0.013, 0.094, 0.005], W + R @ [-0.008, 0.085, -0.025]
        m = J.arm_frame("Right", T, S, E, W, I, Mi, Li); a = arm_angles(T, S[None], E[None], W[None], I[None], Mi[None], Li[None])
        for k in ("shoulder_elevation", "shoulder_plane", "shoulder_axial", "elbow_flexion", "pronation", "wrist_flexion", "wrist_deviation"):
            d = abs(((float(a[k][0]) - m[k]) + 180) % 360 - 180)
            if k == "shoulder_plane" and m["shoulder_elevation"] < 10: d = 0.0
            worst[k] = max(worst.get(k, 0.0), d)
            if d > 0.11: bad += 1
        inj = bool(J.tiers(m, "her")["injury"]); mg = margins(a, cone=False)[0].min()
        if inj != (mg < 0) and abs(mg) > 0.2: bad += 1; print("tier mismatch", inj, mg)
    print("arm_angles vs joints.arm_frame:", n, "random arms; worst differences (deg):", {k: round(v, 3) for k, v in worst.items()}, "mismatches:", bad); return bad == 0
if __name__ == "__main__" and "test" in sys.argv: sys.exit(0 if test() else 1)
