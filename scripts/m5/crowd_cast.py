"""M5 crowd recast (decisions 86, proposal 175): the figure that dresses each solved crowd dancer.

The solved crowd (renders/m5/crowd_solved/people.json, 114 dancers on part A2's slots) keeps every dancer's role, sex
(the woman flag) and solve body; only the dressing figure changes. The aim: about a third young (the young textures, 28-36
years), a third middle-aged and a third older, about half dark-skinned, the ages spread across skin tones and sexes, East
Asian and mixed looks in, every person plainly an adult.

- The pool: part A2's (scripts/m4/crowd_layout.pool_figs) less config/m5_cast.json exclude_from_crowd, plus the new people of
  config/m5_crowd_cast.json (blender/m5_crowd_people.py, sizes in renders/m5/crowd_cast/people/sizes.json).
- The fit: crowd_layout.fit (A2's): "lbs" (the transfer onto the solve rig) for a same-sex skeleton with every measure within
  roles.lbs_tol (5%), else "retarget" (the person's own skeleton, scaled uniformly to the dancer's height: A2's
  target_height, so every dancer keeps A2's height). Within A2's tolerance: the scale inside A2's range (0.815-1.10) and the
  limbs (thigh, shin, upper arm, forearm, the spine's three bones together, shoulders, hips; scaled) no further off than
  max(LIMB_TOL, A2's own limb deviation for that dancer). The worst bone ratio over crowd_layout's SIZE_KEYS is reported too
  (it carries the men's and women's skeleton templates' spine split on a cross-sex retarget, as A2's did).
- The casting: a target count per sex x skin x age band (TARGET); dancers in a seeded order (config/seeds.json
  m5_crowd_cast), each given the fitting figure of the cell furthest under its target, then the fewest uses, then the best
  fit, repeats at least rules.repeat_apart_m apart on the floor, never the partner's figure; then swaps between same-sex
  dancers of the same cell that space repeats further on the floor and in A2's repeat cameras (crowd.repeat_cams).
Writes config/m5_crowd_cast.json (dancers, counts, fits; new_people kept) and renders/m5/crowd_cast/cast_report.json.
- --amend 74:1,75:2 (decisions 89, K1): after the casting, the late people (rules.amend_only, left out of the draw so
  the accepted cast draws the same) onto that many dancers each, of their own sex, skin and band, the 2025 four untouched.
Usage: .venv/bin/python -I scripts/m5/crowd_cast.py [--amend 74:1,75:2]
"""
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import crowd_layout as CL  # noqa: E402

CC_PATH = ROOT / "config" / "m5_crowd_cast.json"
CC = json.loads(CC_PATH.read_text())
# the social crowd only (round 30 adds the clone floor's dancers to the same file: clone_*, dressed as the donors)
PEOPLE = {k: v for k, v in json.loads((ROOT / "renders" / "m5" / "crowd_solved" / "people.json").read_text()).items()
          if v.get("crowd") and not v.get("clone")}
LAYOUT = json.loads((ROOT / "renders" / "m4" / "crowd" / "take_f" / "layout.json").read_text())
SKINS = json.loads((ROOT / "config" / "m5_figure_skins.json").read_text())["figures"]
LIBSPEC = json.loads((ROOT / "renders" / "m5" / "cast" / "people" / "library_specs.json").read_text())
M5CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
SEED = json.loads((ROOT / "config" / "seeds.json").read_text())["m5_crowd_cast"]
CRIG = json.loads((ROOT / "config" / "crowd_rig.json").read_text())
OUT = ROOT / "renders" / "m5" / "crowd_cast"
LIMBS = ["LeftUpLeg", "LeftLeg", "LeftArm", "LeftForeArm", "shoulders", "hips"]
LIMB_TOL = 0.10
SCALE_RANGE = (0.815, 1.10)
# the target counts, sex -> (skin, band) -> dancers: a third of each band, about half dark, spread across skin tones
TARGET = {"F": {("dark", "young"): 9, ("light", "young"): 10, ("dark", "middleage"): 10, ("light", "middleage"): 9,
                ("dark", "old"): 9, ("light", "old"): 9},
          "M": {("dark", "young"): 10, ("light", "young"): 10, ("dark", "middleage"): 9, ("light", "middleage"): 10,
                ("dark", "old"): 10, ("light", "old"): 9}}

# the two groups' own targets (sex -> (skin, band) -> dancers): the mixed-role dancers (6 women leading, 7 men following)
# spread over every skin and band; the 2025 four couples (8 dancers: 4 women, 4 men) mixed in age and skin
GROUP_TARGET = {"mixed": {"F": {("dark", "young"): 1, ("light", "young"): 1, ("dark", "middleage"): 1,
                                ("light", "middleage"): 1, ("dark", "old"): 1, ("light", "old"): 1},
                          "M": {("dark", "young"): 1, ("light", "young"): 2, ("dark", "middleage"): 1,
                                ("light", "middleage"): 1, ("dark", "old"): 1, ("light", "old"): 1}},
                # the 2025 four couples: 5 women (two of them leading) and 3 men, half dark, every band
                "keep": {"F": {("dark", "young"): 1, ("light", "young"): 1, ("dark", "middleage"): 1,
                               ("light", "middleage"): 1, ("dark", "old"): 1},
                         "M": {("light", "young"): 1, ("dark", "middleage"): 1, ("light", "old"): 1}}}


def rng(name):
    return np.random.default_rng(int(hashlib.sha256(f"{SEED}:{name}".encode()).hexdigest()[:8], 16))


def years(age_macro):
    return round(25 + (age_macro - 0.5) * 130) if age_macro >= 0.5 else None


def figure_table():
    """Every figure's sizes, sex, skin, band, race and years: the library's (0-53) and the new people's."""
    S = {int(k): v for k, v in json.loads((ROOT / "renders/m4/crowd/figure_sizes.json").read_text()).items()}
    for k, v in json.loads((ROOT / "renders/m5/cast/people/sizes.json").read_text()).items():
        S[int(k)] = v
    newp = {int(k): v for k, v in CC["new_people"].items() if not k.startswith("_")}
    ns = OUT / "people" / "sizes.json"
    if ns.exists():
        for k, v in json.loads(ns.read_text()).items():
            S[int(k)] = v
    info = {}
    for f in S:
        if f in newp:
            v = newp[f]
            tex = {"african": "darkskinned"}.get(v["skin"].split("_")[1], "lightskinned")
            # (the band as cast: 74 and 75 are young by years on the middle-aged texture, decisions 89 K1)
            info[f] = {"skin": "dark" if tex == "darkskinned" else "light", "band": v.get("band", v["skin"].split("_")[0]),
                       "race": v["race"], "race_mix": v["race_mix"], "years": v["years"], "new": True,
                       "clothes": v["clothes"], "hair": v["hair"]}
        elif str(f) in SKINS:
            sp = LIBSPEC.get(f"fig_{f:02d}_stand", {})
            tex = SKINS[str(f)]["skin_tex"]
            info[f] = {"skin": SKINS[str(f)]["skin"], "band": tex.split("_")[0], "race": sp.get("race"),
                       "years": years(sp["age"]) if sp else None, "new": False, "clothes": sp.get("clothes"),
                       "hair": sp.get("hair")}
    for f in info:
        T = S[f]
        T.setdefault("torso3", T["Spine"] + T["Spine1"] + T["Spine2"])
    return S, info


def fit(fig, rig_fig, S):
    """crowd_layout.fit (A2's), with the limbs' deviation (scaled for a retarget) and the spine's three bones together."""
    f = CL.fit(fig, rig_fig, S)
    a, b = S[fig], S[rig_fig]
    sc = f["scale"]
    eff = {k: a[k] * sc / b[k] for k in CL.SIZE_KEYS}
    eff["torso3"] = a["torso3"] * sc / b["torso3"]
    limbs = {k: eff[k] for k in LIMBS + ["torso3"]}
    f["limb_dev"] = round(max(abs(v - 1) for v in limbs.values()), 4)
    f["limb_worst"] = max(limbs, key=lambda k: abs(limbs[k] - 1))
    allk = {k: eff[k] for k in CL.SIZE_KEYS}
    f["worst_bone"] = max(allk, key=lambda k: abs(allk[k] - 1))
    f["worst_bone_ratio"] = round(allk[f["worst_bone"]], 4)
    return f


def pool():
    excl = set(M5CAST["exclude_from_crowd"]) | set(CC["rules"].get("exclude_eye_check", []))
    lib = [p for p in CL.pool_figs() if p not in excl]
    new = sorted(int(k) for k in CC["new_people"] if not k.startswith("_"))
    return lib, new


def main(amend=None):
    S, INFO = figure_table()
    lib, new = pool()
    missing = [f for f in new if f not in S]
    if missing:
        raise SystemExit(f"new people not measured yet: {missing} (run blender/m5_crowd_people.py first)")
    P = lib + new
    # people added after the cast was taken (decisions 89, K1) go in only by --amend, so the accepted cast draws the same
    late = {int(f) for f in CC["rules"].get("amend_only", [])}
    slot = {c["id"]: c for c in LAYOUT["couples"]}
    names = sorted(PEOPLE)
    sexof = {n: "F" if PEOPLE[n]["woman"] else "M" for n in names}
    # A2's own fit for each dancer (the tolerance's floor)
    a2 = {n: fit(PEOPLE[n]["fig"], PEOPLE[n]["solve_fig"], S) for n in names}
    cands = {}
    for n in names:
        rf = PEOPLE[n]["solve_fig"]
        cl = []
        for f in P:
            if CL.sex(f) != sexof[n]:
                continue
            ft = fit(f, rf, S)
            if not (SCALE_RANGE[0] <= ft["scale"] <= SCALE_RANGE[1]):
                continue
            if ft["limb_dev"] > max(LIMB_TOL, a2[n]["limb_dev"]) + 1e-9:
                continue
            cl.append((f, ft))
        cands[n] = dict(cl)
    pos = {n: np.array([slot[PEOPLE[n]["slot"]]["cx"], slot[PEOPLE[n]["slot"]]["cy"]]) for n in names}
    scr = CL.screen_xy([(pos[n][0], pos[n][1], 1.3) for n in names])
    idx = {n: i for i, n in enumerate(names)}
    W = CL.CR["size"][0]
    apart_m = CC["rules"]["repeat_apart_m"]
    max_uses = CC["rules"]["max_uses"]
    uses = {f: [] for f in P}
    need = {s: dict(t) for s, t in TARGET.items()}
    cast = {}
    r = rng("order")
    # the most constrained dancers first (fewest candidates), the rest in a seeded order
    # two groups first, with targets of their own so neither maps to one look: the mixed-role dancers (women leading, men
    # following: decisions 44) and the 2025 floor's four couples (config/crowd_rig.json keep_2025: seen together from S5.8
    # to S6.9, so no figure twice among them)
    mixed = {n for n in names if (PEOPLE[n]["role"] == "lead") != (sexof[n] == "M")}
    keep = {n for n in names if PEOPLE[n]["slot"] in CRIG["keep_2025"]}
    gneed = {"mixed": {s: dict(t) for s, t in GROUP_TARGET["mixed"].items()},
             "keep": {s: dict(t) for s, t in GROUP_TARGET["keep"].items()}}
    groups_of = lambda n: [g for g, m in (("keep", keep), ("mixed", mixed)) if n in m]     # noqa: E731
    group_of = lambda n: (groups_of(n) or [None])[0]                                        # noqa: E731
    # the 2025 four first (the smallest group, seen together), then the rest of the mixed-role dancers
    order = sorted(names, key=lambda n: (0 if n in keep else 1 if n in mixed else 2,
                                         len([f for f in cands[n] if f not in late]), r.random()))

    def floor_ok(f, n):
        return all(np.linalg.norm(pos[n] - pos[m]) >= apart_m for m in uses[f])

    for n in order:
        sx = sexof[n]
        partner = PEOPLE[n]["partner"]
        options = []
        for f, ft in cands[n].items():
            if f in late or len(uses[f]) >= max_uses[sx] or cast.get(partner) == f:
                continue
            cell = (INFO[f]["skin"], INFO[f]["band"])
            deficit = need[sx].get(cell, 0)
            for g in groups_of(n):
                deficit += 2 * gneed[g][sx].get(cell, 0)
                if n in keep and any(cast.get(m) == f for m in keep):
                    continue
            options.append((-deficit + 3 * (not floor_ok(f, n)) + 0.3 * len(uses[f]) + 2 * ft["limb_dev"]
                            + (0 if ft["method"] == "lbs" else 0.04), f))
        if not options:
            raise SystemExit(f"no figure for {n}")
        options.sort()
        f = options[0][-1]
        cast[n] = f
        uses[f].append(n)
        need[sx][(INFO[f]["skin"], INFO[f]["band"])] -= 1
        for g in groups_of(n):
            gneed[g][sx][(INFO[f]["skin"], INFO[f]["band"])] = gneed[g][sx].get((INFO[f]["skin"], INFO[f]["band"]), 0) - 1

    # the repeat penalty between two dancers' places (if dressed alike): floor gaps under apart_m, screen gaps under 15%
    # of the width in each repeat camera where both are in it
    N = len(names)
    PP = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            d = float(np.linalg.norm(pos[names[i]] - pos[names[j]]))
            v = max(0.0, apart_m - d) / apart_m * 3
            for cname, (px, inside) in scr.items():
                if inside[i] and inside[j]:
                    v += max(0.0, 0.15 * W - float(np.linalg.norm(px[i] - px[j]))) / (0.15 * W)
            PP[i, j] = v
    wearers = {f: {idx[n] for n in names if cast[n] == f} for f in P}

    def cost(n, f):
        i = idx[n]
        c = sum(PP[i, j] for j in wearers[f] if j != i) + 2.0 * cands[n][f]["limb_dev"] + \
            (0 if cands[n][f]["method"] == "lbs" else 0.04)
        if cast.get(PEOPLE[n]["partner"]) == f:
            c += 100.0
        return c

    rs = rng("swaps")
    for it in range(40000):
        a, b = names[int(rs.integers(len(names)))], names[int(rs.integers(len(names)))]
        fa, fb = cast[a], cast[b]
        if a == b or fa == fb or sexof[a] != sexof[b]:
            continue                                    # (a swap keeps every figure's uses, so the counts stay)
        if fb not in cands[a] or fa not in cands[b]:
            continue
        if (group_of(a) or group_of(b)) and (INFO[fa]["skin"], INFO[fa]["band"]) != (INFO[fb]["skin"], INFO[fb]["band"]):
            continue                                    # (the two groups' own mix stays)
        if (a in keep) != (b in keep) and any(cast[m] == (fb if a in keep else fa) for m in keep):
            continue                                    # (no figure twice among the 2025 four)
        before = cost(a, fa) + cost(b, fb)
        cast[a], cast[b] = fb, fa
        wearers[fa].discard(idx[a]); wearers[fb].discard(idx[b]); wearers[fb].add(idx[a]); wearers[fa].add(idx[b])
        after = cost(a, fb) + cost(b, fa)
        if after >= before - 1e-9:
            cast[a], cast[b] = fa, fb
            wearers[fb].discard(idx[a]); wearers[fa].discard(idx[b]); wearers[fa].add(idx[a]); wearers[fb].add(idx[b])
    amended = {}
    if amend:
        # the late people onto a few dancers of their own cell (sex, skin, band), so every count stays: the 2025 four as
        # cast (decisions 89, K6), never the partner's figure, nobody already East Asian; the transfer's fits first, then
        # dancers whose figure is worn most, then the best fit; the dancers at least apart_m from each other
        for spec in amend.split(","):
            f, k = (int(x) for x in spec.split(":"))
            wear = Counter(cast.values())
            pool_ = [n for n in names if n not in keep and sexof[n] == CL.sex(f) and f in cands[n]
                     and (INFO[cast[n]]["skin"], INFO[cast[n]]["band"]) == (INFO[f]["skin"], INFO[f]["band"])
                     and INFO[cast[n]].get("race") != "asian" and cast[PEOPLE[n]["partner"]] != f
                     and wear[cast[n]] > 1]
            pool_.sort(key=lambda n: (cands[n][f]["method"] != "lbs", -wear[cast[n]], cands[n][f]["limb_dev"]))
            chosen = []
            for n in pool_:
                if len(chosen) >= k:
                    break
                if any(np.linalg.norm(pos[n] - pos[m]) < apart_m for m in chosen):
                    continue
                amended[n] = [cast[n], f]
                cast[n] = f
                chosen.append(n)
    uses = {f: [n for n in names if cast[n] == f] for f in P}

    # the report
    near_floor = []
    for f, us in uses.items():
        for i in range(len(us)):
            for j in range(i + 1, len(us)):
                near_floor.append((round(float(np.linalg.norm(pos[us[i]] - pos[us[j]])), 2), f, us[i], us[j]))
    near_floor.sort()

    def mix(get):
        c = Counter()
        for n in names:
            sk, band = get(n)
            c[(sk, band)] += 1
        return c

    before = mix(lambda n: (PEOPLE[n]["skin"], PEOPLE[n]["age"]))
    after = mix(lambda n: (INFO[cast[n]]["skin"], INFO[cast[n]]["band"]))
    by_sex_after = Counter((sexof[n], INFO[cast[n]]["skin"], INFO[cast[n]]["band"]) for n in names)
    dancers = {}
    for n in names:
        p, f = PEOPLE[n], cast[n]
        ft = cands[n][f]
        dancers[n] = {"slot": p["slot"], "role": p["role"], "sex": sexof[n], "partner": p["partner"],
                      "solve_fig": p["solve_fig"], "fig": f, "new_person": INFO[f]["new"], "band": INFO[f]["band"],
                      "skin": INFO[f]["skin"], "race": INFO[f]["race"], "years": INFO[f]["years"],
                      "method": ft["method"], "scale": ft["scale"], "height_m": ft["height_m"],
                      "worst_bone": ft["worst_bone"], "worst_bone_ratio": ft["worst_bone_ratio"],
                      "limb_worst": ft["limb_worst"], "limb_dev": ft["limb_dev"],
                      "was": {"fig": p["fig"], "band": p["age"], "skin": p["skin"], "method": a2[n]["method"],
                              "limb_dev": a2[n]["limb_dev"], "height_m": p["height_m"]}}
        if n in amended:
            dancers[n]["amended_from"] = amended[n][0]
    races = Counter(INFO[cast[n]]["race"] for n in names)
    counts = {
        "before": {f"{k[0]}_{k[1]}": v for k, v in sorted(before.items())},
        "after": {f"{k[0]}_{k[1]}": v for k, v in sorted(after.items())},
        "after_by_sex": {f"{k[0]}_{k[1]}_{k[2]}": v for k, v in sorted(by_sex_after.items())},
        "bands_after": dict(Counter(INFO[cast[n]]["band"] for n in names)),
        "skin_after": dict(Counter(INFO[cast[n]]["skin"] for n in names)),
        "races_after": dict(races),
        "new_people_dancers": sum(INFO[cast[n]]["new"] for n in names),
        "figures_used": len({cast[n] for n in names}),
        "uses": {str(f): len(us) for f, us in uses.items() if us},
        "nearest_repeat_m": near_floor[0][0] if near_floor else None,
        "repeats_under_apart_m": sum(1 for d in near_floor if d[0] < apart_m),
        "methods": dict(Counter(dancers[n]["method"] for n in names)),
        "limb_dev_max": max(dancers[n]["limb_dev"] for n in names),
        "limb_dev_median": float(np.median([dancers[n]["limb_dev"] for n in names])),
        "a2_limb_dev_median": float(np.median([a2[n]["limb_dev"] for n in names])),
        "a2_limb_dev_max": max(a2[n]["limb_dev"] for n in names),
        "worst_bone_dev_max": max(abs(dancers[n]["worst_bone_ratio"] - 1) for n in names),
        "short_of_target": {f"{s}_{k[0]}_{k[1]}": v for s, t in need.items() for k, v in t.items() if v},
        "amended": amended,
    }
    CC["dancers"] = dancers
    CC["counts"] = counts
    CC["rules"]["limb_tol"] = LIMB_TOL
    CC["rules"]["scale_range"] = list(SCALE_RANGE)
    CC["rules"]["target"] = {s: {f"{k[0]}_{k[1]}": v for k, v in t.items()} for s, t in TARGET.items()}
    CC["pool"] = {"library": lib, "new": new}
    CC_PATH.write_text(json.dumps(CC, indent=1))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cast_report.json").write_text(json.dumps({"counts": counts, "nearest_repeats": near_floor[:12],
                                                     "candidates": {n: len(cands[n]) for n in names}}, indent=1))
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    a_ = sys.argv[1:]
    main(a_[a_.index("--amend") + 1] if "--amend" in a_ else None)
