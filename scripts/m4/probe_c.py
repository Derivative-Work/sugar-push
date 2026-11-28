"""M4 packed floor, part C (decisions 54): stills at S1.2's turn key (crowd.probe_c.frame) on the restaged floor that
test two ways to a photographic packed crowd, as the cells
- A: Blender, wide_entrance (renders/m4/crowd/take_b4/final/<frame>.png)
- B: b_s50p's key there (assets/gen/m4/crowd_take/S1.2c_k24_s50p.png, FLUX's own output)
- C: tiled keys on wide_entrance (bodies at each of crowd.probe_c.tiles.bodies)
- D: Blender filmed as a real camera would (blender/m4_crowd_take.py --what probe), at 1x and 2x
- E: a one-pass key on D at b_s50p's settings
- F: tiled keys on D
Jobs:
- occlusion: the main couple's occlusion per camera, from the whole-person ID renders (ids vs the couple alone)
- people: each visible person's description for the tile prompts (the figure library's skin texture, hair and
  clothes meshes; colours from the flat-lit render), and the couples' roles -> probe_c/<camera>/people.json
- onepass --camera C: cell E (b_s50p's map, prompt and refs; seed m4_probe_c[0])
- tiles --camera C --bodies 0.75: cells C/F. The 2x Blender frame in overlapping tiles: small ones
  (crowd.probe_c.tiles.small: 704 px of the 2x frame, run at 1216 px, people 3.5 times the take's size) for the people
  that fit wholly in one, large ones (1408 px run at 1216) for the rest and the background. Each person is taken
  wholly from the one tile they're assigned to (their whole-person matte, a few pixels into the background past it,
  feathered), so seams run between people; the background is the large tiles feathered together. Each tile's prompt
  names its people (skin tone, hair, clothes) and its couples' roles. Composited at 2x, downscaled to 1x.
- grain: film grain on the camera-real cells' outputs (after generation; never a FLUX input)
- skin: the skin check on a still (crowd_take.py skincheck's measure on one frame) for every cell
- sheets: per camera, every cell's close crops (near, middle and far faces, two joined holds, the main couple, the
  clock and the arch, C0 and E04a) and the dark-skinned people's faces, Blender | cell
Every prompt, seed and map goes verbatim to log/prompts/m4_look.md (m4_look.take()).
Usage: .venv/bin/python -I scripts/m4/probe_c.py <job> [--camera NAME] [--bodies 0.75] [--dry-run]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import m4_camera as MC  # noqa: E402
import crowd_layout as CL  # noqa: E402
import crowd_take as CT  # noqa: E402
import probe_c_util as U  # noqa: E402

CFG = LK.CFG
CR = CFG["crowd"]
TK = CR["take"]
P = CR["probe_c"]
PD = ROOT / "renders" / "m4" / "crowd" / "probe_c"
TB = ROOT / "renders" / "m4" / "crowd" / "take_b4"
FR = P["frame"]
W1, H1 = CFG["size"]
SEED = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_c"][0]
GEN = LK.GEN / "probe_c"
MAIN = [f"class:{n}" for n in TK["couple"]]


# ---------------------------------------------------------------- the renders

def cameras():
    return ["wide_entrance"] + list(P["cameras"])


def cam_dict(name):
    return CL.BALL["cameras"][name] if name == "wide_entrance" else P["cameras"][name]


def final(name, s):
    if name == "wide_entrance" and s == 1:
        return TB / "final" / f"{FR:04d}.png"
    return PD / name / f"final_{s}x.png"


def ids(name, s, kind="ids"):
    return U.load(PD / name / f"{kind}_{s}x_{FR:04d}.png", PD / name / f"{kind}_{s}x_ids.json")


def rgb(path, size=None):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    if size and im.size != tuple(size):
        im = im.resize(tuple(size), Image.LANCZOS)
    return np.asarray(im)


def joints():
    J = np.load(TB / "joints.npz")
    names = [str(x) for x in J["names"]]
    k = [int(f) for f in J["frames"]].index(FR)
    return {n: J[f"kp_{i}"][k] for i, n in enumerate(names)}


def project(name, pts, s):
    C = cam_dict(name)
    return MC.project(np.asarray(pts, float), CL.cam_matrix(C), C["lens"], (W1 * s, H1 * s))


# ---------------------------------------------------------------- masks and maps

def groups(name, s):
    """The keys' map groups for a camera at scale s, from its whole-person ID render (decisions 47-51's groups:
    every dancer, the people round the floor, the hall's landmarks, the mixed-role couples, the main couple) and the
    joined hands from the exported skeletons."""
    import cv2
    I, M = ids(name, s)
    who = {int(i): c["who"] for i, c in M["codes"].items()}
    inv = {w: i for i, w in who.items()}
    fr = M["frames"][str(FR)]
    dancers = [i for i, w in who.items() if not w.startswith(("room:", "other:"))]
    around = [i for i, w in who.items() if w.startswith("room:")]
    main = [inv[w] for w in MAIN]
    L_ = json.loads((TB / "layout.json").read_text())
    mixed = []
    for cid, pat in L_["views"]["2015"]["patterns"].items():
        if pat == "MW":
            continue
        cc = [inv.get(f"{cid}:{r}") for r in ("lead", "follow")]
        cc = [c for c in cc if c is not None]
        if any(str(c) in fr and fr[str(c)][3] - fr[str(c)][1] >= TK["mask_min_px"] * s for c in cc):
            mixed += cc
    K = joints()
    hp = np.zeros(I.shape, np.uint8)
    C = cam_dict(name)
    f_px = C["lens"] / 36 * W1 * s
    for lk, fk in CT.couple_pairs(list(K)):
        for mid in CT.joined(K[lk], K[fk], TK["dmap"]["hands_join_m"]):
            px, z = project(name, [mid], s)
            if z[0] > 0.2:
                cv2.circle(hp, tuple(px[0].astype(int)), max(5, int(round(f_px * TK["dmap"]["hands_radius_m"] / z[0]))), 1, -1)
    return {"people": np.isin(I, dancers), "around": np.isin(I, around), "room": I == U.ROOM_CODE,
            "mixed": np.isin(I, mixed), "main": np.isin(I, main), "hands": hp > 0}, I, M


def dmap(name, s, V):
    """The keys' denoise map (crowd_take.py prep's rule: the lowest value wins where groups overlap, each group
    grown and feathered, the rest of the frame at V['rest'])."""
    from PIL import Image, ImageFilter
    G, _, _ = groups(name, s)
    out = np.full((H1 * s, W1 * s), V.get("rest", 1.0), np.float32)
    for g in ("people", "around", "room", "mixed", "main", "hands"):
        if g not in V:
            continue
        al = Image.fromarray((G[g] * 255).astype(np.uint8))
        al = al.filter(ImageFilter.MaxFilter(V["grow_px"] * s * 2 + 1)).filter(ImageFilter.GaussianBlur(V["feather_px"] * s))
        m = np.asarray(al, np.float32) / 255
        out = np.minimum(out, 1 - m * (1 - V[g]))
    return out


def save_map(arr, path):
    from PIL import Image
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((arr * 255 + 0.5).astype(np.uint8)).convert("RGB").save(path)
    return path


# ---------------------------------------------------------------- people

HAIR = {"short01": "short", "short02": "short", "short03": "short", "short04": "short", "long01": "long",
        "braid01": "braided", "bob01": "bobbed", "bob02": "bobbed", "afro01": "afro", "ponytail01": "tied-back"}


def colour_name(c):
    import colorsys
    r, g, b = (float(v) / 255 for v in c)
    h, s_, v = colorsys.rgb_to_hsv(r, g, b)
    h *= 360
    if v < 0.16:
        return "black"
    if s_ < 0.14:
        return "white" if v > 0.82 else "light grey" if v > 0.6 else "grey" if v > 0.35 else "dark grey"
    base = ("red" if h < 15 or h >= 345 else "orange" if h < 40 else "mustard" if h < 65 else "green" if h < 165 else
            "teal" if h < 195 else "blue" if h < 250 else "purple" if h < 290 else "pink")
    if base == "orange" and v < 0.55:
        base = "brown"
    if base == "red" and v < 0.45:
        base = "maroon"
    if v < 0.38 and base not in ("brown", "maroon"):
        return "dark " + base
    if s_ < 0.32 and v > 0.65:
        return "pale " + base
    return base


def job_people(a):
    """Each person visible in the camera's 2x whole-person render: who they are (age, sex and skin from the library
    skin texture), hair (the proxy's style, its colour from the flat-lit render), clothes (the upper and lower parts
    of their visible matte below the head, their colours), and the couples' roles -> <camera>/people.json."""
    for name in ([a.camera] if a.camera else cameras()):
        I, M = ids(name, 2)
        S_, _ = ids(name, 2, "skin")
        alb = rgb(PD / name / "albedo_2x.png")
        fr = M["frames"][str(FR)]
        L_ = json.loads((TB / "layout.json").read_text())
        pats = L_["views"]["2015"]["patterns"]
        out = {}
        yy, xx = np.mgrid[0:I.shape[0], 0:I.shape[1]]
        for code in [int(c) for c in np.unique(I) if c and c != U.ROOM_CODE]:
            c = M["codes"][str(code)]
            d = c.get("desc", {})
            tex = d.get("skin_tex", "")
            age = "young" if "young" in tex else "older" if "old_" in tex else "middle-aged"
            sex = "woman" if "female" in tex else "man"
            skin = "dark brown" if "darkskinned" in tex else "light"
            hair = next((HAIR[m] for m in d.get("meshes", []) if m in HAIR), None)
            m = I == code
            ys, xs = np.nonzero(m)
            box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            row = fr.get(str(code), [])
            sk = S_ == code
            hair_c = clo_t = clo_b = None
            if len(row) >= 7:
                hx, hy, hr = row[4:7]
                disc = (xx - hx) ** 2 + (yy - hy) ** 2 <= (1.1 * hr) ** 2
                hm = m & disc & ~sk & (yy < hy)
                if hm.sum() >= 8:
                    hair_c = colour_name(np.median(alb[hm], 0))
                body = m & ~disc & ~sk & (yy > hy + hr)
                if body.sum() >= 20:
                    yb = yy[body]
                    cut = np.percentile(yb, 45)
                    clo_t = colour_name(np.median(alb[body & (yy <= cut)], 0))
                    clo_b = colour_name(np.median(alb[body & (yy > cut)], 0))
            hc = None
            if hair_c:
                hc = ("dark" if hair_c in ("black", "dark grey") or hair_c.startswith("dark") else
                      "grey" if hair_c in ("grey", "light grey", "white") else
                      "blond" if "mustard" in hair_c or "yellow" in hair_c else
                      "red" if hair_c in ("red", "orange") else "brown")
            hcw = (hc + " ") if hc else ""
            hair_txt = {"short": f"short {hcw}hair", "long": f"long {hcw}hair", "bobbed": f"a {hcw}bob",
                        "afro": f"big curly {hcw}hair", "braided": f"{hcw}braids", "tied-back": f"{hcw}hair tied back",
                        None: "a shaved head" if sex == "man" else "close-cropped hair"}[hair]
            txt = f"{'an' if age == 'older' else 'a'} {age} {sex} with {skin} skin and {hair_txt}"
            skirt = any("female_elegantsuit" in m for m in d.get("meshes", []))
            if clo_t:
                txt += f", in a {clo_t} top and {'a ' + clo_b + ' skirt' if skirt else clo_b + ' trousers'}"
            out[str(code)] = {"who": c["who"], "box2x": box, "px": int(box[3] - box[1]), "age": age, "sex": sex,
                              "skin": skin, "skin_tex": tex, "hair": hair, "hair_colour": hair_c, "top": clo_t,
                              "bottom": clo_b, "text": txt}
        inv = {v["who"]: k for k, v in out.items()}
        couples = []
        names = [c["who"] for c in M["codes"].values()]
        for lk, fk in CT.couple_pairs(names):
            if lk in inv or fk in inv:
                cid = lk.split(":")[0]
                if cid == "class":
                    sx = [out[inv[k]]["sex"] if k in inv else "?" for k in (lk, fk)]
                    pat = "".join("W" if x == "woman" else "M" for x in sx)
                else:
                    pat = pats.get(cid, "MW")
                couples.append({"lead": lk, "follow": fk, "pattern": pat,
                                "codes": [inv.get(lk), inv.get(fk)]})
        (PD / name / "people.json").write_text(json.dumps({"people": out, "couples": couples}, indent=1))
        print(f"people {name}: {len(out)} people, {len(couples)} couples")


ROLE = {"MW": "a man leading a woman", "WM": "a woman leading a man", "MM": "two men, one leading the other",
        "WW": "two women, one leading the other"}


# ---------------------------------------------------------------- generation

def her_line():
    """The take's prompt's line naming her (images 1 and 2), for the tile she's in."""
    t = TK["flux_prompt"]
    i = t.find("Small and far off")
    j = t.find("{look}")
    return LK.fill(t[i:j].strip(), "2015", "lead2").replace("Small and far off near the middle of the floor, the", "The") if i >= 0 else ""


def job_onepass(a):
    """Cell E (or B's settings on any camera): FLUX.2 on the 1x frame with b_s50p's map, prompt and references."""
    name = a.camera
    V = {k: v for k, v in TK["dmap"].items() if not k.startswith("_")}
    dm = save_map(dmap(name, 1, V), PD / name / "dmap_onepass_1x.png")
    prompt = CT.flux_prompt()
    refs = LK.refs_for(a.dry_run)
    src = final(name, 1)
    out = GEN / f"{name}_onepass_s{SEED}.png"
    g = LK.flux_graph(prompt, SEED, W1, H1, refs=refs, init=LK.up(src, f"probe_c_{name}_1x.png", a.dry_run),
                      denoise=CFG["frames"]["denoise"], mask=LK.up(dm, f"probe_c_{name}_dmap1.png", a.dry_run),
                      prefix=f"m4/probe_c_{name}_onepass")
    LK.take("probe_c_onepass", g, out, {"seed": SEED, "prompt": prompt, "cell": "E" if name != "wide_entrance" else "B'",
                                         "camera": name, "frame": FR, "init": str(src.relative_to(ROOT)),
                                         "denoise": CFG["frames"]["denoise"], "denoise_map": str(dm.relative_to(ROOT)),
                                         "dmap_values": V, "refs": ["follow_ref", "follow_face"][:len(refs)]}, a.dry_run)


def tile_grid():
    T = P["tiles"]
    W2, H2 = 2 * W1, 2 * H1
    tiles = []
    for kind in ("small", "large"):
        t = T[kind]
        xs = np.linspace(0, W2 - t["size"], t["nx"]).round().astype(int)
        ys = np.linspace(0, H2 - t["size"], t["ny"]).round().astype(int)
        for y in ys:
            for x in xs:
                tiles.append({"kind": kind, "box": [int(x), int(y), int(x + t["size"]), int(y + t["size"])],
                              "run": t["run"]})
    return tiles


def assign(I, people, couples, tiles, margin):
    """Each person (or couple together, where they fit) to the small tile they fit wholly inside (margin px clear of
    its edges) nearest its middle, else to a large one; the main couple together."""
    H2, W2 = I.shape

    def fits(box, t):
        # the margin on the tile's inner edges only (a person cut by the frame's own edge still fits)
        x0, y0, x1, y1 = t["box"]
        return (box[0] - (margin if x0 > 0 else 0) >= x0 and box[1] - (margin if y0 > 0 else 0) >= y0 and
                box[2] + (margin if x1 < W2 else 0) <= x1 and box[3] + (margin if y1 < H2 else 0) <= y1)

    def best(box):
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        for kind in ("small", "large"):
            c = [i for i, t in enumerate(tiles) if t["kind"] == kind and fits(box, t)]
            if c:
                return min(c, key=lambda i: (cx - (tiles[i]["box"][0] + tiles[i]["box"][2]) / 2) ** 2 +
                           (cy - (tiles[i]["box"][1] + tiles[i]["box"][3]) / 2) ** 2)
        # wider than any tile allows: the large tile holding most of it (reported)
        return max([i for i, t in enumerate(tiles) if t["kind"] == "large"],
                   key=lambda i: max(0, min(box[2], tiles[i]["box"][2]) - max(box[0], tiles[i]["box"][0])))
    out, cut = {}, []
    units = []
    seen = set()
    for c in couples:
        codes = [x for x in c["codes"] if x is not None and x in people]
        if codes:
            units.append(codes)
            seen |= set(codes)
    units += [[p] for p in people if p not in seen]
    for u in units:
        bx = [min(people[p]["box2x"][0] for p in u), min(people[p]["box2x"][1] for p in u),
              max(people[p]["box2x"][2] for p in u), max(people[p]["box2x"][3] for p in u)]
        if len(u) > 1 and not any(fits(bx, t) for t in tiles):
            for p in u:                       # a couple too wide together: each partner on their own
                i = best(people[p]["box2x"])
                out[p] = i
                if not fits(people[p]["box2x"], tiles[i]):
                    cut.append(p)
            continue
        i = best(bx)
        for p in u:
            out[p] = i
        if not fits(bx, tiles[i]):
            cut += u
    return out, cut


def tile_prompt(t_people, P_, couples, has_her):
    T = P["tiles"]
    lines = []
    done = set()
    for c in couples:
        cs = [x for x in c["codes"] if x is not None and x in t_people]
        if not cs:
            continue
        who = [P_[x]["text"] for x in cs]
        if len(cs) == 2:
            lead = P_[c["codes"][0]]["text"] if c["codes"][0] in t_people else None
            fol = P_[c["codes"][1]]["text"] if c["codes"][1] in t_people else None
            lines.append(f"a couple dancing, {ROLE.get(c['pattern'], 'a couple')}: leading, {lead}; following, {fol}")
        else:
            lines.append(f"{who[0]}, dancing")
        done |= set(cs)
    for x in t_people:
        if x in done:
            continue
        w = P_[x]["who"]
        lines.append(P_[x]["text"] + (", at the edge of the floor" if w.startswith("room:") else ", dancing"))
    people = "; ".join(lines) if lines else "the hall, no one close"
    text = T["prompt"].replace("{people}", people).replace("{her}", (her_line() + " ") if has_her else "")
    return LK.fill(text, "2015", "lead2")


def job_tiles(a):
    """Cells C and F: the 2x frame restyled in tiles (see the module's doc)."""
    from PIL import Image, ImageFilter
    name = a.camera
    T = P["tiles"]
    b = a.bodies
    V = {k: v for k, v in TK["dmap"].items() if not k.startswith("_")}
    V.update({"people": b, "hands": b, "mixed": T["mixed"][str(b)], "rest": T["rest"]})
    dm = dmap(name, 2, V)
    den = a.denoise or CFG["frames"]["denoise"]
    tag = f"tiles_b{int(round(b * 100))}" + (f"_d{int(round(den * 100))}" if a.denoise else "")
    save_map(dm, PD / name / f"dmap_{tag}_2x.png")
    src = rgb(final(name, 2))
    I, M = ids(name, 2)
    PJ = json.loads((PD / name / "people.json").read_text())
    P_ = {int(k): v for k, v in PJ["people"].items()}
    couples = [{**c, "codes": [int(x) if x is not None else None for x in c["codes"]]} for c in PJ["couples"]]
    tiles = tile_grid()
    asg, cut = assign(I, P_, couples, tiles, T["margin_px"])
    inv = {v["who"]: k for k, v in P_.items()}
    her_tile = asg.get(inv.get(MAIN[0]))
    refs = LK.refs_for(a.dry_run)
    run_tiles = [i for i, t in enumerate(tiles) if t["kind"] == "large" or any(v == i for v in asg.values())]
    rows = []
    imgs = {}
    for i in run_tiles:
        t = tiles[i]
        x0, y0, x1, y1 = t["box"]
        R = t["run"]
        crop = Image.fromarray(src[y0:y1, x0:x1]).resize((R, R), Image.LANCZOS)
        mcrop = Image.fromarray((dm[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8)).resize((R, R), Image.BILINEAR).convert("RGB")
        tp = GEN / "tiles" / name / tag
        tp.mkdir(parents=True, exist_ok=True)
        cp, mp = tp / f"in_{i:02d}.png", tp / f"map_{i:02d}.png"
        crop.save(cp)
        mcrop.save(mp)
        mine = [p for p, ti in asg.items() if ti == i]
        prompt = tile_prompt(mine, P_, couples, i == her_tile)
        out = tp / f"tile_{i:02d}_s{SEED}.png"
        g = LK.flux_graph(prompt, SEED, R, R, refs=refs if i == her_tile else (),
                          init=LK.up(cp, f"probe_c_{name}_{tag}_in{i:02d}.png", a.dry_run),
                          denoise=den, mask=LK.up(mp, f"probe_c_{name}_{tag}_map{i:02d}.png", a.dry_run),
                          prefix=f"m4/probe_c_{name}_{tag}_{i:02d}")
        LK.take("probe_c_tile", g, out, {"seed": SEED, "prompt": prompt, "cell": ("C" if name == "wide_entrance" else "F") + ("*" if a.denoise else ""),
                                          "camera": name, "frame": FR, "bodies": b, "tile": i, "tile_box_2x": t["box"],
                                          "run_px": R, "init": str(final(name, 2).relative_to(ROOT)),
                                          "denoise": den, "denoise_map": str(mp.relative_to(ROOT)),
                                          "dmap_values": V, "people": [P_[p]["who"] for p in mine],
                                          "refs": (["follow_ref", "follow_face"][:len(refs)] if i == her_tile else [])},
                a.dry_run)
        rows.append({"tile": i, "kind": t["kind"], "box": t["box"], "people": [P_[p]["who"] for p in mine],
                     "her": i == her_tile})
        if not a.dry_run:
            imgs[i] = np.asarray(Image.open(out).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)
    if a.dry_run:
        print(json.dumps(rows, indent=1)[:3000])
        return
    # the background: the large tiles, feathered into each other across their overlaps
    H2, W2 = src.shape[:2]
    acc = np.zeros((H2, W2, 3), np.float32)
    wsum = np.zeros((H2, W2), np.float32)
    for i in run_tiles:
        if tiles[i]["kind"] != "large":
            continue
        x0, y0, x1, y1 = tiles[i]["box"]
        w = np.ones((y1 - y0, x1 - x0), np.float32)
        ramp = T["bg_feather_px"]
        for e in range(ramp):
            v = (e + 1) / (ramp + 1)
            if x0 > 0:
                w[:, e] = np.minimum(w[:, e], v)
            if x1 < W2:
                w[:, -1 - e] = np.minimum(w[:, -1 - e], v)
        acc[y0:y1, x0:x1] += imgs[i] * w[..., None]
        wsum[y0:y1, x0:x1] += w
    comp = acc / np.maximum(wsum, 1e-6)[..., None]
    # each person from their own tile: their matte, grown a few pixels into the background (never into someone
    # else), its outer edge feathered
    import cv2
    grow = T["person_grow_px"]
    for p, i in asg.items():
        x0, y0, x1, y1 = tiles[i]["box"]
        m = (I == p).astype(np.uint8)
        g_ = cv2.dilate(m, np.ones((2 * grow + 1,) * 2, np.uint8)) > 0
        g_ &= (I == 0) | (I == p)
        a_ = cv2.GaussianBlur(g_.astype(np.float32), (0, 0), T["person_feather_px"])
        a_ = np.maximum(a_, m.astype(np.float32))
        sub = np.zeros_like(comp)
        sub[y0:y1, x0:x1] = imgs[i]
        inside = np.zeros((H2, W2), bool)
        inside[y0:y1, x0:x1] = True
        a_ = a_ * inside
        comp = comp * (1 - a_[..., None]) + sub * a_[..., None]
    out2 = GEN / f"{name}_{tag}_s{SEED}_2x.png"
    out1 = GEN / f"{name}_{tag}_s{SEED}_1x.png"
    im2 = Image.fromarray(np.clip(comp + 0.5, 0, 255).astype(np.uint8))
    im2.save(out2)
    im2.resize((W1, H1), Image.LANCZOS).save(out1)
    rep = {"camera": name, "bodies": b, "tiles": rows, "people": len(asg), "cut_people": [P_[p]["who"] for p in cut],
           "small_tiles_run": sum(1 for i in run_tiles if tiles[i]["kind"] == "small"),
           "large_tiles_run": sum(1 for i in run_tiles if tiles[i]["kind"] == "large")}
    (PD / name / f"{tag}.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "tiles"}))


def job_grain(a):
    """Film grain on the camera-real cells (D, E, F), after generation: luminance-weighted, mostly monochrome,
    slightly clumped (blurred); crowd.probe_c.grain. -> <file>_grain.png beside each."""
    from PIL import Image
    import cv2
    G_ = P["grain"]
    rng = np.random.default_rng(SEED)
    files = []
    for name in P["cameras"]:
        files += [final(name, 1), final(name, 2)]
        files += sorted(GEN.glob(f"{name}_*_s{SEED}*.png"))
    for f in files:
        if "_grain" in f.name or not f.exists():
            continue
        im = np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255
        s = 2 if f.stem.endswith("_2x") or f.stem == "final_2x" else 1
        n = rng.normal(0, 1, im.shape[:2]).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), G_["clump_px"] * s)
        n /= n.std() + 1e-6
        c = rng.normal(0, 1, im.shape).astype(np.float32)
        c = cv2.GaussianBlur(c, (0, 0), G_["clump_px"] * s)
        c /= c.std() + 1e-6
        lum = im.mean(-1, keepdims=True)
        amp = G_["sigma"] * (1 + G_["shadow_boost"] * (1 - lum))
        out = im + amp * (n[..., None] * (1 - G_["chroma"]) + c * G_["chroma"])
        o = f.with_name(f.stem + "_grain.png")
        Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(o)
        print("grain ->", o.relative_to(ROOT))


# ---------------------------------------------------------------- the cells and their checks

def cells():
    """(cell, camera, label, 1x image, 2x image or None)."""
    G = LK.GEN
    out = [("A", "wide_entrance", "A Blender", final("wide_entrance", 1), final("wide_entrance", 2)),
           ("B", "wide_entrance", "B b_s50p key", G / "crowd_take" / "S1.2c_k24_s50p.png", None)]
    for b in P["tiles"]["bodies"]:
        t = f"tiles_b{int(round(b * 100))}"
        out.append((f"C{int(round(b * 100))}", "wide_entrance", f"C tiled {b}", GEN / f"wide_entrance_{t}_s{SEED}_1x.png",
                    GEN / f"wide_entrance_{t}_s{SEED}_2x.png"))
    for name in P["cameras"]:
        g = lambda p: p.with_name(p.stem + "_grain.png")
        out.append(("D", name, "D Blender camera-real", g(final(name, 1)), g(final(name, 2))))
        out.append(("E", name, "E one-pass", g(GEN / f"{name}_onepass_s{SEED}.png"), None))
        for b in P["tiles"]["bodies"]:
            t = f"tiles_b{int(round(b * 100))}"
            out.append((f"F{int(round(b * 100))}", name, f"F tiled {b}", g(GEN / f"{name}_{t}_s{SEED}_1x.png"),
                        g(GEN / f"{name}_{t}_s{SEED}_2x.png")))
        for f_ in sorted(GEN.glob(f"{name}_tiles_b*_d*_s{SEED}_1x.png")):        # diagnostics at another denoise
            t = f_.name.split(f"{name}_")[1].split(f"_s{SEED}")[0]
            b_, d_ = t.split("_")[1][1:], t.split("_")[2][1:]
            out.append((f"F{b_}d{d_}", name, f"F* tiled {int(b_) / 100} x {int(d_) / 100}", g(f_),
                        g(f_.with_name(f_.name.replace("_1x", "_2x")))))
    return [c for c in out if c[3].exists()]


def job_skin(a):
    """The skin check on each still against its own camera's Blender frame (decisions 50's measure on one sample:
    each face at least skincheck.min_face_px, its median L* as a ratio in stops and as an L* difference, less the
    frame's median; flagged past both bars). Uses the ungrained images. -> skin_<cell>_<camera>.json"""
    import cv2
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    res = {}
    for cell, name, label, p1, _ in cells():
        if cell in ("A",) or (cell == "D"):
            continue
        p1 = p1.with_name(p1.name.replace("_grain", ""))
        S_, M = ids(name, 1, "skin")
        fr = M["frames"][str(FR)]
        Lb = lab(rgb(final(name, 1)))
        Lt = lab(rgb(p1, (W1, H1)))
        ker = np.ones((3, 3), np.uint8)
        rows = []
        for code in np.unique(S_):
            row = fr.get(str(code))
            if code == 0 or row is None or len(row) < 7 or row[3] - row[1] < SK["min_px"]:
                continue
            m = cv2.erode((S_ == code).astype(np.uint8), ker) > 0
            hx, hy, hr = row[4:7]
            disc = np.zeros(S_.shape, np.uint8)
            cv2.circle(disc, (int(round(hx)), int(round(hy))), max(2, int(round(hr))), 1, -1)
            arm = np.zeros(S_.shape, np.uint8)
            for ex, ey, wx, wy, tx, ty, ar in fr.get(f"{code}_arms", []):
                for p0, p1_ in (((ex, ey), (wx, wy)), ((wx, wy), (tx, ty))):
                    cv2.line(arm, (int(p0[0]), int(p0[1])), (int(p1_[0]), int(p1_[1])), 1, max(2, int(round(2 * ar))))
            reg = m & (disc > 0) & (arm == 0)
            if reg.sum() < SK["min_face_px"]:
                continue
            lb, lt = float(np.median(Lb[reg][:, 0])), float(np.median(Lt[reg][:, 0]))
            rows.append({"who": M["codes"][str(code)]["who"], "code": int(code), "n": int(reg.sum()),
                         "px": round(row[3] - row[1]), "head": [hx, hy, hr], "L_b": round(lb, 1), "L_t": round(lt, 1),
                         "stops": float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"]))),
                         "dark": "darkskinned" in M["codes"][str(code)].get("desc", {}).get("skin_tex", "")})
        if rows:
            o_s = float(np.median([r["stops"] for r in rows]))
            o_l = float(np.median([r["L_t"] - r["L_b"] for r in rows]))
        for r in rows:
            r["rel"] = round(r["stops"] - o_s, 2)
            r["dL_rel"] = round(r["L_t"] - r["L_b"] - o_l, 1)
            r["stops"] = round(r["stops"], 2)
            r["flag"] = abs(r["rel"]) >= SK["median_stops"] and abs(r["dL_rel"]) >= SK["dL"]
        key = f"{cell}_{name}"
        res[key] = {"faces": len(rows), "flagged": [r["who"] for r in rows if r["flag"]],
                    "dark_faces": [r["who"] for r in rows if r["dark"]], "rows": rows}
        print(key, "faces", len(rows), "flagged", res[key]["flagged"])
    (PD / "skin.json").write_text(json.dumps(res, indent=1))


def job_sheets(a):
    """Per camera: one row per cell (Blender first), columns the close crops at 2x (near, middle, far faces, two
    joined holds, the main couple, the clock, the arch, C0, E04a); and a sheet of the dark-skinned faces (skin
    check's faces), Blender | each cell, with the skin check's numbers."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    SKR = json.loads((PD / "skin.json").read_text()) if (PD / "skin.json").exists() else {}
    K = joints()
    T_ = 200
    for name in cameras():
        cs = [c for c in cells() if c[1] == name]
        if not cs:
            continue
        S_, M = ids(name, 1, "skin")
        fr = M["frames"][str(FR)]
        I1, M1 = ids(name, 1)
        inv = {c["who"]: int(i) for i, c in M1["codes"].items()}
        # the faces the skin check could measure (a visible face of at least min_face_px), nearest to farthest
        faces = []
        meas = next((v["rows"] for k_, v in SKR.items() if k_.endswith("_" + name) and v.get("rows")), [])
        for r in meas:
            hx_, hy_, hr_ = r["head"]
            h_ = max(24, 2.6 * hr_)
            if r["who"] not in MAIN and h_ <= hx_ <= W1 - h_ and h_ <= hy_ <= H1 - h_:     # the whole crop in frame
                faces.append((hr_, r["code"], hx_, hy_))
        if not faces:
            for code in np.unique(S_):
                row = fr.get(str(code))
                if code and row and len(row) >= 7 and (S_ == code).sum() >= 15 and M["codes"][str(code)]["who"] not in MAIN:
                    faces.append((row[6], int(code), row[4], row[5]))
        faces.sort(reverse=True)
        crops = []
        if faces:
            pick = [faces[0], faces[len(faces) // 2], faces[min(len(faces) - 1, int(len(faces) * 0.8))]]
            for lab_, (r, code, x, y) in zip(("near face", "middle face", "far face"), pick):
                h = max(24, 2.6 * r)
                crops.append((f"{lab_} ({M['codes'][str(code)]['who']})", (x - h, y - h, x + h, y + h)))
        holds = []
        for lk, fk in CT.couple_pairs(list(K)):
            if lk in MAIN or fk in MAIN:
                continue
            for mid in CT.joined(K[lk], K[fk], TK["dmap"]["hands_join_m"]):
                px, z = project(name, [mid], 1)
                if z[0] > 0.5 and 0 <= px[0, 0] < W1 and 0 <= px[0, 1] < H1 and I1[int(px[0, 1]), int(px[0, 0])] in (inv.get(lk), inv.get(fk)):
                    holds.append((z[0], lk.split(":")[0], px[0]))
        holds.sort(key=lambda h: h[0])
        seen = set()
        for z, cid, p in holds:
            if cid in seen or len(seen) == 2:
                continue
            seen.add(cid)
            h = max(20, CR["probe_c"]["cameras"].get(name, {"lens": CL.BALL["cameras"]["wide_entrance"]["lens"]})["lens"] / 36 * W1 * 0.18 / z)
            crops.append((f"hold {cid}", (p[0] - h, p[1] - h, p[0] + h, p[1] + h)))
        for lab_, keys in (("main couple", MAIN), ("C0 (WM)", ["C0:lead", "C0:follow"]), ("E04a (MM)", ["E04a:lead", "E04a:follow"])):
            cc = [inv[k] for k in keys if k in inv and (I1 == inv[k]).any()]
            if not cc:
                continue
            ys, xs = np.nonzero(np.isin(I1, cc))
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
            s_ = max(x1 - x0, y1 - y0) / 2 + 8
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            crops.append((lab_, (cx - s_, cy - s_, cx + s_, cy + s_)))
        for lab_, pt, h in (("clock", (-9.82, 0.0, 7.0), 0.9), ("arch", (0.0, 16.0, 5.6), 3.2)):
            px, z = project(name, [pt], 1)
            if z[0] > 0:
                r = CR["probe_c"]["cameras"].get(name, {"lens": CL.BALL["cameras"]["wide_entrance"]["lens"]})["lens"] / 36 * W1 * h / z[0]
                crops.append((lab_, (px[0, 0] - r, px[0, 1] - r, px[0, 0] + r, px[0, 1] + r)))
        sheet = Image.new("RGB", (200 + len(crops) * T_, 20 + len(cs) * (T_ + 16)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for j, (lab_, _) in enumerate(crops):
            d.text((200 + j * T_ + 2, 3), lab_[:34], fill=(255, 225, 120), font=font)
        for r_, (cell, _, label, p1, p2) in enumerate(cs):
            y = 20 + r_ * (T_ + 16)
            # the thumbnail as delivered (grain on the camera-real cells); the crops without grain (magnified, it
            # would swamp the faces)
            sheet.paste(Image.open(p1).convert("RGB").resize((196, 108), Image.LANCZOS), (2, y + 14))
            q1 = p1.with_name(p1.name.replace("_grain", ""))
            q2 = p2.with_name(p2.name.replace("_grain", "")) if p2 is not None else None
            im1 = Image.open(q1).convert("RGB").resize((W1, H1), Image.LANCZOS)
            im2 = Image.open(q2).convert("RGB") if q2 is not None and q2.exists() else im1.resize((2 * W1, 2 * H1), Image.LANCZOS)
            sk = SKR.get(f"{cell}_{name}")
            d.text((2, y), label + (f"  skin: {len(sk['flagged'])} flagged" if sk else ""), fill=(220, 220, 220), font=font)
            for j, (_, bx) in enumerate(crops):
                b2 = tuple(int(round(v * 2)) for v in bx)
                pad = Image.new("RGB", (b2[2] - b2[0], b2[3] - b2[1]))
                pad.paste(im2.crop(b2), (0, 0))
                sheet.paste(pad.resize((T_ - 4, T_ - 4), Image.LANCZOS), (200 + j * T_, y + 14))
        p = PD / f"sheet_{name}.jpg"
        sheet.save(p, quality=90)
        print("->", p.relative_to(ROOT))
        # the dark-skinned faces
        dark = [(r_[0], c_) for r_ in [] for c_ in []]
        darks = sorted({w for c in cs for w in (SKR.get(f"{c[0]}_{name}", {}) or {}).get("dark_faces", [])})
        if not darks:
            continue
        rowsd = {(c[0]): {r["who"]: r for r in SKR.get(f"{c[0]}_{name}", {}).get("rows", [])} for c in cs}
        TT = 110
        sh = Image.new("RGB", (160 + len(cs) * TT, 16 + len(darks) * (TT + 4)), (12, 12, 12))
        d = ImageDraw.Draw(sh)
        for j, c in enumerate(cs):
            d.text((160 + j * TT + 2, 2), c[2][:18], fill=(255, 225, 120), font=font)
        ims = {c[0]: Image.open(c[3].with_name(c[3].name.replace("_grain", ""))).convert("RGB").resize((W1, H1), Image.LANCZOS)
               for c in cs}
        for i, w in enumerate(darks):
            code = inv.get(w)
            row = fr.get(str(code)) if code else None
            if not row or len(row) < 7:
                continue
            hx, hy, hr = row[4:7]
            h = max(14, 2.4 * hr)
            bx = tuple(int(round(v)) for v in (hx - h, hy - h, hx + h, hy + h))
            y = 16 + i * (TT + 4)
            d.text((2, y + 2), w[:22], fill=(220, 220, 220), font=font)
            for j, c in enumerate(cs):
                sh.paste(ims[c[0]].crop(bx).resize((TT - 2, TT - 2), Image.LANCZOS), (160 + j * TT, y))
                r = rowsd.get(c[0], {}).get(w)
                if r:
                    d.text((160 + j * TT + 2, y + TT - 16), f"{r['rel']:+.2f} {r['dL_rel']:+.0f}{' !' if r['flag'] else ''}",
                           fill=(255, 80, 80) if r["flag"] else (255, 255, 0), font=font)
        p = PD / f"dark_faces_{name}.jpg"
        sh.save(p, quality=90)
        print("->", p.relative_to(ROOT))


def job_occlusion(a):
    out = {}
    for name in cameras():
        I, M = ids(name, 1)
        Im, Mm = ids(name, 1, "main")
        inv = {c["who"]: int(i) for i, c in M["codes"].items()}
        vis = sum(int((I == inv[w]).sum()) for w in MAIN)
        alone = sum(int((Im == inv[w]).sum()) for w in MAIN)
        out[name] = {"main_visible_px": vis, "main_alone_px": alone, "occlusion": round(1 - vis / max(1, alone), 3),
                     "people_visible": len(set(np.unique(I).tolist()) - {0, U.ROOM_CODE})}
        print(name, out[name])
    (PD / "occlusion.json").write_text(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["occlusion", "people", "onepass", "tiles", "grain", "skin", "sheets"])
    ap.add_argument("--camera", default="")
    ap.add_argument("--bodies", type=float, default=0.75)
    ap.add_argument("--denoise", type=float, default=0.0, help="tiles: the keys' denoise (default frames.denoise); a diagnostic")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    GEN.mkdir(parents=True, exist_ok=True)
    {"occlusion": job_occlusion, "people": job_people, "onepass": job_onepass, "tiles": job_tiles, "grain": job_grain,
     "skin": job_skin, "sheets": job_sheets}[a.job](a)


if __name__ == "__main__":
    main()
