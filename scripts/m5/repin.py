"""M5 animatic: the re-render after the rig's grip install (decisions 110 A27, 129-130): the job list, in parallel queues, ready to run.

  plan [--queues 3]          writes scratch/m5_repin/queues.json and .md: every shot to render again, its estimated time (shot.json wall_s), the queues
  run --queue N --commit H   runs one queue: checks config rig_pin.commit is H, archives each shot's old record
                             (archive/m5_animatic_superseded/<shot>_before_repin), renders it through scripts/m5/animatic.py, checks its frames

The list: every shot whose joined hands are 12 px or more (log/drafts/m5_cameras6.md's hand check), every shot on an older camera file (STALE), and
S11.8a (its hand is re-checked). S11.8's, S4.7's, S6.9's and S7.2's over-inserts don't need rendering: the edit lays them over. A queue runs its
shots in order, the whip shots first. To stop between shots: touch scratch/m5_repin/STOP. Nothing is deleted.
Order after the install: 1 pin, 2 poses (animatic.py poses --windows ... --force), 3 the queues, 4 check / windowcheck, 5 edit and sheet per slice.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/m5"))
import animatic as AN  # noqa: E402

D = ROOT / "scratch/m5_repin"
FIRST = ["S4.7", "S4.7b", "S6.9", "S7.2", "S11.8", "S12.1", "S2.5", "S5.8a"]
ALSO = ["S11.8a"]
# (shots that show the Follow's long hair and were rendered before the hair clearance, config/m5_hair_clear.json; the door scene's and S1.3's
# Follow is not touched by the grip, so these are for the hair alone; decisions 140's re-pin)
HAIR = ["S5.2", "S5.3", "S5.4", "S5.5", "S5.6"]
# the prelude (S1.1, S1.2, S1.3) wasn't re-solved with the grip (decisions 130, 140) and the pinned code would put it there: left as they are until
# it is (the class's hands would be 58 cm off its accepted export)
EXCLUDE = ["S1.1", "S1.2", "S1.3"]
# the class's own solve is far longer on the grip (measured on 61ff588: chorus 1's tail 229 s, verse 1 489 s; about 0.55 s a frame), inside every class
# shot; the clone floor's is guessed
SOLVE_S_PER_FRAME = 0.55
SOLVE_CLONES_S = 150


def hand_list():
    """The 66 shots of the hand check, largest joined hand first."""
    t = (ROOT / "log/drafts/m5_cameras6.md").read_text()
    t = t.split("## The hand check", 1)[1].split("\n## ", 1)[0]
    return [(m.group(1), float(m.group(2))) for m in re.finditer(r"^\| (S\d+\.\d+[a-z]?) \| ([\d.]+) \|", t, re.M)]


def stale():
    out = []
    for n, S in AN.A["slices"].items():
        if n.startswith("_"):
            continue
        for s in S["shots"] + list(S.get("inserts", [])):
            p = AN.OUT / s / "shot.json"
            if not p.exists():
                continue
            cf = json.loads(p.read_text()).get("camera_file")
            if cf and (ROOT / cf["path"]).exists() and hashlib.sha256((ROOT / cf["path"]).read_bytes()).hexdigest()[:16] != cf["sha256_16"]:
                out.append(s)
    return out


def slice_of(s):
    for n, S in AN.A["slices"].items():
        if not n.startswith("_") and s in S["shots"] + list(S.get("inserts", [])):
            return n
    return None


def est(s):
    """Seconds: the shot's last wall time (its own render and solve), plus its montage variants' renders."""
    p = AN.OUT / s / "shot.json"
    if p.exists():
        j = json.loads(p.read_text())
        t = float(j.get("wall_s", 0)) - float(j.get("gpu_wait_s", 0) or 0)
        w = j.get("window")
        if w in AN.A["spans"]:
            sp = AN.A["spans"][w]
            t += SOLVE_CLONES_S if sp.get("kind") == "clones" else SOLVE_S_PER_FRAME * (sp["frames"][1] - sp["frames"][0] + 1) - 30
        for v in (AN.OUT / s).glob("variant_k*/shot*.json"):
            t += float(json.loads(v.read_text()).get("wall_s", 0))
        return t, True
    return 240.0, False


def plan(n):
    hands = dict(hand_list())
    st = stale()
    skip = {s for s in hands if (AN.A["placeholders"].get(s, {}).get("card") or AN.A["placeholders"].get(s, {}).get("kit"))}
    want = [s for s in hands if s not in skip] + [s for s in st if s not in hands] + [s for s in ALSO + HAIR if s not in hands]
    rows = []
    for s in dict.fromkeys(want):
        if s in EXCLUDE:
            print("left out (the prelude):", s)
            continue
        sl = slice_of(s)
        if sl is None:
            print("not in any slice, left out:", s)
            continue
        t, known = est(s)
        why = "+".join(x for x, y in (("hands %.0f px" % hands[s] if s in hands else "", s in hands), ("stale", s in st), ("hand re-check", s in ALSO), ("hair", s in HAIR)) if y)
        rows.append({"shot": s, "slice": sl, "est_s": round(t), "known": known, "why": why})
    first = [r for s in FIRST for r in rows if r["shot"] == s]
    rest = sorted((r for r in rows if r["shot"] not in FIRST), key=lambda r: -r["est_s"])
    Q = [{"shots": [], "s": 0.0} for _ in range(n)]
    for r in first:                     # the whip shots first, round the queues in their order
        q = min(Q, key=lambda q: q["s"])
        q["shots"].append(r)
        q["s"] += r["est_s"]
    for r in rest:                      # then longest first to the queue that is free soonest
        q = min(Q, key=lambda q: q["s"])
        q["shots"].append(r)
        q["s"] += r["est_s"]
    D.mkdir(parents=True, exist_ok=True)
    for nm in ("queues.json", "queues.md"):
        AN.aside(D / nm)
    (D / "queues.json").write_text(json.dumps({"made": time.strftime("%F %T"), "queues": Q}, indent=1))
    md = ["# Re-render queues (%d shots, times from each shot.json wall_s, measured mostly with two or three renders at once; %d queues)" % (len(rows), n)]
    for i, q in enumerate(Q):
        md.append("\n## Queue %d: %d shots, about %d min" % (i, len(q["shots"]), round(q["s"] / 60)))
        md += ["%d. %s (%s, %s) %d s%s" % (k + 1, r["shot"], r["slice"], r["why"], r["est_s"], "" if r["known"] else " (guess)") for k, r in enumerate(q["shots"])]
    (D / "queues.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:1] + [x for x in md if x.startswith("\n## ")]), "\nstale:", len(st), st)


def run(i, commit, only=""):
    cfg = json.loads((ROOT / "config/m5_animatic.json").read_text())
    if cfg["rig_pin"]["commit"] != commit:
        raise SystemExit(f"rig_pin is {cfg['rig_pin']['commit']}, not {commit}: pin first")
    q = json.loads((D / "queues.json").read_text())["queues"][i]
    logf = (D / f"queue{i}.log").open("a")

    def say(x):
        print(x, flush=True)
        logf.write(x + "\n")
        logf.flush()
    for r in q["shots"]:
        s = r["shot"]
        if only and s not in only.split(","):
            continue
        if (D / "STOP").exists():
            say("STOP file: stopped before " + s)
            return
        done = D / "done" / s
        if done.exists():
            continue
        old = AN.OUT / s
        arc = ROOT / "archive/m5_animatic_superseded" / f"{s}_before_repin"
        if arc.exists():               # (a second run of the same shot must not be written over either)
            arc = arc.with_name(f"{s}_before_{time.strftime('%Y%m%d_%H%M%S')}")
        if old.exists():
            shutil.move(str(old), str(arc))
        t0 = time.time()
        say(f"[{time.strftime('%T')}] start {s}")
        subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/m5/animatic.py"), "render", "--slice", r["slice"], "--shots", s, "--procs", "3"],
                       cwd=ROOT, check=False)
        f0, f1 = AN.shot_range(s)
        n = sum((AN.OUT / s / "frames" / f"{f:04d}.png").exists() for f in range(f0, f1 + 1)) if (AN.OUT / s / "frames").exists() else 0
        blk = AN.A["s1_1"]["black_until"] if s == "S1.1" else -1
        want_n = sum(1 for f in range(f0, f1 + 1) if f >= blk)
        ok = n >= want_n
        say(f"[{time.strftime('%T')}] {'done' if ok else 'FAILED'} {s} {n}/{want_n} frames in {time.time() - t0:.0f} s")
        if ok:
            done.parent.mkdir(exist_ok=True)
            done.touch()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["plan", "run"])
    ap.add_argument("--queues", type=int, default=3)
    ap.add_argument("--queue", type=int, default=0)
    ap.add_argument("--commit", default="")
    ap.add_argument("--only", default="", help="run: just these shots of the queue (comma separated), in the queue's order")
    a = ap.parse_args()
    if a.what == "plan":
        plan(a.queues)
    else:
        run(a.queue, a.commit, a.only)


if __name__ == "__main__":
    main()
