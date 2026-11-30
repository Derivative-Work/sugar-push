"""M5 stage 2: whisper cameras for the animatic to judge (decisions 119). Searches the five whisper shots (S4.7, S4.7b,
S6.9, S7.2, S11.8) at low elevations, with the depth rule dropped: his mouth outside her head's outline (13 cm with
hair), the kiss tests, the crew's 2 m, a dark-skinned dancer in the background at any size; and prefers his head beside
hers in profile with his mouth at a visible ear. Two candidates a shot go to scratch/m5_whisper_candidates/<shot>_<A|B>/
(camera.npz in the plan's format, hidden.json, info.json; the still is the stills script's). Reads the plan's script and
writes nothing to config/ or renders/m5/cameras/.

Usage: .venv/bin/python -I scripts/m5/whisper_candidates.py --search [--shots S4.7,...] [--procs 6]
       .venv/bin/python -I scripts/m5/whisper_candidates.py --write     (takes the picks in scratch/.../picks.json)
"""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import camera_plan as CP  # noqa: E402

M4 = CP.M4
ROOT = CP.ROOT
OUT = ROOT / "scratch" / "m5_whisper_candidates"
SIDS = ("S4.7", "S4.7b", "S6.9", "S7.2", "S11.8")
W, H = CP.TAKE
OUTLINE_R = 0.13
RADII = (90.0, 110.0, 135.0)          # her head radius in px at 1280 wide (decisions 119: at least about 90)
ELS = (2, 5, 8, 11, 14, 17, 20, 23, 25, 27, 29, 31, 33, 35)
DISTS = (2.6, 3.4, 4.2, 5.0, 5.8, 6.8, 8.0, 9.5, 11.5, 13.5)
CTX = {}


def ctx_of(sid):
    if sid not in CTX:
        c, _ = CP.whisper_setup(sid, dense=True)
        w = [k for k in range(len(c["samp"])) if c["in_words"][k]]
        c["words_k"] = w
        P, fol, lead = c["P"], c["fol"], c["lead"]
        c["hc_f"] = np.array([CP.head_c(k) for k in P[fol]])
        c["hc_l"] = np.array([CP.head_c(k) for k in P[lead]])
        L = P[lead]
        f = L[:, 0] - c["hc_l"]
        c["face_l"] = f / (np.linalg.norm(f, axis=1)[:, None] + 1e-9)
        f = P[fol][:, 0] - c["hc_f"]
        c["face_f"] = f / (np.linalg.norm(f, axis=1)[:, None] + 1e-9)
        # the aim: the middle of the two heads over the words
        c["aim"] = np.mean([0.5 * c["hc_f"][k] + 0.5 * c["hc_l"][k] for k in w], 0)
        CTX[sid] = c
    return CTX[sid]


def geometry(sid, loc, aim, rt):
    """Every words frame's tests for a static camera, without the raster."""
    c = ctx_of(sid)
    w = c["words_k"]
    n = len(w)
    M = M4.look_at(np.asarray(loc, float), np.asarray(aim, float))
    lens = round(rt * float(np.linalg.norm(np.array(loc) - np.array(aim))) * M4.SENSOR / (CP.HEAD_R_M * W), 1)
    f = lens / M4.SENSOR * W
    P, lead, fol = c["P"], c["lead"], c["fol"]
    pts = [c["mouth"][w], c["head_mid"][w], c["her_mouth"][w], c["ear"][w], c["hc_f"][w], c["hc_l"][w]]
    px, z = M4.project(np.vstack(pts), M, lens, CP.TAKE)
    px = px.reshape(6, n, 2)
    z = z.reshape(6, n)
    if (z < 0.5).any():
        return None
    r_out = OUTLINE_R * f / z[1]
    r_f, r_l = CP.HEAD_R_M * f / z[4], CP.HEAD_R_M * f / z[5]
    d = lambda i, j: np.linalg.norm(px[i] - px[j], axis=1)
    outline = d(0, 1) > r_out
    d_mm, d_me = d(0, 2) / r_f, d(0, 3) / r_f
    e = np.asarray(loc, float) - c["hc_l"][w]
    e /= np.linalg.norm(e, axis=1)[:, None]
    ang_l = np.degrees(np.arccos(np.clip((c["face_l"][w] * e).sum(1), -1, 1)))
    ef = np.asarray(loc, float) - c["hc_f"][w]
    ef /= np.linalg.norm(ef, axis=1)[:, None]
    ang_f = np.degrees(np.arccos(np.clip((c["face_f"][w] * ef).sum(1), -1, 1)))
    back = ang_l > CP.BEHIND_DEG
    overlap = d(4, 5) < 0.8 * (r_f + r_l)
    kiss = (d_mm < 0.9) | (d_me >= d_mm) | (back & overlap)
    # the ear: on the camera's side of her head
    ev = c["ear"][w] - c["head_mid"][w]
    ear_side = (ev * ef).sum(1) > -0.15 * np.linalg.norm(ev, axis=1)
    dx, dy = px[5][:, 0] - px[4][:, 0], px[5][:, 1] - px[4][:, 1]
    beside = np.abs(dy) <= 0.8 * np.abs(dx)
    profile = np.abs(ang_l - 90.0) <= 35.0
    face_f = ang_f < 100.0
    head_gap = np.hypot(dx, dy) - (r_f + r_l)          # their head discs apart (px): a gap between the heads
    inn = np.ones(n, bool)
    for i, r in ((4, r_f), (5, r_l)):
        inn &= (px[i][:, 0] - r >= 0.01 * W) & (px[i][:, 0] + r <= 0.99 * W) & (px[i][:, 1] - r >= 0.01 * H) & \
               (px[i][:, 1] + r <= 0.99 * H)
    at_ear = d_me <= 1.1
    q = 0.30 * at_ear + 0.20 * ear_side + 0.20 * profile + 0.15 * beside + 0.15 * face_f
    return {"lens": lens, "n": n, "outline_fail": int((~outline).sum()), "kiss": int(kiss.sum()), "at_ear": int(at_ear.sum()),
            "in": int(inn.sum()), "ear_side": int(ear_side.sum()), "profile": int(profile.sum()),
            "beside": int(beside.sum()), "face_f": int(face_f.sum()), "q": round(float(q.mean()), 3),
            "outline_min": round(float((d(0, 1) / r_out).min()), 3),
            "arr": {"outline": (d(0, 1) / r_out).round(3).tolist(), "outline_ok": outline.astype(int).tolist(), "kiss": kiss.astype(int).tolist(),
                    "ear": d_me.round(2).tolist(), "ang_l": ang_l.round(0).tolist(), "ang_f": ang_f.round(0).tolist(),
                    "gap": head_gap.round(0).tolist()}}


def full(sid, loc, aim, lens, info):
    """Crew space, rule 2 at any size, crossings, his face/mouth/eye seen, the ear seen (raster) over the sampled frames."""
    c = ctx_of(sid)
    P, samp, fol, lead, names = c["P"], c["samp"], c["fol"], c["lead"], c["names"]
    M = M4.look_at(np.asarray(loc, float), np.asarray(aim, float))
    mats = np.repeat(M[None], len(samp), 0)
    cls = [n for n in names if not CP.META[n]["crowd"]]
    hid = set(CP.hidden_people(mats, lens, {n: P[n] for n in cls}, cls, [fol, lead]))
    hid |= set(CP.WHISPER_HIDE.get(sid, []))
    cleared = set()
    if sid in CP.WHISPER_CLEAR_CROWD and loc[2] < 3.5:
        for n in names:
            if CP.META[n]["crowd"]:
                fp = P[n][:, [8, 10, 11, 13], :2]
                ok = np.isfinite(fp[:, 0, 0])
                if ok.any() and float(np.linalg.norm(fp[ok] - np.asarray(loc)[:2], axis=2).min()) < CP.CREW_M:
                    cleared |= {n, CP.META[n].get("partner")}
    cleared.discard(None)
    drawn = [n for n in names if n not in hid and n not in cleared]
    l3 = np.asarray(loc, float)
    crew, who = 99.0, None
    for k in range(len(samp)):
        for n in drawn:
            fp = P[n][k, [8, 10, 11, 13], :2]
            if np.isfinite(fp).all():
                d_ = np.linalg.norm(fp - l3[:2], axis=1) if l3[2] < 3.5 else np.linalg.norm(P[n][k, :18] - l3, axis=1)
                if float(d_.min()) < crew:
                    crew, who = float(d_.min()), n
    out = dict(info, loc=[round(float(v), 3) for v in loc], aim=[round(float(v), 3) for v in aim], lens=lens,
               crew=round(crew, 2), crew_who=who, hidden=sorted(hid), cleared=sorted(cleared))
    if crew < CP.CREW_M:
        return dict(out, hard=False)
    dark_bg, dark_any, cross, seen_eye, seen_mouth, seen_ear, face_ok = [], [], 0, 0, 0, 0, 0
    for k in range(len(samp)):
        here = [n for n in drawn if np.isfinite(P[n][k, 0, 0])]
        ibl = []
        rr = CP.raster({n: P[n][k] for n in here}, here, M, lens, ib_out=ibl)
        ib, zb = ibl[0]
        hf = CP.head_measure(P[fol][k], M, lens)
        bg = any_ = False
        for n in here:
            if CP.META[n]["dark"]:
                hm = CP.head_measure(P[n][k], M, lens)
                if CP.view_class(rr[n], hm) in ("head", "body"):
                    any_ = True
                    if n not in (fol, lead):
                        bg = True
        dark_bg.append(bg)
        dark_any.append(any_)
        for n in here:
            if n in (fol, lead):
                continue
            ho = CP.head_measure(P[n][k], M, lens)
            if 0.05 < ho["z"] < hf["z"] - 0.3 and -0.33 * ho["r"] <= ho["px"][0] <= W + 0.33 * ho["r"] and \
                    -0.33 * ho["r"] <= ho["px"][1] <= H + 0.33 * ho["r"]:
                cross += 1
                break
        if c["in_words"][k]:
            disc = math.pi * max(hf["r"], 0.1) ** 2
            face_ok += rr[fol]["head_vis_px"] >= 0.6 * disc and hf["face_deg"] < 100
            lid, fid = here.index(lead), here.index(fol)
            for i, ok_ in ((14, None), (15, None)):
                px, z = M4.project(P[lead][k][[i]], M, lens, CP.TAKE)
                x, y = px[0]
                if z[0] > 0 and 0 <= x < W and 0 <= y < H and ib[int(y // CP.RS), int(x // CP.RS)] == lid:
                    seen_eye += 0.5
            px, z = M4.project(np.vstack([c["mouth"][k], c["ear"][k]]), M, lens, CP.TAKE)
            x, y = px[0]
            if 0 <= x < W and 0 <= y < H and ib[int(y // CP.RS), int(x // CP.RS)] in (lid, -1):
                seen_mouth += 1
            x, y = px[1]
            if 0 <= x < W and 0 <= y < H and ib[int(y // CP.RS), int(x // CP.RS)] == fid and \
                    zb[int(y // CP.RS), int(x // CP.RS)] > z[1] - 0.12:
                seen_ear += 1
    nw = len(c["words_k"])
    bg_share = float(np.mean(dark_bg))
    any_share = float(np.mean(dark_any))
    keys_ok = dark_bg[0] and dark_bg[-1]
    out.update(dark_bg=round(bg_share, 2), dark_any=round(any_share, 2), dark_keys=bool(keys_ok), crossings=int(cross),
               eye_seen=round(seen_eye / nw, 2), mouth_seen=round(seen_mouth / nw, 2), ear_seen=round(seen_ear / nw, 2),
               face_seen=round(face_ok / nw, 2))
    rule2 = (bg_share >= 0.9 and keys_ok) or CP.SEQ["shots"][sid]["b"][0] >= CP.CLONE_FROM
    out["rule2_any_size"] = bool(rule2)
    out["hard"] = bool(rule2 and info["kiss"] == 0)
    out["look"] = round(out["mouth_seen"] * 0.3 + out["ear_seen"] * 0.25 + out["eye_seen"] * 0.15 + out["face_seen"] * 0.15 +
                        info["at_ear"] / info["n"] * 0.15, 3)
    return out


def geo_job(a):
    sid, el, th, d, rt = a
    c = ctx_of(sid)
    aim = c["aim"]
    e = math.radians(el)
    loc = np.array([aim[0] + d * math.cos(e) * math.cos(math.radians(th)), aim[1] + d * math.cos(e) * math.sin(math.radians(th)),
                    aim[2] + d * math.sin(e)])
    ix, iy = CP.WORLD["hall"]["interior_x"], CP.WORLD["hall"]["interior_y"]
    if not (ix[0] + 0.4 <= loc[0] <= ix[1] - 0.4 and iy[0] + 0.4 <= loc[1] <= iy[1] - 0.4 and 1.1 <= loc[2] <= 8.5):
        return None
    g = geometry(sid, loc, aim, rt)
    if g is None or g["in"] < g["n"]:
        return None
    return dict(sid=sid, el=el, th=th, d=d, rt=rt, loc=[round(float(v), 3) for v in loc],
                aim=[round(float(v), 3) for v in aim], **{k: v for k, v in g.items() if k != "arr"},
                support=CP.support_of(loc))


def full_job(a):
    sid, g = a
    r = full(sid, g["loc"], g["aim"], g["lens"], {k: g[k] for k in ("el", "th", "d", "rt", "outline_fail", "outline_min", "kiss", "at_ear",
                                                                  "n", "ear_side", "profile", "beside", "face_f", "q",
                                                                  "support")})
    r["sid"] = sid
    return r


def search(shots, procs):
    from multiprocessing import Pool
    OUT.mkdir(parents=True, exist_ok=True)
    allr = json.loads((OUT / "search.json").read_text()) if (OUT / "search.json").exists() else {}
    for sid in shots:
        t = time.time()
        jobs = [(sid, el, th, d, rt) for el in ELS for th in range(0, 360, 4) for d in DISTS for rt in RADII]
        with Pool(procs, initializer=CP.init_worker) as pool:
            geo = [g for g in pool.map(geo_job, jobs, chunksize=200) if g]
            # the best at each elevation band: fewest outline failures, no kiss, then the look; spread over supports
            pick = []
            for lo, hi in ((0, 13), (13, 19), (19, 25), (25, 31), (31, 36)):
                b = [g for g in geo if lo <= g["el"] < hi and g["kiss"] == 0]
                # a margin of the disc (1.02 radii) first, as a touch on the outline is as bad as a fail
                b.sort(key=lambda g: (g["outline_fail"], g["outline_min"] < 1.02, -g["q"], abs(g["d"] - 6)))
                pick += b[:40]
                b2 = [g for g in b if g["support"] in ("floor", "mezzanine")]
                pick += b2[:15]
                # the best looks among the cameras with at most three outline failures more than the band's fewest
                lim = (b[0]["outline_fail"] if b else 0) + 3
                pick += sorted([g for g in b if g["outline_fail"] <= lim], key=lambda g: -g["q"])[:40]
            seen, uniq = set(), []
            for g in pick:
                key = (g["sid"], tuple(g["loc"]), g["rt"])
                if key not in seen:
                    seen.add(key)
                    uniq.append(g)
            res = pool.map(full_job, [(sid, g) for g in uniq], chunksize=1)
        bands = {}
        for lo, hi in ((0, 13), (13, 19), (19, 25), (25, 31), (31, 36)):
            b = [g for g in geo if lo <= g["el"] < hi]
            bands[f"{lo}_{hi}"] = {"cameras": len(b), "fewest_outline_fails_no_kiss": min(
                (g["outline_fail"] for g in b if g["kiss"] == 0), default=None)}
        allr[sid] = {"n_geo": len(geo), "bands": bands, "evaluated": res, "seconds": round(time.time() - t)}
        (OUT / "search.json").write_text(json.dumps(allr, indent=1, default=str))
        hard = [r for r in res if r.get("hard")]
        print(sid, "cams in frame", len(geo), "| fewest outline fails (no kiss) by band", {k: v["fewest_outline_fails_no_kiss"] for k, v in bands.items()},
              "| evaluated", len(res), "hard", len(hard), f"{round(time.time() - t)} s", flush=True)
        for r in sorted(hard, key=lambda r: (r["outline_fail"], -r["look"]))[:3]:
            print("   ", {k: r[k] for k in ("el", "th", "d", "rt", "support", "loc", "lens", "outline_fail", "n", "look", "mouth_seen",
                                             "ear_seen", "eye_seen", "face_seen", "at_ear", "crew", "dark_bg", "crossings")}, flush=True)


RIG_SPAN = {"S4.7": "chorus1_tail", "S4.7b": "chorus1_tail", "S6.9": "chorus2", "S7.2": "verse3", "S11.8": "final"}


def rig_files(sid):
    """The joints this shot was searched on: renders/m3/dance/<span>/joints.npz on disk, and their sha256."""
    p = CP.RIG / RIG_SPAN[sid] / "joints.npz"
    h = lambda q: {"path": str(q.relative_to(ROOT)), "sha256": hashlib.sha256(q.read_bytes()).hexdigest(),
                   "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(q.stat().st_mtime))}
    c = CP.CROWD / RIG_SPAN[sid] / "joints.npz"
    return {"class": h(p), "crowd": h(c) if c.exists() else None}


def write_one(pick):
    """A pick's folder: camera.npz in the plan's format, hidden.json (its own hidden and cleared lists), info.json with
    the words frames' values, and the still's job (the caller renders it). Takes a pick {"name", "sid", "loc", "aim", "lens"}."""
    sid = pick["sid"]
    c = ctx_of(sid)
    loc = [float(v) for v in pick["loc"]]
    aim = [float(v) for v in pick["aim"]]
    lens = float(pick["lens"])
    R = CP.RIG_CACHE["R"]
    # the crowd cleared for the crew (C18, S4.7) for a floor camera, and S11.8's two clone couples (decisions 115 C42, 119)
    f = full(sid, loc, aim, lens, dict(pick.get("g", {}), kiss=pick.get("kiss", 0), at_ear=0, n=1, outline_fail=0))
    cleared = list(f["cleared"])
    spec = dict(kind="fixed", loc=loc, target=aim, lens=lens, move="static", framing="close", follow="face", hide="auto_class",
                hide_also=sorted(set(cleared) | set(CP.WHISPER_HIDE.get(sid, []))), subject=CP.SPECS[sid]["subject"],
                side="candidate")
    v = CP.compute(sid, R, spec=spec, write=False, step=2)
    name = pick["name"]
    d = OUT / f"{sid}_{name}"
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "camera.npz", frames=np.array(v["frames"]), matrix_world=v["mats"], lens=v["lens"], sensor_width=M4.SENSOR,
             size=np.array(CP.TAKE), rig_frames=np.array(v["rfs"]))
    hid = sorted(v["hidden"])
    cleared = sorted(set(cleared) | set(CP.WHISPER_HIDE.get(sid, [])))
    (d / "hidden.json").write_text(json.dumps({"hidden": hid, "cleared": cleared,
                                               "rule": M4.CFG["hidden_rule"] + " (scripts/m4_camera.py's rule; M5: any "
                                               "joint, the shot's subject)"}, indent=1))
    w = c["words_k"]
    g = geometry(sid, loc, aim, pick["rt"])
    a0 = CP.shot_window(sid)[0]
    rows = []
    for i, k in enumerate(w):
        fr = a0 + c["samp"][k]
        rows.append({"frame": fr, "beat": round(float(CP.G.beat_at(fr / CP.FPS)), 3), "outline": g["arr"]["outline"][i],
                     "outline_ok": bool(g["arr"]["outline_ok"][i]), "kiss": g["arr"]["kiss"][i],
                     "mouth_to_ear": g["arr"]["ear"][i], "his_face_deg": g["arr"]["ang_l"][i], "her_face_deg": g["arr"]["ang_f"][i],
                     "head_gap_px": g["arr"]["gap"][i]})
    C = v["checks"]
    info = {"sid": sid, "name": name, "loc": loc, "aim": aim, "lens_mm": v["lens"], "el": pick["el"], "th": pick["th"],
            "dist_m": pick["d"], "rt_px": pick["rt"], "support": CP.support_of(loc), "outline_fail": [r["frame"] for r in rows if not r["outline_ok"]],
            "kiss_frames": [r["frame"] for r in rows if r["kiss"]], "at_ear": sum(r["mouth_to_ear"] <= 1.1 for r in rows),
            "words_n": len(rows), "crew_m": C["5_crew"]["min_m"], "crew_who": C["5_crew"]["who"], "dark": C["2_dark"],
            "rule2_bg_share": f.get("dark_bg"), "rule2_any_share": f.get("dark_any"), "crossings": f.get("crossings"),
            "look": f.get("look"), "seen": {k: f.get(k) for k in ("eye_seen", "mouth_seen", "ear_seen", "face_seen")},
            "hidden": hid, "cleared": cleared, "rig": rig_files(sid), "rows": rows}
    (d / "info.json").write_text(json.dumps(info, indent=1, default=str))
    k = v["frames"].index(rows[len(rows) // 2]["frame"])
    people = {}
    for n in v["drawn"]:
        kp = v["P"][n][k]
        if np.isfinite(kp[0, 0]):
            mx = CP.mixed_any(n, v["bmid"])
            m = CP.META[n]
            cat = "follow" if n == "follow3" else "instructor" if n == "instructor" else \
                ("dark_mixed" if m["dark"] else "mixed") if mx else ("crowd_dark" if m["dark"] else "crowd") if m["crowd"] else \
                "dark" if m["dark"] else "light"
            people[n] = {"cat": cat, "role": m["role"], "kp": np.round(kp, 4).tolist()}
    job = {"shot": f"{sid}_{name}", "frame": v["frames"][k], "year": CP.SEQ["shots"][sid]["year"].replace("2019", "2025") if
           CP.SEQ["shots"][sid]["year"].startswith("2019") else CP.SEQ["shots"][sid]["year"],
           "matrix": np.round(v["mats"][k], 6).tolist(), "lens": v["lens"], "people": people, "stranger": None,
           "door_open": 0.0, "backroom_door": None, "out": str((d / "still.png").relative_to(ROOT))}
    print(f"{sid}_{name} el {pick['el']} {CP.support_of(loc)} loc {loc} lens {v['lens']} | outline fails {len(info['outline_fail'])} of "
          f"{len(rows)} {info['outline_fail'][:4]} kiss {len(info['kiss_frames'])} at ear {info['at_ear']} | crew {C['5_crew']['min_m']} "
          f"({C['5_crew']['who']}) | rule2 {C['2_dark'].get('share')} bg {f.get('dark_bg')} any {f.get('dark_any')} | hidden {len(hid)} cleared {len(cleared)} | "
          f"look {f.get('look')} {info['seen']}", flush=True)
    return job


def write(picks_file, procs):
    from multiprocessing import Pool
    picks = json.loads(Path(picks_file).read_text())
    with Pool(procs, initializer=CP.init_worker) as pool:
        jobs = pool.map(write_one, picks, chunksize=1)
    (OUT / "stills_job.json").write_text(json.dumps({"size": CP.STILL, "landmarks": CP.LANDMARKS, "shots": jobs}, default=str))
    print("wrote", len(jobs), "folders; stills job", OUT / "stills_job.json", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--search", action="store_true")
    ap.add_argument("--shots", default=",".join(SIDS))
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    CP.init_worker()
    if a.search:
        search(a.shots.split(","), a.procs)
    if a.write:
        write(OUT / "picks.json", a.procs)


if __name__ == "__main__":
    main()
