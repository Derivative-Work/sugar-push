"""Stage 3u, job 2: a turn model for the tuck, beside the dance's. Her yaw driven by his push: the force his hand puts on hers (his step
forward on 4 through his held frame: his pelvis' forward velocity along his facing, times a gain) at her hand's offset from her pivot axis
gives a torque; with her body's inertia, friction on the pivoting ball (constant) and a little drag, it starts from the push, picks up
through it, carries, and settles; the anchor's brake comes in from its count. Gain and ball friction are fitted so she turns as far as the
dance (to the anchor's facing) and stops at `stop`. Her hips follow her shoulders with a lag; her centre stays over her pivot ball through
the turn, then steps back into the anchor on 5.
  python -I model3u.py <body npz> <out prefix> [stop count]"""
import sys, json
import numpy as np
z = np.load(sys.argv[1]); OUT = sys.argv[2]; STOP = float(sys.argv[3]) if len(sys.argv) > 3 else 5.85
FPS = 30.0; UP = np.array([0.0, 0.0, 1.0])
cnt_all = z["count"]; sel = (cnt_all >= 2.2) & (cnt_all <= 7.8); cnt = cnt_all[sel]; fpc = 1.0 / np.median(np.diff(cnt)); dtc = 1.0 / fpc


def J(role, b):
    n = [str(x).split(":")[-1] for x in z[f"{role}_names"]]; return z[f"{role}_head"][sel, n.index(b)]


def facing(role, a, b):
    l = J(role, a) - J(role, b); l[:, 2] = 0; f = np.cross(l, UP); return f / np.linalg.norm(f, axis=1, keepdims=True)


yaw = lambda f: np.degrees(np.unwrap(np.arctan2(f[:, 1], f[:, 0])))
hf = facing("lead", "LeftUpLeg", "RightUpLeg"); hv = np.gradient(J("lead", "Hips"), axis=0) * FPS; vstep = np.clip((hv * hf).sum(1), 0.0, None)
sy = yaw(facing("follow", "LeftArm", "RightArm")); py = yaw(facing("follow", "LeftUpLeg", "RightUpLeg"))
rh = J("follow", "RightHand"); pel = J("follow", "Hips")
# her centre of mass (as ana3u.py)
def com():
    w = dict(head=0.0668, trunk=0.4257, uarm=0.0255, farm=0.0138, hand=0.0056, thigh=0.1478, shank=0.0481, foot=0.0129)
    n = [str(x).split(":")[-1] for x in z["follow_names"]]; T = lambda b: z["follow_tail"][sel, n.index(b)]
    P = w["head"] * (J("follow", "Head") + T("Head")) / 2 + w["trunk"] * sum(J("follow", b) for b in ("Hips", "Spine", "Spine1", "Spine2", "Neck")) / 5
    for s in ("Left", "Right"):
        P = P + w["uarm"] * (J("follow", s + "Arm") + J("follow", s + "ForeArm")) / 2 + w["farm"] * (J("follow", s + "ForeArm") + J("follow", s + "Hand")) / 2 + w["hand"] * (J("follow", s + "Hand") + J("follow", s + "HandMiddle1")) / 2
        P = P + w["thigh"] * (J("follow", s + "UpLeg") + J("follow", s + "Leg")) / 2 + w["shank"] * (J("follow", s + "Leg") + J("follow", s + "Foot")) / 2 + w["foot"] * (J("follow", s + "Foot") + J("follow", s + "ToeBase")) / 2
    return P / (w["head"] + w["trunk"] + 2 * sum(w[k] for k in ("uarm", "farm", "hand", "thigh", "shank", "foot")))
cm = com()
i0 = int(np.argmin(abs(cnt - 3.0))); i6 = int(np.argmin(abs(cnt - 6.5)))
turn_sign = np.sign(sy[i6] - sy[i0]); total = abs(sy[int(np.argmin(abs(cnt - 6.2)))] - sy[i0])     # the dance's turn, to the anchor's facing
# her pivot: the ball of her left foot where it plants for the pivot on 4 (the dance's own), her hand's lever from it
n_ = [str(x).split(":")[-1] for x in z["follow_names"]]; LB = J("follow", "LeftToeBase"); i4 = int(np.argmin(abs(cnt - 3.95))); piv = LB[i4].copy()
r = rh - piv; r[:, 2] = 0
tau_shape = turn_sign * np.cross(r, vstep[:, None] * hf)[:, 2]        # the push's torque, signed along her turn (+ turns her her way)
tau_shape = np.clip(tau_shape, 0.0, None)


def run(k, mu, c=0.4, brake=(5.5, 5.9, 6.0)):
    """her turn rate (deg a count) and angle from the push's torque (gain k), ball friction mu (deg/count^2) and drag c (1/count); from
    brake[0] the anchor's brake ramps in to brake[2] x mu by brake[1]"""
    w = np.zeros_like(cnt); a = np.zeros_like(cnt)
    for i in range(1, len(cnt)):
        b = cnt[i]; mf = mu * (1.0 + (brake[2] - 1.0) * np.clip((b - brake[0]) / (brake[1] - brake[0]), 0, 1))
        acc = k * tau_shape[i] - c * w[i - 1]
        wn = w[i - 1] + acc * dtc
        wn = max(0.0, wn - mf * dtc) if wn > 0 else 0.0           # the ball's friction only resists her turn
        w[i] = wn; a[i] = a[i - 1] + 0.5 * (w[i] + w[i - 1]) * dtc
    return w, a


# fit gain and friction: turn `total` and come to rest at STOP
best = None
for mu in np.linspace(20, 1500, 149):
    lo, hi = 1.0, 1e6
    for _ in range(60):
        k = np.sqrt(lo * hi); w, a = run(k, mu)
        if a[-1] < total: lo = k
        else: hi = k
    k = np.sqrt(lo * hi); w, a = run(k, mu); moving = np.flatnonzero(w > 1.0)
    if not len(moving): continue
    stop = cnt[moving[-1]]
    if best is None or abs(stop - STOP) < abs(best[2] - STOP): best = (k, mu, stop, w, a)
k, mu, stop, w, a = best
# hips follow the shoulders (first order, lag 0.12 count); her centre over the pivot through the turn, then back into the anchor on 5
psi = sy[i0] + turn_sign * a; hip = np.zeros_like(psi); hip[0] = py[0] - (py[i0] - psi[0]) * 0
Th = 0.12
hip = np.copy(psi); h = psi[0]
for i in range(len(cnt)): h = h + (psi[i] - h) * min(1.0, dtc / Th) if i else psi[0]; hip[i] = h
onset = lambda x: round(float(cnt[np.flatnonzero(x > 0.1 * x.max())[0]]), 2)
cmM = cm.copy()
i39, i50, i55 = (int(np.argmin(abs(cnt - c_))) for c_ in (3.9, 5.0, 5.5))
for i in range(len(cnt)):
    if 3.9 <= cnt[i] < 5.0: cmM[i, :2] = piv[:2] + (cm[i39, :2] - piv[:2]) * max(0.0, 1.0 - (cnt[i] - 3.9) / 0.2)
    elif 5.0 <= cnt[i] < 5.5: s_ = (cnt[i] - 5.0) / 0.5; s_ = s_ * s_ * (3 - 2 * s_); cmM[i, :2] = piv[:2] * (1 - s_) + cm[int(np.argmin(abs(cnt - 6.0))), :2] * s_
    elif cnt[i] >= 5.5: cmM[i, :2] = cm[int(np.argmin(abs(cnt - 6.0))), :2] if cnt[i] < 6.0 else cm[i, :2]
S = {"stop_target_count": STOP, "fitted": {"push_gain": round(float(k), 1), "ball_friction_deg_per_count2": round(float(mu), 1), "drag_per_count": 0.4, "anchor_brake": "x6 friction over 5.5-5.9", "stops_at": round(float(stop), 2)},
     "turn_deg": round(float(total), 1), "pivot_ball_xy": [round(float(v), 3) for v in piv[:2]],
     "model": {"push_onset": onset(vstep * (cnt > 3.0)), "torque_onset": onset(tau_shape), "turn_onset": onset(w), "peak_rate_deg_per_count": round(float(w.max()), 1), "peak_at": round(float(cnt[np.argmax(w)]), 2)},
     "dance": {"turn_onset": onset(turn_sign * np.gradient(sy) * fpc * (cnt > 3.0)), "peak_rate_deg_per_count": round(float((turn_sign * np.gradient(sy) * fpc).max()), 1)}}
json.dump({"summary": S, "series": {"count": cnt.round(4).tolist(), "model_rate": w.round(2).tolist(), "model_turn": a.round(2).tolist(), "model_hips_turn": (turn_sign * (hip - sy[i0])).round(2).tolist(),
           "dance_turn": (turn_sign * (sy - sy[i0])).round(2).tolist(), "dance_hips_turn": (turn_sign * (py - py[i0])).round(2).tolist(), "push_mps": vstep.round(4).tolist(), "torque_shape": tau_shape.round(5).tolist(),
           "dance_com_xy": cm[:, :2].round(4).tolist(), "model_com_xy": cmM[:, :2].round(4).tolist()}}, open(OUT + ".json", "w"), indent=0)
print(json.dumps(S, indent=1))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
m = (cnt >= 2.5) & (cnt <= 7.5); X = cnt[m]
fig, ax = plt.subplots(4, 1, figsize=(11, 11), sharex=True)
ax[0].plot(X, vstep[m], label="his step forward (m/s): the push"); a0 = ax[0].twinx(); a0.plot(X, tau_shape[m] / max(1e-9, tau_shape.max()), "--", color="C1", label="the push's torque on her (shape)"); a0.set_ylabel("torque, scaled (dashed)")
ax[0].legend(loc="upper left", fontsize=8); a0.legend(loc="upper right", fontsize=8); ax[0].set_title("The push: his step through his held frame, at her hand's lever from her pivot")
ax[1].plot(X, (turn_sign * np.gradient(sy) * fpc)[m], label="dance: her shoulders' rate"); ax[1].plot(X, w[m], label="model: her rate"); ax[1].set_ylabel("deg/count"); ax[1].legend(fontsize=8); ax[1].set_title("Her turn rate")
ax[2].plot(X, (turn_sign * (sy - sy[i0]))[m], label="dance: shoulders"); ax[2].plot(X, (turn_sign * (py - py[i0]))[m], ":", label="dance: hips")
ax[2].plot(X, a[m], label="model: shoulders"); ax[2].plot(X, (turn_sign * (hip - sy[i0]))[m], ":", label="model: hips (lag 0.12 count)"); ax[2].set_ylabel("deg"); ax[2].legend(fontsize=8); ax[2].set_title("Her turn")
ax[3].plot(X, np.linalg.norm((cm - piv)[:, :2], axis=1)[m] * 100, label="dance: her centre from her pivot ball (cm)"); ax[3].plot(X, np.linalg.norm((cmM - piv)[:, :2], axis=1)[m] * 100, label="model")
ax[3].legend(fontsize=8); ax[3].set_title("Her centre"); ax[3].set_xlabel("count")
for a_ in ax: a_.grid(alpha=0.3)
for a_ in ax: a_.axvspan(4.0, 5.0, color="0.9", zorder=-1)
fig.tight_layout(); fig.savefig(OUT + "_timeline.png", dpi=110)
fig, a_ = plt.subplots(figsize=(8, 7)); mm = (cnt >= 3.0) & (cnt <= 6.5)
a_.plot(cm[mm, 0], cm[mm, 1], "o-", ms=2, label="dance: her centre"); a_.plot(cmM[mm, 0], cmM[mm, 1], "o-", ms=2, label="model: her centre")
a_.plot(rh[mm, 0], rh[mm, 1], "-", color="C3", lw=1, label="joined hands"); a_.scatter([piv[0]], [piv[1]], marker="*", s=150, color="k", label="her pivot ball (left, on 4)")
for c_ in (3.0, 4.0, 5.0, 5.5, 6.0, 6.5):
    i = int(np.argmin(abs(cnt - c_))); a_.annotate(f"{c_:.1f}", cm[i, :2], fontsize=7, color="C0"); a_.annotate(f"{c_:.1f}", cmM[i, :2], fontsize=7, color="C1")
    for yv, col in ((sy[i], "C0"), (sy[i0] + turn_sign * a[i], "C1")):
        d = np.array([np.cos(np.radians(yv)), np.sin(np.radians(yv))]) * 0.06; P = cm[i, :2] if col == "C0" else cmM[i, :2]; a_.arrow(P[0], P[1], d[0], d[1], head_width=0.01, color=col, alpha=0.6)
a_.set_aspect("equal"); a_.grid(alpha=0.3); a_.legend(fontsize=8); a_.set_title("Top down, counts 3-6.5: her centre, dance and model (arrows: her facing)")
fig.tight_layout(); fig.savefig(OUT + "_topdown.png", dpi=110); print("WROTE", OUT)
