"""M3 dance rig: West Coast Swing dancers on the beat grid, in config/world.json's frame (decisions 8).

API (for the lead agent, to put the dancers into the ballroom without resetting it):
    import sys; sys.path.insert(0, "blender"); import dance
    info = dance.add_dancers(span=("14.3", "19.1"), lanes=None, into_current=True)
  span: (bar_a, bar_b) in bar.beat ("14.3" = bar 14 beat 3); an integer end bar runs through that bar (19, 24 =
  47.88-63.86 s). lanes: lane indices (world.json lane_y order, -Y first) or None for all seven and the instructor.
  into_current: add to the open scene (True) or a new empty one. Returns a dict: the collection, the frame range,
  each person's rig and role, the Follow's and her partner's track per frame (for cameras), the check numbers and
  the joints per frame (for pose guides). Frames are song frames at 30 fps (frame = round(seconds x 30); world.json
  "time"); the scene's frame range is widened to cover them, nothing else in the scene is touched.

CLI (a plain floor with the lane marks, the cameras, previews, guides, checks):
    blender -b --factory-startup --python blender/dance.py -- --span chorus1 [--what solve,preview,guides,stills]
  --span: a name in config/dance.json "spans" (rotation1, chorus1) or "bar_a:bar_b".
  Writes renders/m3/dance/<span>/: preview frames per camera, guides/<kind>/ (depth PNGs; pose joints and camera
  as npz for blender/dance_post.py, which draws the OpenPose skeletons, makes the MP4s and the contact sheets),
  checks.json, plan.txt.
Choreography: blender/dance_steps.py; posing: blender/dance_body.py. Seeds: config/seeds.json main 41 through the
named streams in dance_steps.py (m3_dance_style, m3_dance_class_lane<i>_seg<k>, m3_dance_restart_<k>).
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dance_body as DB  # noqa: E402
import dance_steps as DS  # noqa: E402

ROOT = HERE.parent
Z = Vector((0, 0, 1))


def cfg_load():
    return DS.load_json("config/dance.json")


def v3(xy, z=0.0):
    return Vector((float(xy[0]), float(xy[1]), z))


def clamp(x, a, b):
    return a if x < a else b if x > b else x


# ---------------------------------------------------------------- one dancer

class Dancer:
    def __init__(self, name, track, coll, rig, cfg, dims):
        self.name, self.track, self.coll, self.rig = name, track, coll, rig
        self.role = track.role
        self.cfg = cfg
        self.body = DB.Body(rig)
        self.dims = dims
        self.rec = DB.Rec(self.body)
        Bc = cfg["body"]
        # static finger curls (not keyed): a light hook on the connection hands, relaxed otherwise
        cl = Bc["curl_lead_conn"] if self.role == "lead" else Bc["curl_follow_conn"] if self.role == "follow" \
            else Bc["curl_free"]
        for s in ("Left", "Right"):
            self.body.curl(s, cl[0], cl[1])
        self.body.keep()
        DB.apply_static(self.body, DB.FINGERS)
        self.hip_rel = {s: self.body.rinv[DB.bn("Hips")] @ self.body.rest[DB.bn(f"{s}UpLeg")] for s in ("Left", "Right")}
        self.kp = []
        self.state = {}

    # feet ----------------------------------------------------------------
    def foot_pose(self, side, ref, fyaw, pitch, lift):
        """Ankle position and foot / toe orientations from the choreography's floor point (between heel and ball),
        yaw (degrees), pitch (+ heel up about the ball, - toe up about the heel) and lift."""
        F = self.dims["feet"][side]
        Rz = Matrix.Rotation(math.radians(fyaw + 90.0), 3, "Z")
        Rp = Matrix.Rotation(math.radians(pitch), 3, "X")
        P = v3(ref)
        if pitch >= 0:
            piv = P + Rz @ (F["ball"] - F["ref"])
            ank = piv + Rz @ Rp @ (F["ankle"] - F["ball"])
            Rt = Rz
        else:
            piv = P + Rz @ (F["heel"] - F["ref"])
            ank = piv + Rz @ Rp @ (F["ankle"] - F["heel"])
            Rt = Rz @ Rp
        ank.z += lift
        rf = self.body.rest[DB.bn(f"{side}Foot")].to_3x3()
        rt = self.body.rest[DB.bn(f"{side}ToeBase")].to_3x3()
        return ank, Rz @ Rp @ rf, Rt @ rt

    def lower(self, t, partner_xy=None):
        """Hips, spine and legs for time t; returns the dancer's frame (pelvis point, forward, left)."""
        B, tr, Bc = self.body, self.track, self.cfg["body"]
        B.reset()
        yaw = float(tr.yaw(t)[0])
        lean = float(tr.lean(t)[0])
        pel = tr.pelvis(t)
        dip = tr.dip_at(t, tr.style["dip"], Bc["dip_tau"])
        f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        l = Vector((-f.y, f.x, 0))
        feet = {}
        self.state["feet"] = {}
        for s, F in (("Left", "L"), ("Right", "R")):
            ref, fyaw, pitch, lift, planted, key = tr.foot_at(F, t)
            feet[s] = self.foot_pose(s, ref, fyaw, pitch, lift)
            self.state["feet"][s] = (planted, key, feet[s][0].copy())
        # hips: the pelvis carries a third of the lean; as high as both legs reach (soft knees), dipping after steps
        lp = 0.35 * lean
        R3 = Quaternion(l, -math.radians(lp)).to_matrix() @ Matrix.Rotation(math.radians(yaw + 90.0), 3, "Z")
        rh = B.rest[DB.bn("Hips")]
        z0 = rh.translation.z - Bc["knee_drop"] - dip
        M = (R3 @ rh.to_3x3()).to_4x4()
        M.translation = Vector((pel[0], pel[1], z0))
        k = Bc["leg_reach"]
        L = self.dims["leg"]
        z = z0
        for s in ("Left", "Right"):
            hj = (M @ self.hip_rel[s]).translation
            a = feet[s][0]
            dxy = math.hypot(hj.x - a.x, hj.y - a.y)
            if dxy < k * L:
                z = min(z, a.z + math.sqrt((k * L) ** 2 - dxy ** 2) + (z0 - hj.z))
        M.translation.z = z
        self.state["hip_drop"] = z0 - z
        B.set_M("Hips", M)
        # spine: the rest of the lean, and a twist of the chest toward the partner
        tw = 0.0
        if partner_xy is not None:
            d = Vector((partner_xy[0] - pel[0], partner_xy[1] - pel[1], 0))
            if d.length > 0.05:
                a = math.degrees(math.atan2(d.y, d.x)) - yaw
                a = (a + 180) % 360 - 180
                tw = clamp(a, -50, 50) * 0.45
        for b, kl, kt in (("Spine", 0.3, 0.3), ("Spine1", 0.35, 0.35), ("Spine2", 0.35, 0.35)):
            q = Quaternion(Z, math.radians(tw * kt)) @ Quaternion(l, -math.radians(0.65 * lean * kl))
            B.turn(b, q)
        # legs
        for s in ("Left", "Right"):
            ank, Rf, Rt = feet[s]
            fy = Rf @ B.rest[DB.bn(f"{s}Foot")].to_3x3().inverted() @ Vector((0, -1, 0))
            fy.z = 0
            fy.normalize()
            hip = B.head(f"{s}UpLeg")
            side = 1 if s == "Left" else -1
            pole = (hip + ank) / 2 + fy * 0.6 + l * side * 0.06
            B.two_bone(f"{s}UpLeg", f"{s}Leg", ank, pole, reach=1.0)
            B.orient(f"{s}Foot", Rf)
            B.orient(f"{s}ToeBase", Rt)
        self.state.update(yaw=yaw, f=f, l=l, tw=tw, pel=B.head("Hips"))
        return self.state

    # arms ----------------------------------------------------------------
    def free_target(self, side, t, partnered):
        """A free hand's palm point, finger direction, palm normal and elbow pole."""
        B, st = self.body, self.state
        yaw = st["yaw"] + st["tw"]
        f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        l = Vector((-f.y, f.x, 0))
        sg = 1.0 if side == "Left" else -1.0
        Ph = st["pel"]
        S = B.head(f"{side}Arm")
        u = self.track.style["free_arm"]
        hw = self.dims["hip_w"] + 0.07
        if self.role == "instructor" and side == "Right":
            r = DS.smooth(float(self.track.raise_r(t)[0]))
            low = (Ph + sg * hw * l + 0.08 * f - 0.03 * Z, (-Z + 0.3 * f).normalized(), -sg * l)
            hi = (S + sg * 0.24 * l + 0.06 * f + 0.40 * Z, Z.copy(), f.copy())
            P = low[0].lerp(hi[0], r)
            y = low[1].lerp(hi[1], r).normalized()
            n = low[2].lerp(hi[2], r).normalized()
            pole = S + sg * l * (0.15 + 0.3 * r) - Z * (0.4 - 0.45 * r) - f * 0.2 * (1 - r)
            return P, y, n, pole
        if partnered and self.role == "follow":
            # styled: forearm forward at the waist, palm down (the free arm in a pass)
            P = Ph + sg * (hw + 0.02 * u) * l + (0.16 + 0.06 * u) * f + (0.05 + 0.05 * u) * Z
            y = (f + sg * 0.3 * l - 0.15 * Z).normalized()
            n = (-Z * 0.8 - sg * l * 0.3).normalized()
            pole = S + sg * l * 0.28 - Z * 0.35 - f * 0.15
            return P, y, n, pole
        if partnered:
            P = Ph + sg * hw * l + 0.14 * f + 0.02 * Z
            y = (f * 0.6 - Z * 0.7 + sg * 0.15 * l).normalized()
            n = (-sg * l * 0.8 - Z * 0.2).normalized()
            pole = S + sg * l * 0.2 - Z * 0.4 - f * 0.25
            return P, y, n, pole
        # relaxed, swinging against the legs when walking
        sw = 0.0
        feet = st["feet"]
        other = "Right" if side == "Left" else "Left"
        fo = feet[other][2]
        sw = clamp((fo - Ph).dot(f) / 0.3, -1, 1) * 0.11
        P = Ph + sg * hw * l + (0.07 + sw) * f - 0.11 * Z
        y = (-Z + (0.3 + sw) * f).normalized()
        n = -sg * l
        pole = S + sg * l * 0.12 - f * 0.3 - Z * 0.4
        return P, y, n, pole

    def arm(self, side, P, y, n, pole):
        """Shoulder blade toward a far target, the arm by two-bone IK so the palm point lands on P (two passes on
        the wrist target), the hand turned within the wrist limits. Returns the reach ratio (wanted distance from
        the shoulder over the arm's length; over the reach limit the arm stops short)."""
        B = self.body
        Bc = self.cfg["body"]
        shb = B.head(f"{side}Shoulder")
        ah = B.head(f"{side}Arm")
        Lm = self.dims["arm"]
        ratio = (P - ah).length / Lm
        kx = clamp((ratio - 0.78) / 0.2, 0, 1)
        if kx > 0:
            v0, v1 = ah - shb, P - shb
            q = v0.rotation_difference(v1)
            ang = min(q.angle * 0.35 * kx, math.radians(13))
            if q.angle > 1e-4:
                B.turn(f"{side}Shoulder", Quaternion(q.axis, ang))
        W = P - y * 0.05 - n * 0.018
        r = 0.0
        for _ in range(3):
            _, r = B.two_bone(f"{side}Arm", f"{side}ForeArm", W, pole, reach=Bc["arm_reach"])
            B.hand_to(side, y, n)
            e = P - B.palm_point(side)
            if e.length < 0.0015:
                break
            W = W + e
        return r

    def look(self, target, tilt=0.0):
        """Turn neck and head toward a world point (yaw within 65 degrees of the chest, pitch within 25)."""
        B = self.body
        H = B.head("Head")
        Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
        fwd = Rh @ Vector((0, -1, 0))
        d = Vector(target) - H
        fh = Vector((fwd.x, fwd.y, 0))
        dh = Vector((d.x, d.y, 0))
        if fh.length < 1e-6 or dh.length < 1e-6:
            return
        yaw = math.degrees(math.atan2(fh.x * dh.y - fh.y * dh.x, fh.dot(dh)))
        yaw = clamp(yaw, -65, 65)
        pit = math.degrees(math.atan2(d.z, dh.length)) - math.degrees(math.atan2(fwd.z, fh.length))
        pit = clamp(pit, -25, 25)
        for b, k in (("Neck", 0.4), ("Head", 0.6)):
            B.turn(b, Quaternion(Z, math.radians(yaw * k)))
        lat = Z.cross(dh.normalized())
        for b, k in (("Neck", 0.4), ("Head", 0.6)):
            B.turn(b, Quaternion(lat, -math.radians(pit * k)))
        if tilt:
            B.turn("Head", Quaternion(dh.normalized(), math.radians(tilt)))


# ---------------------------------------------------------------- the floor: plan, people, solve, checks

class Floor:
    def __init__(self, cfg, span, lanes=None, parent=None):
        self.cfg = cfg
        self.grid = DS.Grid(swing=cfg["swing"])
        g = self.grid
        a = DS.parse_barbeat(span[0])
        b = DS.parse_barbeat(span[1], end=True)
        self.b0, self.b1 = g.index(*a), g.index(*b)
        self.t0, self.t1 = g.time(self.b0), g.time(self.b1)
        fps = g.fps
        self.fps = fps
        self.frames = list(range(int(round(self.t0 * fps)), int(round(self.t1 * fps))))
        cast = cfg["cast"]
        people = sorted(set(cast["leads_by_lane"]) | set(cast["follows_by_lane"]) | {cast["instructor"]})
        self.lib = DB.link_people(people)
        self.parent = parent or bpy.context.scene.collection
        self.coll = bpy.data.collections.new("dancers")
        self.parent.children.link(self.coll)
        # local rigs first (their sizes set the couples' distances), then the plan
        tmp = {}
        dims = {}
        for p in people:
            c, rig = DB.local_copy(self.lib[p], f"fig{p:02d}", self.coll)
            tmp[p] = (c, rig)
            body = DB.Body(rig)
            dims[p] = DB.measure(c, rig, body)
        self.plan = DS.Plan(cfg, self.grid, dims=dims, end_beat=self.b1 + 4)
        self.dancers = {}
        keep = self._who(lanes)
        for name, tr in self.plan.tracks.items():
            c, rig = tmp[tr.person]
            if name not in keep:
                continue
            nm = self.label(name)
            c.name = f"dance_{name}_fig{tr.person:02d}"
            rig.name = f"{c.name}_rig"
            c["dance_role"], c["dance_name"], c["dance_label"] = tr.role, name, nm
            self.dancers[name] = Dancer(name, tr, c, rig, cfg, dims[tr.person])
        for p, (c, rig) in tmp.items():
            if not any(d.track.person == p for d in self.dancers.values()):
                for o in list(c.objects):
                    bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
        self.couple_of = {}
        self.report = {"frames": 0}

    def label(self, name):
        cast = self.cfg["cast"]
        tr = self.plan.tracks[name]
        return cast["names"].get(str(tr.person), name)

    def _who(self, lanes):
        if lanes is None:
            return set(self.plan.tracks)
        lanes = set(lanes)
        keep = {f"lead{i}" for i in lanes}
        ys = [self.plan.lanes[i] for i in lanes]
        for name, tr in self.plan.tracks.items():
            if tr.role != "follow":
                continue
            for t in np.linspace(self.t0, self.t1, 40):
                p = tr.pelvis(t)
                if any(abs(p[1] - y) < 0.6 for y in ys):
                    keep.add(name)
                    break
        return keep

    # per frame ------------------------------------------------------------
    def solve_frame(self, t, checks=True):
        P, D = self.plan, self.dancers
        links = [L for L in P.links if float(L.w(t)[0]) > 1e-3 and L.lead in D and L.follow in D]
        partner = {}
        for L in links:
            partner[L.lead] = L.follow
            partner[L.follow] = L.lead
        for name, d in D.items():
            pn = partner.get(name)
            pxy = P.tracks[pn].pelvis(t) if pn else None
            d.lower(t, pxy)
        # connection targets
        tg = {}          # (dancer, side) -> list of (w, P, y, n, pole)
        conn = []
        both = {}
        for L in links:
            both.setdefault((L.lead, L.follow), []).append(L)
        g = self.cfg["geometry"]
        Bc = self.cfg["body"]
        for L in links:
            ld, fd = D[L.lead], D[L.follow]
            w = DS.smoother(float(L.w(t)[0]))
            r = DS.smooth(float(L.r(t)[0]))
            Sl, Sf = ld.body.head(f"{L.lside}Arm"), fd.body.head(f"{L.fside}Arm")
            h = 0.5 * (ld.dims["hips_z"] + fd.dims["hips_z"]) + g["conn_above_hips"]
            Rl, Rf = ld.dims["arm"], fd.dims["arm"]
            lo, hi = 0.0, 1.0
            for _ in range(24):
                s = (lo + hi) / 2
                C = Vector((Sl.x + s * (Sf.x - Sl.x), Sl.y + s * (Sf.y - Sl.y), h))
                if (C - Sl).length / Rl > (C - Sf).length / Rf:
                    hi = s
                else:
                    lo = s
            dxy = Vector((Sf.x - Sl.x, Sf.y - Sl.y, 0))
            dvec = dxy.normalized() if dxy.length > 1e-6 else ld.state["f"].copy()
            pair = both[(L.lead, L.follow)]
            if len(pair) == 2 and min(float(x.w(t)[0]) for x in pair) > 0.5:
                # two hands: in a little toward the line between the partners
                mid = (ld.state["pel"] + fd.state["pel"]) / 2
                ax = Vector((fd.state["pel"].x - ld.state["pel"].x, fd.state["pel"].y - ld.state["pel"].y, 0))
                if ax.length > 1e-6:
                    ax.normalize()
                    off = Vector((C.x - mid.x, C.y - mid.y, 0))
                    perp = off - ax * off.dot(ax)
                    if perp.length > 1e-6:
                        C = C - perp.normalized() * min(Bc["two_hand_inset"], perp.length)
            if r > 0:
                top = fd.body.tail("Head")
                hc = fd.body.mid("Head")
                k = 0.22
                Cr = Vector((hc.x + k * (Sl.x - hc.x), hc.y + k * (Sl.y - hc.y), top.z + 0.11))
                C = C.lerp(Cr, r)
            po = Bc["palm_offset"]
            Pl, Pf = C - dvec * po, C + dvec * po
            nl = (Z + 0.35 * dvec).lerp(-Z + 0.2 * dvec, r).normalized()
            yl = (dvec + Z * (-0.25 + 0.25 * r)).normalized()
            yf = (-dvec + Z * (-0.25 + 0.95 * r)).normalized()
            nf = (-nl).normalized()
            sgl = 1.0 if L.lside == "Left" else -1.0
            sgf = 1.0 if L.fside == "Left" else -1.0
            poll = Sl + ld.state["l"] * sgl * (0.3 + 0.15 * r) - Z * (0.35 - 0.3 * r) - dvec * (0.06 - 0.12 * r)
            polf = Sf + fd.state["l"] * sgf * (0.3 + 0.05 * r) - Z * (0.35 - 0.45 * r) + dvec * (0.06 - 0.1 * r)
            tg.setdefault((L.lead, L.lside), []).append((w, Pl, yl, nl, poll))
            tg.setdefault((L.follow, L.fside), []).append((w, Pf, yf, nf, polf))
            conn.append((L, w))
        ratios = {}
        for name, d in D.items():
            pn = partner.get(name) is not None
            for s in ("Left", "Right"):
                fP, fy, fn, fpole = d.free_target(s, t, pn)
                lst = tg.get((name, s), [])
                w = min(1.0, sum(x[0] for x in lst))
                if lst:
                    ws = sum(x[0] for x in lst)
                    cP = sum((x[1] * x[0] for x in lst), Vector()) / ws
                    cy = sum((x[2] * x[0] for x in lst), Vector()).normalized()
                    cn = sum((x[3] * x[0] for x in lst), Vector()).normalized()
                    cpole = sum((x[4] * x[0] for x in lst), Vector()) / ws
                    Pt = fP.lerp(cP, w)
                    y = fy.lerp(cy, w).normalized()
                    n = fn.lerp(cn, w).normalized()
                    pole = fpole.lerp(cpole, w)
                else:
                    Pt, y, n, pole = fP, fy, fn, fpole
                ratios[(name, s)] = (d.arm(s, Pt, y, n, pole), w)
        # heads
        for name, d in D.items():
            tr = d.track
            pn = partner.get(name)
            lk = self.plan.look_at(tr, t)
            if pn:
                tgt = D[pn].body.mid("Head")
            elif lk and lk[0] == "partner" and lk[1] in D:
                tgt = D[lk[1]].body.mid("Head")
            elif lk and lk[0] == "point":
                tgt = v3(lk[1], 1.4)
            else:
                tgt = d.state["pel"] + d.state["f"] * 3.0 + Vector((0, 0, 0.45))
            d.look(tgt, tr.style["head_tilt"])
        return conn, ratios, partner

    # the whole span ---------------------------------------------------------
    def solve(self, checks=True, contacts=True, log_every=60):
        t_start = time.time()
        D = self.dancers
        R = self.report
        R.update(frames=len(self.frames), people=len(D), skate=[], land=[], palms={}, stretch={}, wrist={},
                 contact={}, capsule={}, clearance=[])
        prev = {}
        parts = {}
        if contacts:
            for name, d in D.items():
                parts[name] = DB.body_parts(d.coll, d.body)
        kp = {name: [] for name in D}
        landed = {}
        foot_hist = {name: {"Left": [], "Right": []} for name in D}
        for i, f in enumerate(self.frames):
            t = f / self.fps
            conn, ratios, partner = self.solve_frame(t)
            for name, d in D.items():
                d.rec.add()
                dr = d.state.get("hip_drop", 0.0)
                if checks and dr > R.setdefault("hip_drop", {}).get(name, (0.0, 0))[0]:
                    R["hip_drop"][name] = (round(dr, 3), f)
                kp[name].append(np.concatenate(DB.keypoints(d.body, d.dims)))
            if not checks:
                continue
            # feet: planted speed (ankle and ball) and landing frames
            for name, d in D.items():
                for s in ("Left", "Right"):
                    planted, key, _ = d.state["feet"][s]
                    ank = d.body.head(f"{s}Foot")
                    ball = d.body.head(f"{s}ToeBase")
                    foot_hist[name][s].append((f, planted, id(key), key, ank.copy(), ball.copy()))
            # hands at the connection
            for L, w in conn:
                if w < 0.999:
                    continue
                ld, fd = D[L.lead], D[L.follow]
                dist = (ld.body.palm_point(L.lside) - fd.body.palm_point(L.fside)).length
                R["palms"].setdefault(f"{L.lead}:{L.lside}/{L.follow}:{L.fside}", []).append((f, dist))
            for (name, s), (r, w) in ratios.items():
                if w > 0.5 and r > self.cfg["body"]["arm_reach"]:
                    R["stretch"].setdefault(name, []).append((f, s, round(r, 3)))
                fl, dv, rl = D[name].body.wrist_angles(s)
                W = R["wrist"].setdefault(name, [0.0, 0.0, 0.0, 0.0, 0])
                W[0] = max(W[0], fl)
                W[1] = max(W[1], -fl)
                W[2] = max(W[2], dv)
                W[3] = max(W[3], -dv)
                lim = DB.WRIST
                if fl > lim["flex"] + 2 or -fl > lim["ext"] + 2 or dv > lim["rad"] + 2 or -dv > lim["uln"] + 2:
                    W[4] += 1
            if contacts:
                self._contacts(f, parts, partner)
            if i % log_every == 0:
                print(f"DANCE solve {i + 1}/{len(self.frames)} frame {f} ({time.time() - t_start:.1f} s)", flush=True)
        for name, d in D.items():
            d.rec.write(self.frames)
        self.kp = {name: np.array(v, np.float32) for name, v in kp.items()}
        if checks:
            self._feet_report(foot_hist)
        R["solve_s"] = round(time.time() - t_start, 1)
        return R

    def _contacts(self, f, parts, partner):
        """Hands and forearms against the dancer's own torso, head and thighs and the partner's (meshes riding their
        bones), and every limb capsule against the partner's; between couples the closest torsos."""
        D, R = self.dancers, self.report
        done = set()
        for name, d in D.items():
            pn = partner.get(name)
            for s in ("Left", "Right"):
                sph = DB.arm_spheres(d.body, s)
                hits = DB.sphere_hits(sph, parts[name], d.body)
                for pt, (pen, kind) in hits.items():
                    if pen > 0.02:
                        R.setdefault("contact_list", []).append((round(pen, 3), name, s, kind, f"own {pt}", f))
                    T = R["contact"].setdefault(f"own {pt}", {"n": 0, "clip": 0, "max": 0.0, "at": ""})
                    T["n"] += 1
                    if pen > DB.CLIP:
                        T["clip"] += 1
                    if pen > T["max"]:
                        T["max"], T["at"] = round(pen, 4), f"{name} {s} {kind} frame {f}"
                if pn:
                    hits = DB.sphere_hits(sph, parts[pn], D[pn].body)
                    for pt, (pen, kind) in hits.items():
                        T = R["contact"].setdefault(f"partner {pt}", {"n": 0, "clip": 0, "max": 0.0, "at": ""})
                        T["n"] += 1
                        if pen > DB.CLIP:
                            T["clip"] += 1
                        if pen > T["max"]:
                            T["max"], T["at"] = round(pen, 4), f"{name} {s} {kind} -> {pn} frame {f}"
            if pn and (pn, name) not in done:
                done.add((name, pn))
                ca = DB.capsules(d.body, d.dims)
                cb = DB.capsules(D[pn].body, D[pn].dims)
                for ka, (a0, a1, ra) in ca.items():
                    for kb, (b0, b1, rb) in cb.items():
                        # the connected forearms meet at the hands by design
                        if "ForeArm" in ka and "ForeArm" in kb:
                            continue
                        dist = DB.seg_dist(np.array(a0), np.array(a1), np.array(b0), np.array(b1))
                        pen = ra + rb - dist
                        key = "/".join(sorted((ka.replace("Left", "").replace("Right", ""),
                                               kb.replace("Left", "").replace("Right", ""))))
                        T = R["capsule"].setdefault(key, {"n": 0, "over": 0, "max": -9.0, "at": ""})
                        T["n"] += 1
                        if pen > 0.01:
                            T["over"] += 1
                        if pen > T["max"]:
                            T["max"], T["at"] = round(pen, 4), f"{name} {ka} / {pn} {kb} frame {f}"
        # between couples: torso-to-torso clearance
        names = list(D)
        mind = (9.0, "")
        for i, a in enumerate(names):
            ta = DB.capsules(D[a].body, D[a].dims)["torso"]
            for b in names[i + 1:]:
                if partner.get(a) == b:
                    continue
                tb = DB.capsules(D[b].body, D[b].dims)["torso"]
                dist = DB.seg_dist(np.array(ta[0]), np.array(ta[1]), np.array(tb[0]), np.array(tb[1])) - 0.24
                if dist < mind[0]:
                    mind = (dist, f"{a}/{b} frame {f}")
        R["clearance"].append(mind)

    def _feet_report(self, hist):
        """Foot speed while planted (ankle and ball, horizontal, m/s, frame to frame on the same plant), and each
        step's landing frame against its count (the frame where the solved ankle first reaches its plant)."""
        R = self.report
        sp = []
        worst = (0.0, "")
        land = []
        for name, H in hist.items():
            for s, rows in H.items():
                for (f0, p0, k0, key0, a0, b0), (f1, p1, k1, key1, a1, b1) in zip(rows, rows[1:]):
                    if p0 and p1 and k0 == k1:
                        v = max(math.hypot(a1.x - a0.x, a1.y - a0.y), math.hypot(b1.x - b0.x, b1.y - b0.y)) * self.fps
                        vz = abs(a1.z - a0.z) * self.fps
                        sp.append(max(v, vz))
                        if max(v, vz) > worst[0]:
                            worst = (max(v, vz), f"{name} {s} frame {f1}")
                # landings: per key that lands inside the span
                seen = {}
                for f, planted, kid, key, a, b in rows:
                    if planted and kid not in seen:
                        seen[kid] = (f, key)
                for kid, (f, key) in seen.items():
                    if key.kind in ("start", "hold") or not (self.t0 + 0.02 < key.t < self.t1 - 0.02):
                        continue
                    if key.kind == "mark" and key.lift == 0.0:
                        continue
                    land.append((f - key.t * self.fps, name, s, key.label, key.kind, f))
        sp = np.array(sp) if sp else np.zeros(1)
        R["skate"] = {"planted_frame_pairs": int(len(sp)), "median_mm_s": round(float(np.median(sp)) * 1000, 2),
                      "p99_mm_s": round(float(np.percentile(sp, 99)) * 1000, 2),
                      "max_mm_s": round(float(sp.max()) * 1000, 2), "max_at": worst[1]}
        dl = np.array([x[0] for x in land]) if land else np.zeros(1)
        R["land"] = {"steps": len(land), "max_abs_frames": round(float(np.abs(dl).max()), 3),
                     "mean_frames": round(float(dl.mean()), 3),
                     "within_1_frame": int((np.abs(dl) <= 1.0 + 1e-6).sum()),
                     "worst": [list(map(str, x)) for x in sorted(land, key=lambda x: -abs(x[0]))[:3]]}

    def summary(self):
        R = self.report
        out = {"frames": R["frames"], "people": R["people"], "solve_s": R.get("solve_s")}
        if R.get("skate"):
            out["feet_planted_speed"] = R["skate"]
            out["steps_on_beat"] = R["land"]
        pal = {}
        allp = []
        for k, rows in R.get("palms", {}).items():
            d = np.array([x[1] for x in rows])
            allp.append(d)
            pal[k] = {"frames": len(d), "median_mm": round(float(np.median(d)) * 1000, 1),
                      "max_mm": round(float(d.max()) * 1000, 1)}
        if allp:
            a = np.concatenate(allp)
            out["palms_connected"] = {"hand_frames": int(len(a)), "median_mm": round(float(np.median(a)) * 1000, 1),
                                      "p95_mm": round(float(np.percentile(a, 95)) * 1000, 1),
                                      "max_mm": round(float(a.max()) * 1000, 1),
                                      "design_mm": round(2 * self.cfg["body"]["palm_offset"] * 1000, 1),
                                      "per_link": pal}
        out["arms_past_reach"] = {k: len(v) for k, v in R.get("stretch", {}).items()}
        hd = R.get("hip_drop", {})
        if hd:
            w = max(hd.items(), key=lambda kv: kv[1][0])
            out["hips_drop_for_reach_max_m"] = [w[1][0], f"{w[0]} frame {w[1][1]}"]
            out["hips_drop_for_reach_by_person_m"] = {k: v[0] for k, v in hd.items()}
        out["wrists"] = {k: {"flex": round(v[0], 1), "ext": round(v[1], 1), "rad": round(v[2], 1),
                             "uln": round(v[3], 1), "over": v[4]} for k, v in R.get("wrist", {}).items()}
        out["contacts"] = R.get("contact", {})
        out["capsules"] = {k: v for k, v in sorted(R.get("capsule", {}).items(), key=lambda kv: -kv[1]["max"])}
        if R.get("clearance"):
            m = min(R["clearance"], key=lambda x: x[0])
            out["between_couples_min_torso_gap_m"] = [round(m[0], 3), m[1]]
        return out

    # tracks for cameras -------------------------------------------------------
    def main_track(self):
        """Per frame: the Follow's pelvis, her partner's (or her own when alone) and their midpoint."""
        P = self.plan
        F = P.main_follow
        out = []
        for f in self.frames:
            t = f / self.fps
            fp = P.tracks[F].pelvis(t)
            pn = P.partner_at(F, t)
            pp = P.tracks[pn].pelvis(t) if pn else fp
            out.append((f, float(fp[0]), float(fp[1]), float(pp[0]), float(pp[1])))
        return out


# ---------------------------------------------------------------- API

def add_dancers(span=(19, 24), lanes=None, into_current=True, checks=True, contacts=True):
    """Add the animated dancers for span (bar_a, bar_b) to the open scene (config/world.json's frame) without
    resetting it, or to a new empty scene when into_current is False. See the module docstring."""
    if not into_current:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    cfg = cfg_load()
    sc = bpy.context.scene
    if sc.render.fps != 30:
        print(f"DANCE warning: scene fps {sc.render.fps}; the dancers are keyed on song frames at 30 fps")
    fl = Floor(cfg, span, lanes)
    fl.solve(checks=checks, contacts=contacts)
    sc.frame_start = min(sc.frame_start, fl.frames[0]) if into_current and sc.frame_end > 1 else fl.frames[0]
    sc.frame_end = max(sc.frame_end, fl.frames[-1]) if into_current and sc.frame_end > 1 else fl.frames[-1]
    people = {name: {"collection": d.coll.name, "rig": d.rig.name, "role": d.role, "person": d.track.person,
                     "label": fl.label(name)} for name, d in fl.dancers.items()}
    return {"collection": fl.coll.name, "frames": (fl.frames[0], fl.frames[-1]), "fps": fl.fps,
            "span_s": (fl.t0, fl.t1), "people": people, "main_follow": fl.plan.main_follow,
            "main_track": fl.main_track(), "checks": fl.summary() if checks else None,
            "plan_log": fl.plan.log, "keypoints": fl.kp, "floor": fl}


# ---------------------------------------------------------------- CLI: stage, cameras, renders

def stage(world):
    """A plain floor at z = 0 (the dance floor's size), the lane marks along X, the instructor's spot, soft light."""
    sc = bpy.context.scene
    col = bpy.data.collections.new("stage")
    sc.collection.children.link(col)

    def mat(name, rgb, emit=0.0, rough=0.8):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = rough
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = emit
        return m

    def box(name, c, s, m):
        me = bpy.data.meshes.new(name)
        x, y, z = (v / 2 for v in s)
        V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        Fc = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(V, [], Fc)
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.location = c
        col.objects.link(o)
        return o

    H = world["hall"]
    df = H["dance_floor"]
    box("floor", ((df["x"][0] + df["x"][1]) / 2, (df["y"][0] + df["y"][1]) / 2, -0.01),
        (df["x"][1] - df["x"][0] + 6, df["y"][1] - df["y"][0] + 6, 0.02), mat("floor", (0.30, 0.22, 0.15), rough=0.6))
    CL = world["class_line"]
    hl = CL["slot_half_length"]
    lm = mat("lane", (0.9, 0.85, 0.6), emit=0.3)
    for y in CL["lane_y"]:
        box(f"lane_{y:+.1f}", (0, y, 0.001), (2 * hl, 0.03, 0.002), lm)
        for x in (-hl, hl):
            box(f"lane_end_{y:+.1f}_{x:+.1f}", (x, y, 0.001), (0.03, 0.3, 0.002), lm)
    I = CL["instructor"]
    box("instructor_spot", (I["x"], I["y"], 0.001), (0.5, 0.5, 0.002), mat("spot", (0.6, 0.2, 0.2), emit=0.2))
    w = sc.world or bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.06, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.data.angle = math.radians(20)
    sun.rotation_euler = (math.radians(35), math.radians(10), math.radians(-30))
    col.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.0
    fill.data.use_shadow = False
    fill.rotation_euler = (math.radians(-60), 0, math.radians(150))
    col.objects.link(fill)
    return col


def look_rot(loc, target):
    return (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def smooth_track(vals, fps, sec):
    """Centred moving average over sec seconds (edges held)."""
    v = np.array(vals, float)
    k = max(1, int(round(sec * fps)))
    if k < 2:
        return v
    pad = np.concatenate([np.repeat(v[:1], k, 0), v, np.repeat(v[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    if v.ndim == 1:
        return np.convolve(pad, ker, "valid")
    return np.stack([np.convolve(pad[:, j], ker, "valid") for j in range(v.shape[1])], 1)


def make_camera(name, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 200
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    return o


def cameras(fl, cfg, world):
    """side (tracking), overhead (tracking), line and wide (fixed). Returns {name: (object, hidden people)}."""
    C = cfg["cameras"]
    tr = fl.main_track()
    fr = [x[0] for x in tr]
    cx = smooth_track([(x[1] + x[3]) / 2 for x in tr], fl.fps, C["side"]["track_smooth_s"])
    cy = smooth_track([(x[2] + x[4]) / 2 for x in tr], fl.fps, C["side"]["track_smooth_s"])
    lanes = world["class_line"]["lane_y"]
    # the Follow's lane at the span's end; a rotation span frames her start and end lanes
    y_end = min(lanes, key=lambda y: abs(y - tr[-1][2]))
    y_start = min(lanes, key=lambda y: abs(y - tr[0][2]))
    y_main = min(y_end, y_start)
    S = C["side"]
    cam_y = y_main - S["dist"]
    side = make_camera("cam_side", S["lens"])
    aim_y = (y_end + y_start) / 2 if y_end != y_start else y_main
    mats = {k: [] for k in ("side", "overhead", "line", "wide")}
    for f, x in zip(fr, cx):
        side.location = (x, cam_y, S["z"])
        side.rotation_euler = look_rot(side.location, (x, aim_y, S["aim_z"]))
        side.keyframe_insert("location", frame=f)
        side.keyframe_insert("rotation_euler", frame=f)
        mats["side"].append(Matrix.LocRotScale(Vector(side.location), side.rotation_euler, None))
    hidden = []
    if S["clear_foreground"]:
        # anyone who comes between the camera and the main lane, near the camera's line of sight
        for name, d in fl.dancers.items():
            for i in range(0, len(fr), 5):
                p = d.track.pelvis(fr[i] / fl.fps)
                if cam_y - 0.5 < p[1] < y_main - 0.9 and abs(p[0] - cx[i]) < 2.5:
                    hidden.append(name)
                    break
    O = C["overhead"]
    ov = make_camera("cam_overhead", O["lens"])
    oy = smooth_track([(x[2] + x[4]) / 2 for x in tr], fl.fps, 2.0)
    for f, x, y in zip(fr, cx, oy):
        ov.location = (x, y, O["z"])
        ov.rotation_euler = (0, 0, 0)
        ov.keyframe_insert("location", frame=f)
        ov.keyframe_insert("rotation_euler", frame=f)
        mats["overhead"].append(Matrix.LocRotScale(Vector(ov.location), ov.rotation_euler, None))
    Lc = C["line"]
    line = make_camera("cam_line", Lc["lens"])
    I = world["class_line"]["instructor"]
    line.location = (0.0, (lanes[0] + I["y"]) / 2, Lc["z"])
    line.rotation_euler = (0, 0, math.radians(90))
    W = C["wide"]
    wide = make_camera("cam_wide", W["lens"])
    wide.location = W["loc"]
    wide.rotation_euler = look_rot(W["loc"], W["aim"])
    for k, o in (("line", line), ("wide", wide)):
        mats[k] = [Matrix.LocRotScale(Vector(o.location), o.rotation_euler, None)] * len(fr)
    return {"side": (side, hidden, mats["side"]), "overhead": (ov, [], mats["overhead"]),
            "line": (line, [], mats["line"]), "wide": (wide, [], mats["wide"])}


def render_settings(size, samples):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = False
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False


def set_hidden(fl, names):
    for name, d in fl.dancers.items():
        hide = name in names
        for o in d.coll.objects:
            o.hide_render = hide if o.type == "MESH" else o.hide_render
        d.coll.hide_render = hide


def render_cam(fl, cam, hidden, out, frames=None):
    sc = bpy.context.scene
    sc.camera = cam
    set_hidden(fl, hidden)
    out.mkdir(parents=True, exist_ok=True)
    fr = frames or fl.frames
    t0 = time.time()
    if frames is None:
        sc.frame_start, sc.frame_end = fr[0], fr[-1]
        sc.render.filepath = str(out) + "/"
        bpy.ops.render.render(animation=True)
    else:
        for f in fr:
            sc.frame_set(f)
            sc.render.filepath = str(out / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    set_hidden(fl, [])
    return time.time() - t0


def depth_setup(cfg):
    """Mist pass: near bright, far dark (1 - mist^0.6), as ../ever-present/blender/depth_guide.py draws it."""
    sc = bpy.context.scene
    R = cfg["render"]
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = R["depth_near"], R["depth_far"] - R["depth_near"], "LINEAR"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    tree = bpy.data.node_groups.new("depth", "CompositorNodeTree")
    sc.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")
    pw = tree.nodes.new("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 0.6
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    out = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(rl.outputs["Mist"], pw.inputs[0])
    tree.links.new(pw.outputs[0], inv.inputs[1])
    tree.links.new(inv.outputs[0], out.inputs[0])
    sc.render.image_settings.color_mode = "BW"
    sc.eevee.taa_render_samples = 4


def depth_clear():
    sc = bpy.context.scene
    sc.compositing_node_group = None
    sc.view_layers[0].use_pass_mist = False
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.color_mode = "RGB"


def camera_rows(cam, mats, frames, size):
    """Per frame: the camera's world matrix and lens/sensor, for projecting the joints (blender/dance_post.py)."""
    return {"matrix_world": np.array([np.array(m, np.float64) for m in mats]), "lens": cam.data.lens,
            "sensor_width": cam.data.sensor_width, "size": np.array(size), "frames": np.array(frames)}


def project(M, lens, sw, size, p):
    """A world point to pixels through a camera with world matrix M (sensor fit: width)."""
    q = M.inverted() @ Vector(p)
    if q.z > -1e-6:
        return (None, None)
    f = lens / sw * size[0]
    return (round(size[0] / 2 + f * q.x / -q.z, 1), round(size[1] / 2 - f * q.y / -q.z, 1))


def labels(fl, cams, cfg, out):
    """Per frame: bar.beat, the dancers' count, the main couple's pattern and count, and where the main couple's
    centre falls in each camera's preview frame (for the contact sheet's crops)."""
    g = fl.grid
    P = fl.plan
    F = P.main_follow
    pats = sorted(P.tracks[F].patterns)
    sz = cfg["render"]["preview_size"]
    rows = []
    for i, f in enumerate(fl.frames):
        t = f / fl.fps
        tb = g.beat_at(t + 0.5 / fl.fps)          # a frame shows a count if the count falls within it
        bi = int(math.floor(tb))
        frac = tb - bi
        lab = "walking" if P.partner_at(F, t) is None else ""
        for b0, name in pats:
            if b0 <= bi < b0 + 6:
                c = bi - b0 + 1
                amp = "&" if (c in (3, 5) and frac >= cfg["swing"]) else ""
                lab = f"{fl.label(F)} + {fl.label(P.partner_at(F, t) or F)}: {DS.NAMES[name]} {c}{amp}"
        if not lab or lab == "walking":
            pn = P.partner_at(F, t)
            lab = f"{fl.label(F)}: " + ("rotation walk" if pn is None else f"with {fl.label(pn)}, waiting")
        row = {"frame": f, "bar": int(g.bar[bi]) if bi < len(g.bar) else None,
               "beat": int(g.bib[bi]) if bi < len(g.bib) else None,
               "count8": int(g.count8[bi]) if bi < len(g.count8) else None, "main": lab}
        fp = P.tracks[F].pelvis(t)
        pn = P.partner_at(F, t)
        pp = P.tracks[pn].pelvis(t) if pn else fp
        c3 = Vector(((fp[0] + pp[0]) / 2, (fp[1] + pp[1]) / 2, 1.0))
        for k in ("side", "overhead"):
            cam = cams[k][0]
            row["px_" + k] = project(cams[k][2][i], cam.data.lens, cam.data.sensor_width, sz, c3)
        rows.append(row)
    (out / "labels.json").write_text(json.dumps({"frames": fl.frames, "rows": rows}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--span", default="chorus1")
    ap.add_argument("--what", default="solve,preview,guides,stills")
    ap.add_argument("--cams", default=None, help="preview cameras (default: per span)")
    ap.add_argument("--lanes", default=None)
    ap.add_argument("--out", default="renders/m3/dance")
    ap.add_argument("--no-contacts", action="store_true")
    ap.add_argument("--stills", default=None, help="frames for stills (comma list); default: the contact sheet's")
    a = ap.parse_args(argv)
    cfg = cfg_load()
    world = DS.load_json("config/world.json")
    span = cfg["spans"].get(a.span) or a.span.split(":")
    what = set(a.what.split(","))
    out = ROOT / a.out / a.span
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    stage(world)
    lanes = None if a.lanes is None else [int(x) for x in a.lanes.split(",")]
    T = {}
    t0 = time.time()
    info = add_dancers(span=tuple(span), lanes=lanes, into_current=True, checks=True, contacts=not a.no_contacts)
    T["solve_s"] = round(time.time() - t0, 1)
    fl = info["floor"]
    summ = info["checks"]
    (out / "checks.json").write_text(json.dumps(summ, indent=1, default=str))
    plan_txt = list(fl.plan.log)
    for c in fl.plan.couples:
        plan_txt.append(f"lane {c.lane}: " + "; ".join(f"from beat {b}: {' '.join(s)}" for b, s in c.seq))
    for name, d in fl.dancers.items():
        for tt, e in d.track.events:
            if fl.t0 - 1 <= tt <= fl.t1:
                plan_txt.append(f"{tt:7.2f} s  {name} ({fl.label(name)}): {e}")
    (out / "plan.txt").write_text("\n".join(plan_txt) + "\n")
    print("DANCE checks", json.dumps({k: v for k, v in summ.items() if k not in ("contacts", "capsules", "wrists")},
                                     default=str)[:3000], flush=True)
    cams = cameras(fl, cfg, world)
    np.savez_compressed(out / "joints.npz", frames=np.array(fl.frames),
                        names=np.array(list(fl.kp)), **{f"kp_{k}": v for k, v in fl.kp.items()},
                        labels=np.array([fl.label(n) for n in fl.kp]))
    (out / "cameras_hidden.json").write_text(json.dumps({k: v[1] for k, v in cams.items()}))
    T["labels_s"] = round(time.time() - t0 - T["solve_s"], 1)
    labels(fl, cams, cfg, out)
    for k, (cam, hid, mats) in cams.items():
        R = cfg["render"]
        np.savez(out / f"camera_{k}_guide.npz", **camera_rows(cam, mats, fl.frames, R["guide_size"]))
        np.savez(out / f"camera_{k}_preview.npz", **camera_rows(cam, mats, fl.frames, R["preview_size"]))
    if a.span.startswith("rotation"):
        prev_cams = ["side", "line"]
    elif a.span.startswith("chorus"):
        prev_cams = ["side", "overhead", "line", "wide"]
    else:
        prev_cams = ["side", "overhead"]
    if a.cams:
        prev_cams = a.cams.split(",")
    R = cfg["render"]
    if "preview" in what:
        render_settings(R["preview_size"], R["preview_samples"])
        for k in prev_cams:
            cam, hid, _ = cams[k]
            dt = render_cam(fl, cam, hid, out / "preview" / k)
            T[f"preview_{k}_s"] = round(dt, 1)
            print(f"DANCE preview {k}: {len(fl.frames)} frames in {dt:.1f} s", flush=True)
    if "stills" in what and a.stills:
        render_settings(R["preview_size"], 16)
        fr = [int(x) for x in a.stills.split(",")]
        for k in ("side", "overhead"):
            cam, hid, _ = cams[k]
            dt = render_cam(fl, cam, hid, out / "stills" / k, frames=fr)
            T[f"stills_{k}_s"] = round(dt, 1)
    if "guides" in what:
        render_settings(R["guide_size"], 4)
        depth_setup(cfg)
        cam, hid, _ = cams["side"]
        dt = render_cam(fl, cam, hid, out / "guides" / "depth")
        T["depth_s"] = round(dt, 1)
        depth_clear()
        print(f"DANCE depth: {len(fl.frames)} frames in {dt:.1f} s", flush=True)
    T["total_s"] = round(time.time() - t0, 1)
    (out / "timings.json").write_text(json.dumps(T, indent=1))
    print("DANCE done", json.dumps(T), flush=True)


if __name__ == "__main__":
    main()
