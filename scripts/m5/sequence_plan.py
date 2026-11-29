"""M5 stage 1 (decisions 68): the whole-song sequence plan, built and checked.

What the class dances from the count-in to the last freeze, so every shot (S1.1-S12.4 and the lettered inserts) has the
dance it needs before the rig (blender/dance_steps.py) is extended over the song. A plan and a validator, not rig code: it
reads the rig's config and never writes it.

Builds config/m5_sequence.json from the tables below:
- the main couple (the Follow with her lead) from the count-in to the end, joined at beat 96 (bar 25.1, S4.6a's cut) to
  the rig's accepted span, bars 5.1-24 (beats 16-95: config/dance.json "sequence", round 23 with round 24's tuck-turn
  timing), which it takes as it is;
- every other lane: the rig's accepted draws to bar 24 (round 23's plan dump, renders/m3/dance/chorus1/plan.txt, embedded
  below since renders/ is out of git), then drawn here with the rig's own weights and rules (seeded: config/seeds.json
  main, streams m5_seq_lane<i>_<span>), or in a sugar-push run, or in sync with the main couple;
- the partners and the 'Rotate!' calls, the S11 montage, the ear beats by look, the floor by year and the clones, the
  shots off the floor, the solves and their joins, and each shot's need with the plan's answer.
Checks the plan against timing/timing_map.json and timing/shot_times.json: every pattern starts on a beat of the grid,
the items tile the song per lane with no gap or overlap, the count cards land on their danced counts, every shot's need
is covered or flagged, the accepted span matches the rig's plan. Prints a summary; exits 1 on a failure.

Usage (CPU only, a few seconds; --sheet needs matplotlib, in the .venv):
  .venv/bin/python -I scripts/m5/sequence_plan.py            # build the JSON, check it, print the summary
  .venv/bin/python -I scripts/m5/sequence_plan.py --check    # check config/m5_sequence.json as it stands
  .venv/bin/python -I scripts/m5/sequence_plan.py --sheet    # build, check and draw review/m5_sequence.jpg
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "config" / "m5_sequence.json"
SHEET = ROOT / "review" / "m5_sequence.jpg"
PLAN_TXT = ROOT / "renders" / "m3" / "dance" / "chorus1" / "plan.txt"


def load(rel):
    return json.loads((ROOT / rel).read_text())


TM = load("timing/timing_map.json")
SHOT_TIMES = load("timing/shot_times.json")
DANCE = load("config/dance.json")
WORLD = load("config/world.json")
CAST = load("config/m5_cast.json")
SEEDS = load("config/seeds.json")
BT = np.array(TM["beats"]["beats"], float)
BAR, BIB, C8 = TM["beats"]["bar"], TM["beats"]["beat_in_bar"], TM["beats"]["count8"]
NB = len(BT)
SW = DANCE["swing"]
SHOTS = SHOT_TIMES["shots"]
EPS = 1e-6


# ---------------------------------------------------------------- the grid (as blender/dance_steps.Grid)

def T(b):
    """Song time (s) of beat index b (fractional: linear between the smoothed beats)."""
    b = float(b)
    i = int(math.floor(b))
    if i < 0:
        return float(BT[0] + b * (BT[1] - BT[0]))
    if i >= NB - 1:
        return float(BT[-1] + (b - NB + 1) * (BT[-1] - BT[-2]))
    return float(BT[i] + (b - i) * (BT[i + 1] - BT[i]))


def beat_at(t):
    i = int(np.searchsorted(BT, t)) - 1
    i = max(0, min(i, NB - 2))
    return float(i + (t - BT[i]) / (BT[i + 1] - BT[i]))


def index(bar, beat=1):
    return next(k for k in range(NB) if BAR[k] == bar and BIB[k] == beat)


def bb(b):
    """bar.beat of beat b ('+0.5' for a fraction)."""
    i = int(math.floor(b + EPS))
    i = max(0, min(i, NB - 1))
    f = b - i
    return f"{BAR[i]}.{BIB[i]}" + (f"+{f:.2f}" if f > 0.01 else "")


def c8(b):
    return C8[max(0, min(int(math.floor(b + EPS)), NB - 1))]


def word(ref):
    sec, li, wi = ref.split("|")
    s = next(x for x in TM["sections"] if x["name"] == sec)
    return s["lines"][int(li)]["words"][int(wi)]


def rng(name):
    """blender/ep/gb.py's rng(name), as the rig's: the main seed plus a fixed offset per stream name."""
    return np.random.default_rng([SEEDS["main"], sum(ord(c) * (i + 1) for i, c in enumerate(name))])


END = round(beat_at(TM["events"]["music_end"]), 3)       # the music's last window, S12.3's end
START = index(DANCE["dance_start_bar"], 1)                  # 16: the dancers' first count 1 after the count-in


# ---------------------------------------------------------------- the vocabulary

def _ev6():
    return [(0, "1"), (1, "2"), (2, "3"), (3, "4"), (4, "5"), (4 + SW, "&"), (5, "6")]


def _ev8():
    return [(0, "1"), (1, "2"), (2, "3"), (2 + SW, "&"), (3, "4"), (4, "5"), (5, "6"), (6, "7"), (6 + SW, "&"), (7, "8")]


# offsets in beats from the pattern's 1. turn: her turn (from, to, half round); ear: his lips at her ear (the whip's
# closed hold, full from 2.75 to 5.0: dance_steps.pat_WHIP "closed"); travel: she travels the slot in a pass.
VOCAB = {
    "SP": dict(counts=6, beats=6, events=_ev6(), anchor=(4, 6), hands=2, switch=False, family="push", exists=True,
               name="sugar push", what="she walks in 1, 2, taps 3 ('sugar'), steps back 4 ('push'), anchors 5&6"),
    "LSP": dict(counts=6, beats=6, events=_ev6(), anchor=(4, 6), hands=1, switch=True, family="pass", exists=True,
                travel=(0.5, 4.0), name="left side pass", what="she passes his left side to the other end"),
    "UAP": dict(counts=6, beats=6, events=_ev6(), anchor=(4, 6), hands=1, switch=True, family="pass", exists=True,
                travel=(0.5, 4.0), turn=(2.0, 3.5, 2.75), name="underarm pass",
                what="a right side pass under his raised left hand, her turn to her left on 3&4"),
    "TUCK": dict(counts=6, beats=6, events=_ev6(), anchor=(4, 6), hands=2, switch=False, family="turn", exists=True,
                 turn=(2.91, 4.85, 4.1), name="tuck turn",
                 what="a sugar push whose compression is a tuck; her turn on round 24's timing (3.91 to 5.85, half "
                      "round about 5.1: late over impossible geometry, human interventions 33)"),
    "WHIP": dict(counts=8, beats=8, events=_ev8(), anchor=(6, 8), hands=1, switch=False, family="whip", exists=True,
                 ear=(1.75, 4.0), name="whip",
                 what="entered as a J; the closed turn on 3&4 (the hold full from 2.75 to 5): his lips by her ear"),
    "XSP": dict(counts=8, beats=8, events=_ev8(), anchor=(6, 8), hands=2, switch=False, family="push", exists=True,
                name="extended sugar push", what="a triple in the compression 3&4, walk out 5, 6, anchor 7&8"),
    "XLSP": dict(counts=8, beats=8, events=_ev8(), anchor=(6, 8), hands=1, switch=True, family="pass", exists=True,
                 travel=(0.5, 6.0), name="extended side pass", what="the pass on 3&4, two more walking steps, 7&8"),
    "SPIN": dict(counts=8, beats=8, events=_ev8(), anchor=(6, 8), hands=2, switch=False, family="turn", exists=True,
                 turn=(3.0, 5.5, 4.2), name="free spin", what="a sugar push into a free spin from 4, caught for 7&8"),
    "SPH": dict(counts=6, beats=10, events=[(0, "1"), (1, "2"), (4, "3"), (6, "4"), (8, "5"), (8 + SW, "&"), (9, "6")],
                anchor=(8, 10), hands=2, switch=False, family="push", exists=False, reel=(2.0, 4.0), ear_reel=(1.75, 4.0),
                name="held sugar push",
                what="the chorus's own sugar push, six counts over ten beats: walk 1, 2; a two-beat reel into the "
                     "compression ('reel me in'); tap 3 on 'Sugar'; a held beat; step back 4 on 'push'; a beat's travel; "
                     "anchor 5&6 on 'Five and six'"),
}
LEN = {k: v["beats"] for k, v in VOCAB.items()}
KINDS = {
    "before": "in position before the dancers' first count (the rig's start pose from 2.5 s before beat 16)",
    "starter": "in-place weight changes, connected; the second hand taken over the last beat (the rig's starter)",
    "hold": "an extended anchor: in-place weight changes, connected, her anchor braked (the rig's 'wait' marks)",
    "settle": "she settles in her anchor and the hands are taken (as after a rotation's walk)",
    "rotate": "the hands open by the end of her anchor; she walks one lane toward -Y on the beat and settles; the -Y "
              "end follow walks round the +X end (the rig's _rotate)",
    "walk_off": "she lets go and walks off the floor and back (new)",
    "freeze": "the pose held still (new)",
    "offscreen": "no floor in frame: the gap between two solves",
    "wait": "the lead marks time in place",
    "exit": "lane 0's lead leaves with a box (new)",
}


# ---------------------------------------------------------------- the rig's accepted plan

# Round 23's plan dump (renders/m3/dance/chorus1/plan.txt, 2026-11-27 08:02; round 24 changes no sequence): the lanes' own
# draws, "from beat <segment start>: <patterns>". Segment 0's patterns end at beat 53 (the starter takes the spare
# beats at the start); segment 1's run on from the restart. --check compares this copy with the file when it exists.
ACCEPTED_CLASS_TXT = """\
lane 0: from beat 16: SP SP TUCK SP SP TUCK; from beat 60: TUCK UAP XSP SP SP TUCK SP WHIP LSP LSP UAP SP TUCK SP
lane 1: from beat 16: TUCK TUCK WHIP WHIP SP; from beat 60: UAP TUCK WHIP LSP TUCK SP SP SP UAP WHIP SP SP SP LSP
lane 2: from beat 16: LSP UAP LSP SP SP UAP; from beat 60: TUCK LSP SP SP TUCK SP WHIP XSP SPIN SP UAP SP LSP
lane 3: from beat 16: UAP SP XLSP WHIP TUCK; from beat 62: WHIP UAP UAP UAP WHIP TUCK LSP WHIP LSP UAP XSP SP SP
lane 4: from beat 16: LSP WHIP LSP SP SPIN; from beat 61: LSP SP LSP WHIP UAP TUCK TUCK TUCK SP SP SP LSP UAP UAP
lane 5: from beat 16: LSP UAP WHIP SP SP; from beat 62: SP UAP TUCK LSP UAP SP UAP TUCK TUCK SP LSP XSP SP UAP
lane 6: from beat 16: TUCK TUCK WHIP SP TUCK; from beat 85: WHIP LSP TUCK SP SP SP SP LSP SP TUCK
"""


def parse_class(txt):
    out = {}
    for line in txt.strip().splitlines():
        if not line.startswith("lane "):
            continue
        head, rest = line.split(":", 1)
        segs = []
        for part in rest.split(";"):
            part = part.strip()
            if not part.startswith("from beat"):
                continue
            b, names = part[len("from beat "):].split(":", 1)
            segs.append((int(b), names.split()))
        out[int(head.split()[1])] = segs
    return out


def class_before(parsed, end):
    """A parsed class dump's patterns that start before beat end, as (lane, name, start beat): the rig's own draws."""
    out = []
    for lane, segs in sorted(parsed.items()):
        for b, names in segs:
            for n in names:
                if n not in LEN or b >= end:
                    break
                out.append((lane, n, b))
                b += LEN[n]
    return out


def accepted_end():
    """The accepted spans' end beat: config/dance.json spans, an integer end bar running to the next bar's 1. From the
    rig's round 25 (decisions 75) the spans run on past it, solved from this plan, and the rig's sequence.plan_from_beat
    is where the accepted span ends."""
    pf = DANCE["sequence"].get("plan_from_beat")
    if pf is not None:
        return int(pf)
    ends = []
    for k, v in DANCE["spans"].items():
        if k.startswith("_"):
            continue
        s = str(v[1])
        if "." in s and not s.endswith(".0"):
            bar, beat = (int(x) for x in s.split("."))
        else:
            bar, beat = int(float(s)) + 1, 1
        ends.append(index(bar, beat))
    return max(ends)


ACC_END = None  # set in main (96)


def rotations():
    """Per 'Rotate' call (timing map events): the release beat as the rig computes it (the last beat at or before the
    call, plus rotate_wait_beats, 0)."""
    out = []
    for k, ev in enumerate(TM["events"]["rotate"]):
        b = int(math.floor(beat_at(ev["start"]) + EPS))
        if START < b:
            out.append({"k": k, "call_s": round(ev["start"], 3), "call_beat": round(beat_at(ev["start"]), 2),
                        "release": b + int(DANCE.get("rotate_wait_beats", 0))})
    return out


def rig_main_accepted():
    """The main couple's accepted items as config/dance.json builds them (dance_steps.Plan), to beat ACC_END."""
    seq = DANCE["sequence"]
    items = [dict(kind="before", b0=0, len=START), dict(kind="starter", b0=START, len=seq["starter"])]
    b = START + seq["starter"]
    for n in seq["main_seg0"]:
        items.append(dict(kind="pattern", name=n, b0=b, len=LEN[n]))
        b += LEN[n]
    rb = rotations()[0]["release"]
    if b != rb:
        raise SystemExit(f"the rig's verse 1 ends at {b}, the release is {rb}")
    mr = DANCE["main_restart_beat"]
    mr = mr[0] if isinstance(mr, list) else mr          # per rotation from the rig's round 25 (decisions 75): rotation 1's
    items.append(dict(kind="rotate", b0=rb, len=mr - rb))
    b = mr
    tail = []
    for n in seq["main_seg1"]:
        (items if b < ACC_END else tail).append(dict(kind="pattern", name=n, b0=b, len=LEN[n]))
        b += LEN[n]
    return items, tail


# ---------------------------------------------------------------- the main couple's plan

ROT = None  # rotations(), set in main


def P(name, b0, why, **kw):
    return dict(kind="pattern", name=name, b0=b0, len=LEN[name], why=why, **kw)


def K(kind, b0, n, why, **kw):
    return dict(kind=kind, b0=b0, len=n, why=why, **kw)


def main_plan():
    """The main couple's items over the whole song. Up to beat 96 they are the rig's accepted plan (checked against
    config/dance.json); from 96 they are this plan's."""
    r1, r2 = ROT[0]["release"], ROT[1]["release"]
    acc = [
        K("before", 0, START, "S1.1-S1.3: in position in lane 3 from the rig's start pose (8.2 s), hands joined; the "
                              "class waits for the instructor's count-in while the crowd social dances (S1.2)"),
        K("starter", START, 4, "S1.4: the REC dot comes on as the floor starts dancing (bar 5.1)"),
        P("UAP", 20, "S2.1: his hand raised as she passes under it (danced with his left side away from the side "
                     "camera)"),
        P("SP", 26, "S2.2: the clean sugar push, mid-shot"),
        P("XLSP", 32, "S2.4: overhead, the couple travels the slot"),
        P("WHIP", 40, "S2.5: the closed turn, Lead 1's lips near her ear"),
        P("TUCK", 48, "S2.7: the tuck and her turn under his hand; S2.8: the anchor on 52-53 (round 24: her turn runs "
                      "3.91-5.85, half round at about 52.1, across the S2.7/S2.8 cut)"),
        K("rotate", r1, 6, "S3.1: rotation 1: she walks from lane 3 to Lead 2 in lane 2", from_lane=3, to_lane=2),
        P("TUCK", 60, "S3.2: Lead 2 has taken her hands over 58.4-59.4; a tuck into a side pass fills the 12 counts "
                      "to the chorus"),
        P("LSP", 66, "S3.2a-S3.2b: the side pass (her end switched to -X)"),
        P("SP", 72, "S4.1-S4.2: chorus 1's first push ('1, 2' true; 'Sugar' and 'push' fall on its 5 and the next "
                    "push's 1: open question 13)"),
        P("SP", 78, "S4.2-S4.3: the second push; its anchor 5&6 on 82-83 in S4.3"),
        P("TUCK", 84, "S4.4 overhead: a sugar tuck; S4.5: her glance toward the exit sign once she is round (88.9)"),
        P("SP", 90, "S4.6: back into the push"),
    ]
    new = [
        K("hold", 96, 3, "S4.6a: 'anymore' is held 94.3-100.4, so the anchor holds with it (an extended anchor) "
                         "before the whip"),
        P("WHIP", 99, "S4.7: 'Cancel anytime' (100.97-102.9) inside the closed hold (100.75-103.0): Lead 2's lips at "
                      "her ear"),
        P("WHIP", 107, "S4.7b: the whisper again (109.9-112.1) from its 4 (hold 108.75-111.0); a whip into a whip, as "
                       "class lane 1 danced at 32-40"),
        P("LSP", 115, "S4.7c: a side pass that switches her back to the +X end, the door's side, for verse 2"),
        P("SP", 121, "S5.1: the third dancer cuts in at her right shoulder as she walks in"),
        K("walk_off", 127, 16, "S5.2-S5.7 (the door scene, on its own clock): the hands open by 126.6; she walks off "
                               "the +X end of her slot to the floor's edge (127-134, about 5 m, between the side "
                               "column's lanes at y -4.2 and -2.5) and back (135-142); Lead 2 marks time, watching her",
          lane=2),
        K("settle", 143, 1, "S5.8: she rejoins: the hands retaken over 142.4-143.4"),
        P("SP", 144, "S5.8a: she settles back into the push; she ends at the +X end for the rotation"),
        K("rotate", r2, 6, "S6.1: rotation 2: she walks from lane 2 to Partner 3 in lane 1", from_lane=2, to_lane=1),
        P("TUCK", 156, "S6.2: her hand in a new lead's; rotation 1's 'tuck into a side pass' again for the 12 counts"),
        P("LSP", 162, "S6.2a-S6.2b: the side pass"),
        P("SPH", 168, "S6.3-S6.5: 1, 2 on 'One, two' (168, 169), the reel on 'reel me in', 3 on 'Sugar' (172), 4 on "
                      "'push' (174), 5&6 on 'Five and six' (176-177)"),
        K("hold", 178, 1, "S6.5: 'I'm anchored, honey': the anchor held a beat"),
        P("XSP", 179, "S6.6 overhead: the couples drift off the line (the 2025 drift)"),
        P("XSP", 187, "S6.8: back into the push; S6.8a: its walk out and anchor from behind the lead"),
        P("WHIP", 195, "S6.9: 'Cancel anytime' (196.99-199.0) inside the closed hold (196.75-199.0)"),
        P("WHIP", 203, "S7.2: the lead leans to her ear on 'Swear there's no one listening in' (hold 204.75-207.0)"),
        P("SP", 211, "S7.4 (no floor in frame); its anchor in S7.5"),
        P("SP", 217, "S7.5: back on the floor, a sugar push; S7.6: her face, close"),
        P("SP", 223, "S8.1: the clone floor fills, every couple in unison from here ('Same face, same face')"),
        P("SP", 229, "S8.2: 'Same sway, same sway': the floor warps (an artifact)"),
        P("SP", 235, "S8.3: the leads' faces melt; 'Partner 5' over the clone face on her lead"),
        P("TUCK", 241, "S8.4: the Follow mid-turn (243.9-245.9, half round at 245.1), every clone turning with her"),
        K("hold", 247, 1, "S8.4: 'own' held to 247.6: the anchor held a beat into the breakdown"),
        P("XSP", 248, "S9.1 (outside), S9.2: inside, the floor keeps dancing"),
        P("XSP", 256, "S9.3-S9.4 (the building: no floor in frame)"),
        dict(kind="pattern", name="SP", b0=264, len=2.5, cut_by="freeze",
             why="S9.5: walk 1, 2, tap 3 on 266; the lights cut on 'stopped' (266.47) and the floor freezes in the "
                 "tap, mid-push, both hands joined"),
        K("freeze", 266.5, 21.5, "S9.5-S9.9: frozen in the compression's tap, hands joined (S9.7, S9.8); the "
                                 "silence (S9.9): she doesn't move. Held to the bridge's first beat"),
        K("offscreen", 288, 16, "S10.1-S10.6: the bridge has no floor in frame: the end of one solve and the start of "
                                "the next (section D starts from the rig's start pose at 304)"),
        K("starter", 304, 8, "D's starter, off screen: in-place weight changes, connected, as at the song's start"),
        P("SPH", 312, "S11.1-S11.3, the montage: 1, 2 on 'One, two' (312, 313), 3 on 'Sugar' (316), 4 on 'push' "
                      "(318), 5&6 on 'Five and six' (320-321); a new lead every 2 counts (the montage variants)"),
        K("hold", 322, 2, "S11.3: 'I'm anchored, honey': the anchor held two beats"),
        P("SP", 324, "S11.4 overhead: the slot ('Same slot, same floor')"),
        P("SP", 330, "S11.5-S11.6 (the corridor, the coat: no floor in frame)"),
        P("SP", 336, "S11.6a: the montage again; S11.7: the whole floor in unison"),
        P("SP", 342, "S11.7a: every couple the same couple"),
        P("WHIP", 348, "S11.8: his lips at her ear on 'Cancel anytime' (349.98-351.9) in the whip's closed hold, the "
                       "lead's lean alone; S12.1: 'Sugar... push.' (352, 354) on her way out of the whip; S12.2: the "
                       "anchor at the end of the slot (question 20: the plan's fallback, decisions 105)", ear=True),
        K("hold", 356, 9, "S12.2-S12.2a: she anchors at the end of the slot, her hand in his"),
        K("freeze", 365, round(END - 365, 3), "S12.3: the freeze, her hand fused to whoever is there; the last "
                                              "'Rotate.' (251.23 s, beat 374.5) goes unanswered"),
    ]
    return acc, new


def lane_at(b):
    """The Follow's lane at beat b (during a rotation, the lane she walks to)."""
    r1, r2 = ROT[0]["release"], ROT[1]["release"]
    return 3 if b < r1 else 2 if b < r2 else 1


# ---------------------------------------------------------------- the cast, the partners

def dancer(name):
    return CAST["dancers"][name]


def look(name):
    d = dancer(name)
    fig = d.get("donor") if d.get("new_person") else d["fig"]
    return {"dancer": name, "body_fig": d["fig"], "look_fig": fig, "skin": d["skin"],
            "woman": int(fig) % 2 == 1}


LEAD_NAMES = {3: "Lead 1", 2: "Lead 2", 1: "Partner 3 'sponsored'", 0: "Partner 4 'efficiency'",
              6: "lane 6's lead", 5: "lane 5's lead", 4: "lane 4's lead (a woman)"}
CLONE_FROM = 223.0   # S8.1: every dancer but the Follow a clone (two faces, one per role: human interventions 33)


def follows_by_lane(b):
    """Which follow dances in each lane at beat b: rotation 1 (54) and 2 (150) each move every follow one lane toward
    -Y, the -Y end's round to +Y."""
    r1, r2 = ROT[0]["release"], ROT[1]["release"]
    shift = 0 if b < r1 else 1 if b < r2 else 2
    return {j: f"follow{(j + shift) % 7}" for j in range(7)}


# ---------------------------------------------------------------- the S11 montage

# (beat, beats, lane): a new lead every 2 counts (cut list S11.1, S11.6a), through every lane but her own (lane 1, the
# canonical solve): S11.1-S11.3 in the rotation's order from her lane toward -Y (0, 6, 5, 4), then Lead 1 mid-drift
# (S11.3), then S11.6a's Lead 2 and lane 6 again. Each slot is the montage variant solve with the Follow in that lane.
MONTAGE = [(312, 2, 0), (314, 2, 6), (316, 2, 5), (318, 2, 4), (320, 4, 3), (336, 2, 2), (338, 1, 6)]


# ---------------------------------------------------------------- the class lanes

CLASS_SP_RUN = {"SP": 0.75, "XSP": 0.25}   # S4.7a: "the whole floor in sugar pushes" (beats 104-109)
SP_RUN_UNTIL = 121                         # the crowd copies the class at offsets of -12..+9 beats (config m4_look crowd)


def levels():
    """The class's dancing levels as the rig draws them (stream m3_dance_style2, cast order; dance_steps.Plan._style)."""
    st = rng("m3_dance_style2")
    lv = {}
    main = DANCE["main_lane_start"]
    for i in range(7):
        u = st.random(16)
        lv[f"lead{i}"] = DANCE["levels"]["lead1"] if i == main else DANCE["levels"]["lead2"] if i == main - 1 else \
            0.45 + 0.5 * float(u[0])
    for i in range(7):
        u = st.random(16)
        lv[f"follow{i}"] = DANCE["levels"]["follow"] if i == main else 0.45 + 0.5 * float(u[0])
    return lv


def restart_offsets(k):
    """The class's restart offsets after rotation k (stream m3_dance_restart_<k>, as Plan._rotate draws them)."""
    ro = rng(f"m3_dance_restart_{k}")
    return [int(ro.choice(DANCE["sequence"]["class_start_offsets"])) for _ in range(7)]


def draw(lane, span, b0, b_end, lv, run_until=None, parity_from=None, max_spare=3):
    """Fill beats [b0, b_end] like dance_steps.Plan.sequence: its weights (fewer extended patterns under level 0.7),
    8-count patterns weighted onto a phrase's 1, at most 3 spare beats (waits at the end), and with parity_from (the
    passes so far) an even number of passes before a rotation. Before run_until, sugar pushes only."""
    r = rng(f"m5_seq_lane{lane}_{span}")
    base = dict(DANCE["sequence"]["class_patterns"])
    if lv < 0.7:
        for x in ("XSP", "XLSP", "SPIN"):
            base[x] *= 0.3
    for _ in range(400):
        seq, b = [], b0
        while True:
            pool = CLASS_SP_RUN if (run_until is not None and b < run_until) else base
            names = [n for n in pool if b + LEN[n] - 1 <= b_end]
            if not names:
                break
            pos = b % 8
            w = np.array([pool[n] * (2.5 if (LEN[n] == 8 and pos == 0) else 0.15 if LEN[n] == 8 else 1.0)
                          for n in names])
            n = names[int(r.choice(len(names), p=w / w.sum()))]
            seq.append((n, b))
            b += LEN[n]
        spare = b_end - b + 1
        if spare > max_spare:
            continue
        if parity_from is not None and (parity_from + sum(VOCAB[n]["switch"] for n, _ in seq)) % 2:
            continue
        return seq, spare
    seq = [("SP", b0 + 6 * i) for i in range((b_end - b0 + 1) // 6)]
    return seq, b_end - b0 + 1 - 6 * len(seq)


def class_lanes(main_items):
    """Every lane's items, 0 to END. The lane the Follow dances in takes the main couple's items."""
    r1, r2 = ROT[0]["release"], ROT[1]["release"]
    acc = parse_class(ACCEPTED_CLASS_TXT)
    lv = levels()
    off2 = restart_offsets(1)
    main_in = lambda lo, hi: [dict(it, main=True) for it in main_items if lo <= it["b0"] < hi]  # noqa: E731
    sync = [dict({k: v for k, v in it.items() if k != "ear"}, sync=True) for it in main_items if it["b0"] >= CLONE_FROM]
    lanes = {}
    for j in range(7):
        items = [K("before", 0, START, "in position")]
        # segment 0 (verse 1): accepted
        if j == DANCE["main_lane_start"]:
            items += main_in(START, r1)
        else:
            names = acc[j][0][1]
            s0 = r1 - sum(LEN[n] for n in names)
            items.append(K("starter", START, s0 - START, "accepted (round 23)"))
            b = s0
            for n in names:
                items.append(P(n, b, "accepted (round 23)", accepted=True))
                b += LEN[n]
        # rotation 1 and segment 1 (chorus 1, verse 2)
        if j == 2:
            items += main_in(r1, r2)
        else:
            rs1, names = acc[j][1]
            items.append(K("rotate", r1, rs1 - r1, f"{follows_by_lane(r1)[j]} arrives" +
                           (" (walks round from lane 0)" if j == 6 else ""), lane=j))
            b, sw = rs1, 0
            for n in names:
                if b >= ACC_END:
                    break
                items.append(P(n, b, "accepted (round 23)", accepted=True))
                sw += VOCAB[n]["switch"]
                b += LEN[n]
            couple = 0.5 * (lv[f"lead{j}"] + lv[follows_by_lane(r1)[j]])
            seq, spare = draw(j, "s1", b, r2 - 1, couple, run_until=SP_RUN_UNTIL, parity_from=sw)
            for n, bb_ in seq:
                items.append(P(n, bb_, "S4.7a's sugar-push run" if bb_ < SP_RUN_UNTIL else "drawn (verse 2)"))
            if spare:
                items.append(K("wait", r2 - spare, spare, "spare beats before the rotation"))
        # rotation 2 and segment 2 (pre-chorus 2 to verse 3)
        if j == 1:
            items += main_in(r2, CLONE_FROM)
        else:
            rs2 = r2 + (acc[6][1][0] - r1) if j == 6 else r2 + 6 + off2[j]
            items.append(K("rotate", r2, rs2 - r2, f"{follows_by_lane(r2)[j]} arrives" +
                           (" (walks round from lane 0; rotation 1's walk round took 29 beats)" if j == 6 else ""),
                           lane=j))
            end2 = 199 if j == 0 else int(CLONE_FROM) - 1
            couple = 0.5 * (lv[f"lead{j}"] + lv[follows_by_lane(r2)[j]])
            seq, spare = draw(j, "s2", rs2, end2, couple)
            for n, bb_ in seq:
                items.append(P(n, bb_, "drawn (chorus 2, verse 3)"))
            if spare:
                items.append(K("wait", end2 + 1 - spare, spare, "spare beats before the sync"))
            if j == 0:
                items.append(K("exit", 200, int(CLONE_FROM) - 200,
                               "S7.3: Partner 4's hands open by 199.6; he walks to the box on a table at the floor's "
                               "-Y edge (200-204), lifts it (205-206) and carries it off toward the door (207-214); his "
                               "follow stands alone at her end, watching him go. At S8.1's cut his body is back in "
                               "the slot as a clone, joined to her"))
        # sync from S8.1 (the clones): the main couple's sequence on the same beats, lane by lane
        items += main_in(CLONE_FROM, END + 1) if j == 1 else sync
        lanes[j] = items
    return lanes


# ---------------------------------------------------------------- shot needs

# check: push | anchor | travel | turn | ear[word] | cards[tokens] | rotation | freeze_start | frozen | hands_taken |
# hands_joined | montage | unison | clones | class_push | partner[name] | note (status given). expect: the status the
# plan accepts (covered by default); a computed status worse than expected fails the check.
def N(check, what, expect="covered", **kw):
    return dict(check=check, what=what, expect=expect, **kw)


CARDS12 = lambda s: [("1", f"{s}|0|0"), ("2", f"{s}|0|1")]                      # noqa: E731
CARDS34 = lambda s: [("3", f"{s}|1|0"), ("4", f"{s}|1|3")]                      # noqa: E731
CARDS56 = lambda s: [("5", f"{s}|2|0"), ("&", f"{s}|2|1"), ("6", f"{s}|2|2")]   # noqa: E731
ACC = "flagged"   # a miss inside the accepted span: left as it is, put to the human (open question 20)

NEEDS = {
    "S1.1": [N("note", "black; the door opens on the hall", "no_floor",
               answer="before the dancers' first count: the class waits in position, the crowd social dances")],
    "S1.2": [N("note", "wide: couples social dancing, 2015", "covered",
               answer="the crowd (64 couples, 57 social) dances from the song's start; the class stands in its lanes "
                      "for the count-in, as a class does")],
    "S1.3": [N("note", "the Follow hangs her coat on the rack by the door", "off_clock",
               answer="staged at the coat rack on its own clock (an ellipsis): on the floor's clock she is in lane 3 "
                      "from the start pose")],
    "S1.4": [N("note", "the camcorder; the REC dot as the floor starts", "covered", answer="the starter, 16-19")],
    "S2.1": [N("partner", "Lead 1 offers his hand", name="lead3"),
             N("note", "she takes his hand", ACC,
               answer="the rig starts them joined by one hand (the start pose, 8.2 s): S2.1 shows his hand raised in "
                      "the underarm pass, not the offer")],
    "S2.2": [N("push", "a clean sugar push, mid-shot"),
             N("note", "Lead 1's eyes flick to the camcorder mid-push", "covered",
               answer="a look key (new, gaze only): his head to the camcorder over 27.5-28.5 in SP 26's compression")],
    "S2.3": [N("note", "close: her smile", "covered", answer="dancing: the extended side pass at 32 (no floor in frame)")],
    "S2.4": [N("travel", "overhead: the couple travels the slot")],
    "S2.5": [N("ear", "Lead 1 murmurs in her ear (unheard)")],
    "S2.6": [N("note", "her fingertips on a fogged hall window", ACC,
               answer="no floor in frame; on the floor's clock the Follow is mid-whip (counts 5-7), so the hand at "
                      "the window is a time-free insert, not her in song time")],
    "S2.7": [N("turn", "back on the floor: a turn", ACC)],
    "S2.8": [N("anchor", "the anchor; both laughing")],
    "S3.1": [N("rotation", "the instructor's raised hand; the follows shift down the line")],
    "S3.2": [N("partner", "Lead 2", name="lead2"), N("hands_taken", "close: Lead 2 takes her hand", ACC)],
    "S3.2a": [N("note", "along the line of leads as the follows pass", ACC,
                answer="the follows have arrived by 59; only the walk-round follow (follow0) still passes the line's "
                       "+X end, to 83")],
    "S3.2b": [N("note", "every couple takes hands at once", ACC,
                answer="the hands are taken at each couple's restart (58-62; lane 6 at 83), not at once at 69-71")],
    "S4.1": [N("cards", "wide: the sugar push begins; '1, 2'", tokens=CARDS12("Chorus 1")),
             N("push", "the sugar push")],
    "S4.2": [N("cards", "close on the connection; 'SUGAR on 3, PUSH on 4'", tokens=CARDS34("Chorus 1")),
             N("hands_joined", "the connection")],
    "S4.3": [N("cards", "'5&6'", tokens=CARDS56("Chorus 1")), N("anchor", "feet: the anchor step")],
    "S4.4": [N("note", "overhead: the slot line", "covered", answer="the sugar tuck at 84")],
    "S4.5": [N("note", "her glance toward the exit sign", "covered",
               answer="a look key (new, gaze only): her head toward the door over 89.0-90.5, once she is round")],
    "S4.6": [N("push", "back into the push")],
    "S4.6a": [N("travel", "the couple travels the slot; 'anymore' held", "flagged",
                answer="the held 'anymore' is danced as a held anchor (96-98), then the whip's walk-in: S4.7's whip "
                       "needs its 1 on 99")],
    "S4.7": [N("ear", "Lead 2's lips at her ear, his face out of frame", word="Chorus 1|6|0"),
             N("partner", "Lead 2", name="lead2")],
    "S4.7a": [N("class_push", "wide: the whole floor in sugar pushes")],
    "S4.7b": [N("ear", "a lead's lips at her ear: the whisper again", word="Chorus 1|7|0")],
    "S4.7c": [N("note", "the string lights flicker; the grade cools", "covered", answer="the side pass at 115")],
    "S5.1": [N("note", "a half-transparent third dancer cuts in at her shoulder", "covered",
               answer="the stranger's track (new): at her right shoulder from 120, walking in with her (SP 121), "
                      "never touching; half transparent in the comp"), N("partner", "Lead 2", name="lead2")],
    "S5.2": [N("note", "the door sign; the doorman's clicker as she passes", "off_clock",
               answer="the door scene: she passes the doorman toward the rack")],
    "S5.3": [N("note", "she lifts her coat off the rack", "off_clock", answer="the door scene (new acting)")],
    "S5.4": [N("note", "she hangs it back", "off_clock", answer="the door scene (new acting)")],
    "S5.5": [N("note", "her hand on the exit door's handle, the phone in her other hand", "off_clock",
               answer="the door scene (new acting)")],
    "S5.6": [N("note", "the third dancer at her ear", "off_clock",
               answer="the door scene: the stranger leans to her right ear; the DJ eases a fader")],
    "S5.7": [N("note", "she turns back toward the floor", "off_clock", answer="the door scene: she turns and walks")],
    "S5.8": [N("hands_taken", "she rejoins; hands begin to fuse"), N("partner", "Lead 2", name="lead2")],
    "S5.8a": [N("push", "she settles back into the push"), N("hands_joined", "their hands, close")],
    "S6.1": [N("rotation", "rotation; the first identity drift")],
    "S6.2": [N("hands_joined", "close on her hand in a new lead's"), N("partner", "a new lead", name="lead1")],
    "S6.2a": [N("note", "along the line of leads: the faces drift while the follows pass", "partial",
                answer="the walk-round follow (follow1) passes the line's +X end, 150-179; the others have arrived "
                       "by 155")],
    "S6.2b": [N("note", "every couple takes hands at once", "partial",
                answer="the hands are taken at each couple's restart (154-157; lane 6 about 179)")],
    "S6.3": [N("cards", "sugar push; '1, 2'", tokens=CARDS12("Chorus 2")), N("push", "the sugar push")],
    "S6.4": [N("cards", "close on the connection, fingers fusing; 'SUGAR, PUSH'", tokens=CARDS34("Chorus 2")),
             N("hands_joined", "the connection")],
    "S6.5": [N("cards", "'5&6'", tokens=CARDS56("Chorus 2")), N("anchor", "feet: the anchor")],
    "S6.6": [N("note", "overhead: couples drifting off the line", "not_rig",
               answer="the 2025 drift (route (b)); the rig's slot drift could be scaled up for 2025")],
    "S6.7": [N("note", "the exit sign, flickering", "no_floor", answer="dancing on: the extended sugar pushes")],
    "S6.8": [N("push", "back into the push")],
    "S6.8a": [N("push", "the sugar push from behind the lead")],
    "S6.9": [N("ear", "a lead's lips at her ear", word="Chorus 2|6|0"), N("partner", "Partner 3", name="lead1")],
    "S7.1": [N("partner", "'Partner 3: sponsored'", name="lead1"),
             N("note", "a 'Sponsored' banner unrolls across the slot", "not_rig", answer="generated and the overlay")],
    "S7.2": [N("ear", "the lead leans to her ear ('no one listening in', 204.3-206.2)")],
    "S7.3": [N("note", "a dancer walks off the floor carrying a box; 'Partner 4: efficiency'", "covered",
               answer="lane 0's lead (Partner 4, fig 24, white) carries the box off (new)")],
    "S7.4": [N("note", "through the hall window, across the street", "no_floor", answer="dancing on: SP 211")],
    "S7.5": [N("push", "back on the floor; a sugar push")],
    "S7.6": [N("note", "close: her face, lit blue from below", "covered", answer="dancing: SP 217 (no floor in frame)")],
    "S8.1": [N("clones", "cloned couples fill the floor, one face"), N("unison", "the clones in unison")],
    "S8.2": [N("note", "wide: the floor warps; the slot line stays crisp", "not_rig",
               answer="a staged warp and the overlay (decisions 37); the dance: SP 229 in unison")],
    "S8.3": [N("clones", "the leads' faces melt into each other"),
             N("note", "'Partner 5: the one writing this song'", "covered",
               answer="the lead clone's face on her lead: a partner with no face of its own (open question 16)")],
    "S8.3a": [N("note", "the mezzanine rail: rows of the same face looking down", "not_rig",
                answer="the perimeter people on the rail as clones; the floor below in unison")],
    "S8.4": [N("turn", "the Follow, the only stable figure, mid-turn")],
    "S9.1": [N("note", "the hall from outside, rain", "no_floor", answer="dancing on: XSP 248")],
    "S9.2": [N("push", "inside, the floor keeps dancing")],
    "S9.3": [N("note", "a windowless building on the horizon", "no_floor", answer="dancing on: XSP 256")],
    "S9.4": [N("note", "the building's lights pulse with the bass", "no_floor", answer="dancing on: XSP 256")],
    "S9.5": [N("freeze_start", "lights cut; the floor freezes mid-push")],
    "S9.6": [N("note", "the DJ booth lit by the laptop's status page", "no_floor", answer="the floor frozen")],
    "S9.7": [N("frozen", "silhouettes, frozen, hands joined"), N("hands_joined", "hands joined")],
    "S9.8": [N("frozen", "close: fused hands in the dark")],
    "S9.9": [N("frozen", "darkness; her phone's glow lights her face; she doesn't move"),
             N("note", "her phone", "not_rig", answer="both her hands are joined in the freeze: the phone glows from her "
                                                      "pocket or a chair near her end (a prop)")],
    "S10.1": [N("note", "the bridge: a clean vector chair; no generated picture", "no_floor",
                answer="the floor off screen between solves")],
    "S10.2": [N("note", "the rendered figure's hands tremble", "no_floor", answer="the floor off screen")],
    "S10.3": [N("note", "the rendered figure answers a phone", "no_floor", answer="the floor off screen")],
    "S10.4": [N("note", "close on her laced dance shoes (rendered)", "no_floor", answer="the floor off screen")],
    "S10.5": [N("note", "her foot taps 1, 2 (rendered)", "no_floor", answer="D's starter begins at 304, off screen")],
    "S10.6": [N("note", "a generated hand reaches into the clean frame, palm up", "no_floor",
                answer="a hand, not the floor; D's starter")],
    "S11.1": [N("cards", "'1, 2'", tokens=CARDS12("Final Chorus")), N("montage", "a new lead every 2 counts")],
    "S11.2": [N("cards", "'SUGAR, PUSH'", tokens=CARDS34("Final Chorus")), N("montage", "the montage continues")],
    "S11.3": [N("cards", "'5&6'", tokens=CARDS56("Final Chorus")), N("montage", "a lead mid-drift"),
              N("anchor", "the anchor")],
    "S11.4": [N("push", "overhead: the slot")],
    "S11.5": [N("note", "the exit door at the end of a corridor that wasn't there", "no_floor",
                answer="dancing on: SP 330")],
    "S11.6": [N("note", "her coat on the rack", "no_floor", answer="dancing on: SP 330, SP 336")],
    "S11.6a": [N("montage", "the montage again, a new lead every two counts")],
    "S11.7": [N("unison", "the whole floor in unison as the choir swells")],
    "S11.7a": [N("unison", "wide: every couple the same couple"), N("clones", "every couple the same couple")],
    "S11.8": [N("ear", "a lead's lips at her ear", word="Final Chorus|7|0")],
    "S12.1": [N("note", "her way out of the whip on 'Sugar... push.' (question 20, decisions 105)", "covered",
                answer="WHIP 348's 5 to 7 (352-354)")],
    "S12.2": [N("anchor", "she anchors at the end of the slot")],
    "S12.2a": [N("hands_joined", "her hand in the lead's, close")],
    "S12.3": [N("frozen", "freeze: her hand fused to whoever is there"),
              N("note", "the last 'Rotate.'", "covered", answer="at 251.23 s (beat 374.5) the floor is frozen: the call "
                                                                 "goes unanswered")],
    "S12.4": [N("note", "the end card", "no_floor", answer="after the music")],
}

STATUS_RANK = {"covered": 0, "no_floor": 0, "off_clock": 0, "not_rig": 0, "partial": 1, "flagged": 2, "missing": 3}


# ---------------------------------------------------------------- the plan's other blocks

def door_scene():
    return {
        "_what": "S5.2-S5.7 (and S1.3's coat): staged at the entrance, the coat rack beside the door (config/world.json "
                 "hall.entrance: the -Y wall, door x 6.0), on its own clock. On the floor's clock she walks off and back "
                 "(main walk_off, 127-142): the door is about 14 m from lane 2, some 20 beats each way, which the verse "
                 "doesn't have, so the cuts make it an ellipsis. No shot from 124 to 142 frames both her lane and the "
                 "door. Acting, not dance: keyed poses with hand-prop contacts (new for the rig).",
        "beats": [
            {"shot": "S5.2", "b": [124, 127], "action": "she passes the doorman (his clicker ticks) toward the rack"},
            {"shot": "S5.3", "b": [127, 129], "action": "she lifts her coat off its hook (two counts; the envelope "
                                                         "corner in the pocket)"},
            {"shot": "S5.4", "b": [129, 131], "action": "she hangs it back (two counts; the dust on its shoulders)"},
            {"shot": "S5.5", "b": [131, 135], "action": "her right hand on the exit door's handle, still; the phone "
                                                         "face-down in her left, buzzing"},
            {"shot": "S5.6", "b": [135, 140], "action": "the third dancer at her right ear ('Then you hum the old price "
                                                         "in my ear'); the pop-up; the DJ eases a fader"},
            {"shot": "S5.7", "b": [140, 143], "action": "she turns back toward the floor and walks (the stranger stays "
                                                         "at the door, fading)"},
            {"shot": "S1.3", "b": [12, 16], "action": "before the dance: she hangs her coat on the rack (the coat "
                                                       "stays all film)"},
        ],
    }


def stranger():
    return {
        "_what": "Verse 2's uninvited third dancer (brief S5; Copilot's 'stranger', F3): a figure with no cast look of "
                 "its own, half transparent in the comp. A shadow track (new): it walks at the Follow's right shoulder, "
                 "about 0.35 m behind and 0.25 m out, on her steps, never touching her or Lead 2's arms.",
        "floor": {"b": [120, 135], "note": "S5.1: cuts in at her shoulder at 120 (her anchor of the side pass), walks in "
                                           "with her in SP 121 and off the floor with her (127-134), then leaves the "
                                           "floor's solve"},
        "door": {"b": [124, 140], "note": "at her shoulder through the door scene, at her ear in S5.6"},
    }


def looks():
    return [
        {"shot": "S2.2", "who": "lead3 (Lead 1)", "b": [27.5, 28.5], "at": "the camcorder in the corner",
         "note": "his eyes flick to it mid-push: a head turn eased in and out, his frame unchanged"},
        {"shot": "S4.5", "who": "follow3 (the Follow)", "b": [89.0, 90.5], "at": "the exit sign over the door",
         "note": "once she is round from the tuck turn (round 24: 88.85)"},
        {"shot": "S5.2-S5.7", "who": "lead2 (Lead 2)", "b": [127, 143], "at": "her, as she walks off and back"},
        {"shot": "S7.3", "who": "lane 0's follow", "b": [200, 215], "at": "Partner 4, as he leaves"},
    ]


def floor_by_year():
    return {
        "_what": "The crowd by year (decisions 43, 45; production log 43) as the plan needs it for floorcraft. Couples "
                 "include the class's 7. The crowd is solved like the class at M5 (decisions 43), with the paths below "
                 "kept clear.",
        "density": [
            {"b": [0, 120], "year": "2015", "couples": 64, "social": 57, "m2_each": 5.47, "perimeter": 0.55,
             "mode": "packed social floor, mixed roles (9 of 57 not a man leading a woman, decisions 44); dancing from "
                     "the song's start; S4.7a's sugar-push run copied into the crowd at offsets inside the run"},
            {"b": [120, 124], "year": "2019", "couples": 35, "mode": "thinning (S5.1)"},
            {"b": [124, 135], "year": "2019-2025", "couples": 20, "mode": "thinning; the counter rolls to 2025 (no "
                                                                         "floor in frame: the door scene)"},
            {"b": [135, 150], "year": "2025", "couples": 12, "mode": "thinning (S5.8)"},
            {"b": [150, 200], "year": "2025", "couples": 10, "perimeter": 0.2,
             "mode": "the class and three social couples (W06a, E07a, W09a); at least one woman leading a man among "
                     "them (decisions 44)"},
            {"b": [200, 223], "year": "2026", "couples": 7, "perimeter": 0.0,
             "mode": "the class alone; from S7.3, six couples and lane 0's follow alone"},
            {"b": [223, 266.5], "year": "2026", "couples": 64, "clones": True,
             "mode": "the floor full again, every dancer but the Follow a clone (two faces, one per role), every couple "
                     "in unison with the main couple (crowd offsets 0)"},
            {"b": [266.5, 288], "year": "2026", "couples": 64, "clones": True, "mode": "frozen mid-push"},
            {"b": [288, 304], "year": "2026", "couples": 0, "mode": "no floor in frame (the bridge)"},
            {"b": [304, END], "year": "2026", "couples": 64, "clones": True,
             "mode": "the clones in unison (S11.7); held from 358, frozen at S12.3"},
        ],
        "clones": {"b": [CLONE_FROM, END], "from_shot": "S8.1",
                   "rule": "everyone but the Follow a clone: two faces, one per role, from white donors (human "
                           "interventions 33, decisions 68); lane 4's woman lead wears the lead clone; the instructor too",
                   "in_view_rule": "exempt from decisions 67's dark-skinned-dancer-in-view rule (decisions 69)"},
        "floorcraft": [
            "2015, rotation 1 (54-83): the walk round from lane 0 to lane 6 at x 3.1 crosses the east column's inner "
            "slots (|x| 3.0): those couples hold short anchors or part as she passes",
            "S5 (127-142): the Follow's way off the floor and back, along y about -3.3 from x 1.2 to the +X edge, kept "
            "clear in the thinning (the east column's lanes at y -4.2 and -2.5 emptied first); the thinning itself "
            "happens off screen, between S5.1 and S5.8",
            "rotation 2 (150-179, 2025): the walk round at x 3.1 passes E07a's slot (x 3.0, y 0.9): move it out or walk "
            "round outside it",
            "S7.3 (200-214): Partner 4's way to the table at the floor's -Y edge and out to the door (x 6, y -16): the "
            "class alone, nothing in the way; a table placed for the box",
            "S8 on: in unison the parallel slots keep their spacing, but the slots turned 180 degrees move against "
            "their neighbours: checked for bodies through bodies like the class",
            "the freezes (266.5, 365): every crowd couple frozen in the same balanced pose (offsets 0), nobody "
            "mid-step",
            "M5 stage 2's cameras keep their crew spaces (decisions 43's costs)",
        ],
        "not_rig": ["S6.6's drifting couples (the 2025 drift)", "S8.2's floor warp (staged, decisions 37)",
                    "S5.8 on: the fused hands (staged, decisions 40)", "S8.3/S12.2a: the faces melting",
                    "S8.3a: the rail of clone faces (perimeter people)"],
    }


def solves():
    return [
        {"id": "A+B", "b": [START, 266.5], "what": "one continuous solve from the dancers' first count to the freeze: "
         "verse 1 to breakdown, rotations 1 and 2 inside it, as the rig is built (the whole floor simulated once)",
         "joins": "the accepted span (16-95) is its first part; the new part joins at 96 (bar 25.1), S4.6a's cut. The "
                  "footwork cache's key covers the horizon, so extending it rebuilds the footwork: 16-95 must come out "
                  "unchanged (diff joints.npz over the three accepted spans) before anything new is reviewed",
         "fallback": "if one solve is too slow to iterate, B (150-266.5) starts from A's state at rotation 2's release: "
                     "every dancer anchored or arriving, so a restart from rest is nearly seamless, on a cut (S6.1)"},
        {"id": "C", "b": [266.5, 288], "what": "the freeze: the frozen frame's pose held, no solve"},
        {"id": "D", "b": [304, END], "what": "the final chorus and outro: a new solve from the rig's start pose at 304, "
         "off screen in the bridge, all lanes in sync", "joins": "the jump from the freeze (C) to D's start pose is "
         "inside the bridge, where no shot shows the floor"},
        {"id": "D_k", "b": [304, 340], "what": "six montage variants of D's start (k = lanes 0, 2, 3, 4, 5, 6): the "
         "Follow in lane k, that lane's follow in lane 1, the same sequence (sugar pushes only, no whip)",
         "joins": "cut into D's picture every 2 counts in S11.1-S11.3 and S11.6a"},
        {"id": "door", "b": [124, 143], "what": "the S5 door scene and S1.3's coat, on their own clock"},
    ]


def rig_new():
    return [
        {"rank": 1, "risk": "high", "what": "the reel to her ear (SPH 348, S11.8)",
         "why": "new close geometry at the face: in the held compression he leans his head past hers to her right ear",
         "m3_modes": "noses at least 25 cm apart (decisions 17); chest or forearm into her body (decisions 28-34); head "
                     "and hand speed (1.3 m/s, decisions 16-18); his lean readable a count early (decisions 15)",
         "fallback": "a fifth whip at 348 (proven), with S12.1's 'Sugar... push' then on the whip's way out"},
        {"rank": 2, "risk": "high", "what": "the door scene's acting (S5.2-S5.7, S1.3)",
         "why": "a coat lifted off a hook and hung back, a hand on a handle, a phone held, the stranger at her ear, a "
                "turn and walk: hand-prop contacts and cloth, outside the dance physics",
         "m3_modes": "hand jumps and speed (decisions 23); limbs through bodies (decisions 20); the contact audit",
         "fallback": "the rig gives her walk and stance; the closes come from stills through route (b)"},
        {"rank": 3, "risk": "medium-high", "what": "the crowd solved with floorcraft, by year (decisions 43)",
         "why": "today the crowd is the class's motion copied into new slots; M5 solves and checks it: the paths kept "
                "clear (her S5 exit, the walk rounds, Partner 4's exit), turned slots in unison, the freezes",
         "m3_modes": "bodies through bodies (decisions 20); near misses of 5-20 cm wanted, nothing through"},
        {"rank": 4, "risk": "medium", "what": "SPH, the held sugar push (168, 312; every lane from 304)",
         "why": "six counts over ten beats: a held compression (the reel), a delayed tap, a held beat, a slow push. The "
                "spring holds her at the compression without drifting in; she must read 'hold' and 'go' from his frame",
         "m3_modes": "the cue a count early from her side (decisions 15); the compression's stop at 0.55-0.56 m "
                     "(decisions 17); hands under 1.3 m/s; her pelvis drop (decisions 18)"},
        {"rank": 5, "risk": "medium", "what": "Partner 4's exit with the box (S7.3)",
         "why": "a lift from table height, a two-handed carry while walking, a step up onto the 0.18 m perimeter; his "
                "hands open as at a rotation (human interventions 10)",
         "m3_modes": "hands into a rigid prop (the contact audit); a foot through the step; hand speed"},
        {"rank": 6, "risk": "medium", "what": "the third dancer (S5.1, S5.6)",
         "why": "a shadow track at her shoulder, walking with her into the compression and off the floor",
         "m3_modes": "bodies through bodies: her right arm and Lead 2's left (decisions 20)"},
        {"rank": 7, "risk": "medium", "what": "four whips placed for the ear beats (99, 107, 195, 203), in two "
                                              "back-to-back pairs",
         "why": "the rig's riskiest pattern, and the costliest (a parallel step search each); a whip straight into a "
                "whip has been danced only by class lane 1 (32-40)",
         "m3_modes": "legs through legs at the J's entry and on her way out (decisions 25-34); his forearm in her back "
                     "or armpit (decisions 28-33); the hold's openness (human interventions 18)"},
        {"rank": 8, "risk": "low-medium", "what": "the montage variants D_k",
         "why": "the Follow solved in each lane with that lane's follow swapped into hers; each pairing's distances "
                "(N, A, C) differ, so her path jumps a few cm at each cut",
         "m3_modes": "none new: sugar pushes only"},
        {"rank": 9, "risk": "low-medium", "what": "her walk off the floor and back (S5, 127-142)",
         "why": "the rig's walk, away from her own lead and back, the hands let go and retaken as at a rotation",
         "m3_modes": "her hand letting go before she walks (human interventions 10); her first step's turn (decisions "
                     "26)"},
        {"rank": 10, "risk": "low", "what": "sync mode: every lane on the main couple's sequence from 223",
         "why": "per-pairing geometry only; a track that starts at a cut already joined (Partner 4's body back as a "
                "clone at 223)", "m3_modes": "none new"},
        {"rank": 11, "risk": "low", "what": "holds inside a sequence (96-98, 178, 247, 322-323, 358-364)",
         "why": "the rig's 'wait' marks, mid-sequence rather than at a segment's end", "m3_modes": "her anchor's depth"},
        {"rank": 12, "risk": "low", "what": "the freezes (266.5-288 in SP 264's tap; 365 on in the anchor)",
         "why": "every joint held; the pose chosen balanced (her tapped toe down, his weight on both feet), nothing "
                "mid-swing, so a real dancer could hold it", "m3_modes": "none"},
        {"rank": 13, "risk": "low", "what": "rotation 2 (150) and per-rotation restarts",
         "why": "config main_restart_beat (60) is rotation 1's absolute beat; at rotation 2 every lane would restart "
                "at 156 without the class's offsets (m3_dance_restart_1: lanes 0, 3, 5 at 159)",
         "m3_modes": "her hand letting go before she walks; the walk round through the 2025 floor"},
        {"rank": 14, "risk": "low", "what": "look keys at points (S2.2, S4.5, S5, S7.3)",
         "why": "the rig's look targets are a partner, a direction or the floor's centre; these look at the camcorder, "
                "the door, a dancer walking away", "m3_modes": "neck speed"},
        {"rank": 15, "risk": "low", "what": "the plan's lane sequences instead of the rig's draws, and the horizon to "
                                            "the end",
         "why": "config main_seg1's tail (WHIP 96, XSP 104, SPIN 112) and main_fill give way to this plan from 96; "
                "the class's draws from each lane's join",
         "m3_modes": "the accepted span must not move (the joints diff)"},
    ]


# ---------------------------------------------------------------- build

def enrich(it):
    b0, n = it["b0"], it["len"]
    it["b1"] = round(b0 + n, 3)
    it["t0"], it["t1"] = round(T(b0), 3), round(T(b0 + n), 3)
    it["bar"] = bb(b0)
    it["count8"] = c8(b0)
    if it["kind"] == "pattern":
        v = VOCAB[it["name"]]
        it["counts"] = v["counts"]
        a0, a1 = v["anchor"]
        if not it.get("cut_by"):
            it["anchor"] = [b0 + a0, b0 + a1 - 1]
            it["anchor_end_count8"] = c8(b0 + a1 - 1)
        if not v["exists"]:
            it["new"] = True
    elif it["kind"] in ("walk_off", "freeze", "exit"):
        it["new"] = True
    return it


def build():
    global ACC_END, ROT
    ACC_END = accepted_end()
    ROT = rotations()
    acc, new = main_plan()
    for it in acc:
        it["accepted"] = True
    main = [enrich(dict(it, lane=it.get("lane", lane_at(it["b0"])))) for it in acc + new]
    for it in main:
        if it["kind"] == "rotate":
            it["lane"] = f"{it['from_lane']}->{it['to_lane']}"
    lanes = class_lanes(main)
    lanes = {j: [enrich(dict(it)) for it in items] for j, items in lanes.items()}
    rig_acc, rig_tail = rig_main_accepted()
    partners = []
    prev = None
    for it in main:
        b = it["b0"]
        if it["kind"] in ("before", "offscreen"):
            who = None
        elif it["kind"] == "rotate":
            who = "rotation"
        else:
            ln = lane_at(b)
            who = f"lead{ln}"
        if who != prev:
            partners.append({"b0": b, "who": who})
            prev = who
    for k, p in enumerate(partners):
        p["b1"] = partners[k + 1]["b0"] if k + 1 < len(partners) else END
        if p["who"] and p["who"].startswith("lead"):
            ln = int(p["who"][4:])
            p["name"] = LEAD_NAMES[ln]
            p["lane"] = ln
            p["look"] = look(p["who"])
            if p["b1"] > CLONE_FROM:
                p["clone_from"] = max(CLONE_FROM, p["b0"])
    rots = []
    for r in ROT:
        it = next((m for m in main if m["kind"] == "rotate" and abs(m["b0"] - r["release"]) < EPS), None)
        fr = next((m for m in main if m["kind"] == "freeze" and m["b0"] <= r["release"] < m["b1"]), None)
        rots.append(dict(r, answered=bool(it), lanes=it["lane"] if it else None,
                         note=("the floor is frozen: the call goes unanswered" if fr else "")))
    ear = []
    for shot, ref in (("S2.5", None), ("S4.7", "Chorus 1|6|0"), ("S4.7b", "Chorus 1|7|0"), ("S6.9", "Chorus 2|6|0"),
                      ("S7.2", "Verse 3|1|0"), ("S11.8", "Final Chorus|7|0")):
        s = SHOTS[shot]
        bm = beat_at(0.5 * (s["song_start"] + s["song_end"]))
        ln = lane_at(bm)
        lk = look(f"lead{ln}")
        clone = bm >= CLONE_FROM
        ear.append({"shot": shot, "word": ref, "lead": f"lead{ln}",
                    "name": f"the lead clone (on {LEAD_NAMES[ln].split(' ')[0]} {LEAD_NAMES[ln].split(' ')[1]}'s body)"
                    if clone else LEAD_NAMES[ln],
                    "look": "the lead clone (a white donor's face)" if clone else
                    f"{lk['skin']}-skinned ({'a woman' if lk['woman'] else 'a man'}, fig {lk['look_fig']})"})
    ear.append({"shot": "S5.6", "word": "Verse 2|4|0", "lead": "the stranger", "name": "the third dancer",
                "look": "half transparent, no cast look"})
    montage = {"_what": "S11's rotation montage: the canonical solve D has her with lane 1's lead (Partner 3's body, the "
                        "lead clone's face); each slot cuts to the variant D_k with the Follow in lane k, on the same "
                        "counts, so her dance runs on across every cut and only the lead changes",
               "slots": [{"b0": b, "len": n, "b1": b + n, "lane": ln, "lead": f"lead{ln}", "name": LEAD_NAMES[ln],
                          "body": look(f"lead{ln}")} for b, n, ln in MONTAGE],
               "variants": sorted({ln for _, _, ln in MONTAGE}),
               "faces": "open question 17: the class's own faces drifting into the clone (recommended), or clones"}
    shots = {}
    for sid, s in SHOTS.items():
        b0, b1 = beat_at(s["song_start"]), beat_at(s["song_end"])
        dens = next((d for d in floor_by_year()["density"] if d["b"][0] - EPS <= b0 < d["b"][1]), None)
        cur = next((m for m in main if m["b0"] - EPS <= b0 < m["b1"]), None)
        shots[sid] = {"b": [round(b0, 2), round(b1, 2)], "t": [s["song_start"], s["song_end"]], "year": s["year"],
                      "couples": dens["couples"] if dens else None, "clones": b0 >= CLONE_FROM - EPS,
                      "picture": s["cut_list"].get("picture", ""), "overlay": s["cut_list"].get("overlay", ""),
                      "main_at_start": (cur.get("name") or cur["kind"]) if cur else None,
                      "partner": next((p.get("name") for p in partners if p["b0"] - EPS <= b0 < p["b1"]), None),
                      "needs": NEEDS.get(sid, [])}
    doc = (
        "M5 stage 1's whole-song sequence plan (decisions 68): what the class dances from the count-in to the last "
        "freeze, so every shot has the dance it needs. Generated by scripts/m5/sequence_plan.py from its tables: edit "
        "the script, not this file, then rerun it (it checks the plan and rewrites this file). Beats ('b', 'b0', 'b1': "
        "b1 exclusive) are indices into timing/timing_map.json's beat grid, fractional between beats; count 1 is the "
        "chorus's 'One' (bar 19.1); 'count8' is the dancers' count of the 8-count phrase (1-8); times are song time = "
        "video time. 'main' is the Follow's dance with her lead; 'lanes' every lane of the class line (config/world.json "
        "lane_y, -Y to +Y), the lane she dances in taking 'main' (main: true). Patterns are the rig's vocabulary "
        "(blender/dance_steps.PATTERNS) plus SPH, the held sugar push (new); 'counts' is the danced count length (6 or "
        "8), 'len' the beats it takes. Up to beat 96 the plan is the rig's accepted span (bars 5.1-24, round 23 with "
        "round 24's tuck-turn timing: accepted true), checked against config/dance.json and round 23's plan dump; from "
        "96 it is this plan's. The class's new draws use the rig's weights and rules from config/seeds.json main "
        "through streams m5_seq_lane<i>_s1 (to rotation 2) and _s2 (to S8.1). The rig reads none of this yet: "
        "extending it over the song is M5 stage 1's next step (rig_new).")
    return {
        "_doc": doc,
        "generated_by": "scripts/m5/sequence_plan.py",
        "inputs": {"timing_map": "timing/timing_map.json", "master_sha256": TM["audio"]["sha256"],
                   "shot_times": "timing/shot_times.json", "dance": "config/dance.json", "cast": "config/m5_cast.json",
                   "seed": SEEDS["main"], "accepted_class": "renders/m3/dance/chorus1/plan.txt (round 23, embedded)"},
        "song": {"end_beat": END, "music_end_s": TM["events"]["music_end"], "dance_start_beat": START,
                 "accepted_span": {"bars": ["5.1", "24"], "beats": [START, ACC_END], "s": [round(T(START), 3),
                                                                                           round(T(ACC_END), 3)],
                                   "join": {"beat": ACC_END, "bar": bb(ACC_END), "shot": "S4.6a",
                                            "replaces": [f"{x['name']} {x['b0']}" for x in rig_tail[:3]] +
                                            ["main_fill"]}},
                 "sections": [{"name": s["name"], "s": [s["start"], s["end"]], "b": [round(beat_at(s["start"]), 2),
                                                                                    round(beat_at(s["end"]), 2)],
                               "year": s["year"]} for s in TM["sections"]]},
        "vocabulary": {k: {kk: vv for kk, vv in v.items() if kk != "events"} | {"count_beats": v["events"]}
                       for k, v in VOCAB.items()},
        "kinds": KINDS,
        "main": {"follow": "follow3 (fig 17, the Follow, s42)", "items": main},
        "lanes": {str(j): {"lead": look(f"lead{j}") | {"name": LEAD_NAMES[j]},
                           "follows": [{"b0": 0, "follow": f"follow{j}"},
                                       {"b0": ROT[0]["release"], "follow": follows_by_lane(ROT[0]["release"])[j]},
                                       {"b0": ROT[1]["release"], "follow": follows_by_lane(ROT[1]["release"])[j]}],
                           "items": items} for j, items in lanes.items()},
        "partners": partners,
        "rotations": rots,
        "montage": montage,
        "ear_beats": ear,
        "door_scene": door_scene(),
        "stranger": stranger(),
        "looks": looks(),
        "floor": floor_by_year(),
        "solves": solves(),
        "shots": shots,
        "rig_new": rig_new(),
        "tape": {"_what": "human interventions 34, decisions 76: chorus 1 is danced as accepted; the edit makes its count "
                          "cards true with a VHS pause and slow play (screen beat b0-b1 shows the rig's beat rig + (b - "
                          "b0) x speed; speed 0 is the pause). The rig and the rest of the plan don't change; S4.4's cut "
                          "rejoins the floor's own time",
                 "segments": TAPE},
        "alternatives": {
            "chorus1_held_push": {
                "_what": "open question 13: chorus 1's first push as the held sugar push, so S4.2's and S4.3's cards "
                         "are true too. Re-plans the accepted bars 19-24 (a re-solve of chorus 1); joins the plan's "
                         "WHIP 99 unchanged. Not taken: the human chose the tape instead (human interventions 34, "
                         "decisions 76)",
                "items": [enrich(dict(x)) for x in (P("SPH", 72, "S4.1-S4.3: the cards true"),
                                                    K("hold", 82, 1, "'anchored'"),
                                                    P("TUCK", 83, "S4.4 overhead: the sugar tuck"),
                                                    P("SP", 89, "S4.6: back into the push"),
                                                    K("hold", 95, 4, "S4.6a: 'anymore' held"))]},
            "s11_8_whip": {"_what": "open question 15's fallback: WHIP 348 for the ear (proven), SPH's slow push lost", "taken": "question 20, decisions 105 (human interventions 40): now the main plan's",
                           "items": [enrich(dict(x)) for x in (P("WHIP", 348, "S11.8"),
                                                               K("hold", 356, 9, "S12.2-S12.2a"))]}},
    }


# ---------------------------------------------------------------- checks

def item_at(items, b):
    return next((it for it in items if it["b0"] - EPS <= b < it["b1"] - EPS), None)


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def danced_label(items, b, tol=0.4):
    """The danced count nearest beat b (within tol), from whichever pattern dances it: a word sung a little ahead of
    the beat (a pickup) still finds the count it anticipates."""
    best = None
    for it in items:
        if it["kind"] != "pattern" or it["b1"] < b - 1 or it["b0"] > b + 1:
            continue
        for off, lab in VOCAB[it["name"]]["events"]:
            if off >= it["len"] - EPS:
                continue
            d = abs(it["b0"] + off - b)
            if d <= tol and (best is None or d < best[0]):
                best = (d, lab, it)
    return (best[1], best[2]) if best else (None, item_at(items, b))


def windows(items, key):
    out = []
    for it in items:
        if it["kind"] != "pattern":
            continue
        v = VOCAB[it["name"]]
        if key == "ear":
            w = v.get("ear") or (v.get("ear_reel") if it.get("ear") else None)
        else:
            w = v.get(key)
        if w and not it.get("cut_by"):
            out.append((it["b0"] + w[0], it["b0"] + w[1], it))
    return out


# The tape (human interventions 34, decisions 76): chorus 1 is danced as accepted, and the edit makes its count cards
# true. The picture is a tape: a VHS pause on count 2 through "reel me in" (an arrow drawn on of Lead 2 drawing her in),
# play resumed slow for "Sugar on three, push on four" so 3 and 4 land on the words, then at speed, four beats behind,
# for "Five and six"; S4.4's cut rejoins the floor's own time. (screen beat from, to, the rig's beat at "from", speed;
# speed 0 is the pause.) Elsewhere the picture is the rig's own time.
TAPE = [
    dict(b0=73.8, b1=76.0, rig=73.8, speed=0.0, shot="S4.1", what="VHS pause on count 2 through 'reel me in'; the arrow"),
    dict(b0=76.0, b1=80.0, rig=74.0, speed=0.5, shot="S4.2", what="play resumed at her tap, half speed: 3 at the cut on 'Sugar', 4 on 'push'; the 0.2 beat skipped at the cut (animatic review, production log 88)"),
    dict(b0=80.0, b1=84.0, rig=76.0, speed=1.0, shot="S4.3", what="at speed, four beats behind: 5&6 on 'Five and six'"),
]


def rig_beat(plan, b):
    """The rig's beat the picture shows at screen beat b (the plan's tape; the rig's own time elsewhere)."""
    for s in plan.get("tape", {}).get("segments", []):
        if s["b0"] - EPS <= b < s["b1"] - EPS:
            return s["rig"] + (b - s["b0"]) * s["speed"]
    return b


def check_need(plan, sid, need):
    main = plan["main"]["items"]
    s = plan["shots"][sid]
    b0, b1 = s["b"]
    c = need["check"]
    if c == "note":
        return need["expect"], need.get("answer", "")
    if c == "push":
        ov = sum(overlap(b0, b1, it["b0"], it["b1"]) for it in main
                 if it["kind"] == "pattern" and VOCAB[it["name"]]["family"] == "push")
        names = [f"{it['name']} {it['b0']:g}" for it in main if it["kind"] == "pattern" and
                 VOCAB[it["name"]]["family"] == "push" and overlap(b0, b1, it["b0"], it["b1"]) > 0]
        return ("covered" if ov >= 1.5 else "partial" if ov > 0 else "missing"), f"{', '.join(names)} ({ov:.1f} beats)"
    if c == "anchor":
        ov, what = 0.0, []
        for it in main:
            if it["kind"] == "pattern" and it.get("anchor"):
                o = overlap(b0, b1, it["anchor"][0], it["anchor"][1] + 1)
            elif it["kind"] in ("hold", "settle"):
                o = overlap(b0, b1, it["b0"], it["b1"])
            else:
                o = 0
            if o > 0:
                ov += o
                what.append(f"{it.get('name', it['kind'])} {it['b0']:g}")
        return ("covered" if ov >= 1.0 else "partial" if ov > 0 else "missing"), f"{', '.join(what)} ({ov:.1f} beats)"
    if c == "travel":
        ws = [(a, z, it) for a, z, it in windows(main, "travel") if overlap(b0, b1, a, z) > 0]
        ov = sum(overlap(b0, b1, a, z) for a, z, _ in ws)
        return ("covered" if ov >= 1.5 else "partial" if ov > 0 else "missing"), \
            ", ".join(f"{it['name']} {it['b0']:g}" for _, _, it in ws) or "no pass in the shot"
    if c == "turn":
        for a, z, it in windows(main, "turn"):
            half = it["b0"] + VOCAB[it["name"]]["turn"][2]
            if b0 <= half < b1:
                return "covered", f"{it['name']} {it['b0']:g}: her turn {a:.2f}-{z:.2f}, half round {half:.2f}"
        for a, z, it in windows(main, "turn"):
            if overlap(b0, b1, a, z) > 0:
                half = it["b0"] + VOCAB[it["name"]]["turn"][2]
                return "partial", f"{it['name']} {it['b0']:g}: her turn {a:.2f}-{z:.2f}, half round {half:.2f} " \
                                  f"outside the shot ({b0:.2f}-{b1:.2f})"
        return "missing", "no turn"
    if c == "ear":
        wd = beat_at(word(need["word"])["start"]) if need.get("word") else None
        for a, z, it in windows(main, "ear"):
            if overlap(b0, b1, a, z) >= 1.0 and (wd is None or a <= wd <= z):
                return "covered", f"{it['name']} {it['b0']:g}: lips at her ear {a:.2f}-{z:.2f}" + \
                    (f", the word at {wd:.2f}" if wd is not None else "")
        for a, z, it in windows(main, "ear"):
            if overlap(b0, b1, a, z) > 0:
                return "partial", f"{it['name']} {it['b0']:g}: {a:.2f}-{z:.2f}" + \
                    (f", the word at {wd:.2f} outside it" if wd is not None else "")
        return "missing", "no ear position in the shot"
    if c == "cards":
        res, shot_ok, word_ok = [], True, True
        r0, r1 = rig_beat(plan, b0), rig_beat(plan, b1 - 1e-3) + 1e-3     # the rig's beats the shot shows (the tape)
        for lab, ref in need["tokens"]:
            sb = beat_at(word(ref)["start"])
            wb = rig_beat(plan, sb)
            got, it = danced_label(main, wb)
            inshot = any(it2["kind"] == "pattern" and any(lab == l2 and r0 - EPS <= it2["b0"] + off < r1
                                                         for off, l2 in VOCAB[it2["name"]]["events"])
                         for it2 in main)
            word_ok &= got == lab
            shot_ok &= inshot
            res.append(f"'{word(ref)['w']}' {sb:.2f}" + (f" (tape: the rig's {wb:.2f})" if abs(wb - sb) > EPS else "") +
                       f": danced {got or '-'}"
                       f"{'' if got == lab else ' (wants ' + lab + ')'}")
        st = "covered" if word_ok else "partial" if shot_ok else "missing"
        return st, "; ".join(res)
    if c == "rotation":
        it = next((m for m in main if m["kind"] == "rotate" and b0 - EPS <= m["b0"] < b1), None)
        return ("covered", f"release {it['b0']}, lanes {it['lane']}") if it else ("missing", "no rotation")
    if c == "freeze_start":
        it = next((m for m in main if m["kind"] == "freeze" and b0 - EPS <= m["b0"] < b1), None)
        return ("covered", f"freeze from {it['b0']:g} ({it['t0']:.2f} s)") if it else ("missing", "no freeze")
    if c == "frozen":
        ov = sum(overlap(b0, b1, m["b0"], m["b1"]) for m in main if m["kind"] == "freeze")
        return ("covered" if ov >= 0.8 * (b1 - b0) else "partial" if ov else "missing"), f"{ov:.1f} of {b1 - b0:.1f} beats"
    if c == "hands_taken":
        # the hands are taken over the 1.6 to 0.6 beats before the pattern after a rotation's walk or a settle
        takes = [(m["b1"] - 1.6, m["b1"] - 0.6) for m in main if m["kind"] in ("rotate", "settle")]
        for a, z in takes:
            if overlap(b0, b1, a, z) > 0:
                return "covered", f"the hands taken over {a:.1f}-{z:.1f}"
        prev = [(a, z) for a, z in takes if z <= b0 + EPS]
        if prev:
            a, z = prev[-1]
            return "partial", f"the hands were taken over {a:.1f}-{z:.1f}, before the shot ({b0:.1f})"
        return "missing", ""
    if c == "hands_joined":
        ok = all((it := item_at(main, b)) is not None and it["kind"] in ("pattern", "hold", "freeze", "settle", "starter")
                 for b in np.arange(b0, b1, 0.25))
        return ("covered" if ok else "partial"), "connected through the shot" if ok else "not connected throughout"
    if c == "montage":
        sl = [x for x in plan["montage"]["slots"] if overlap(b0, b1, x["b0"], x["b1"]) > 0]
        lanes_ = [x["lane"] for x in sl]
        ok = sl and all(x["len"] <= 4 for x in sl) and len(set(lanes_)) == len(lanes_)
        return ("covered" if ok else "missing"), "lanes " + ", ".join(map(str, lanes_))
    if c in ("unison", "class_push"):
        bad = []
        for j, ld in plan["lanes"].items():
            for b in np.arange(b0, b1, 0.5):
                it = item_at(ld["items"], b)
                if c == "unison" and not (it and (it.get("sync") or it.get("main"))):
                    bad.append(j)
                    break
                if c == "class_push" and it and not it.get("main") and not (
                        it["kind"] == "pattern" and VOCAB[it["name"]]["family"] == "push"):
                    bad.append(j)
                    break
        return ("covered" if not bad else "partial"), ("every lane" if not bad else f"lanes {', '.join(bad)} not")
    if c == "clones":
        return ("covered" if b0 >= CLONE_FROM - EPS else "missing"), f"clones from {CLONE_FROM:g}"
    if c == "partner":
        bm = 0.5 * (b0 + b1)
        p = next((p for p in plan["partners"] if p["b0"] - EPS <= bm < p["b1"]), None)
        ok = p and p["who"] == need["name"]
        return ("covered" if ok else "missing"), (p.get("name") or str(p["who"])) if p else "nobody"
    raise SystemExit(f"{sid}: unknown check {c}")


def check(plan):
    fails, warns, notes = [], [], []
    main = plan["main"]["items"]
    end = plan["song"]["end_beat"]
    # tiling and counts, per timeline
    for label, items in [("main", main)] + [(f"lane {j}", ld["items"]) for j, ld in plan["lanes"].items()]:
        b = 0.0
        for it in items:
            if abs(it["b0"] - b) > EPS:
                fails.append(f"{label}: {'gap' if it['b0'] > b else 'overlap'} at {b:g}-{it['b0']:g} "
                             f"({it.get('name', it['kind'])})")
            if it["kind"] == "pattern":
                if abs(it["b0"] - round(it["b0"])) > EPS:
                    fails.append(f"{label}: {it['name']} at {it['b0']} doesn't start on a beat")
                want = LEN[it["name"]]
                if not it.get("cut_by") and abs(it["len"] - want) > EPS:
                    fails.append(f"{label}: {it['name']} {it['b0']} is {it['len']} beats, wants {want}")
                if it.get("cut_by") and not it["len"] < want:
                    fails.append(f"{label}: {it['name']} {it['b0']} cut but not shorter")
                if VOCAB[it["name"]]["counts"] not in (6, 8):
                    fails.append(f"{label}: {it['name']} has {VOCAB[it['name']]['counts']} counts")
            if it["len"] <= 0:
                fails.append(f"{label}: {it.get('name', it['kind'])} at {it['b0']} has no length")
            b = it["b0"] + it["len"]
        if abs(b - end) > 1e-3:
            fails.append(f"{label}: ends at {b:g}, the song at {end:g}")
    # the accepted span
    rig_acc, _ = rig_main_accepted()
    mine = [it for it in main if it["b0"] < plan["song"]["accepted_span"]["beats"][1] - EPS]
    if [(a["kind"], a.get("name"), a["b0"], a["len"]) for a in rig_acc] != \
            [(a["kind"], a.get("name"), a["b0"], a["len"]) for a in mine]:
        fails.append("the main couple's plan before 96 differs from config/dance.json's accepted sequence")
    if any(not it.get("accepted") for it in mine):
        fails.append("an item before 96 isn't marked accepted")
    acc = parse_class(ACCEPTED_CLASS_TXT)
    if PLAN_TXT.exists():
        live = parse_class(PLAN_TXT.read_text())       # from round 25 the dump runs on from the plan: compare before it
        if class_before(live, ACC_END) != class_before(acc, ACC_END):
            warns.append(f"{PLAN_TXT.relative_to(ROOT)} differs from the embedded round 23 copy: the rig's draws "
                         "changed; update ACCEPTED_CLASS_TXT and rebuild")
    else:
        notes.append(f"{PLAN_TXT.relative_to(ROOT)} not found: the embedded round 23 copy is used")
    acc_end = plan["song"]["accepted_span"]["beats"][1]
    for j, ld in plan["lanes"].items():
        j = int(j)
        got = [(it["name"], it["b0"]) for it in ld["items"]
               if it["kind"] == "pattern" and it.get("accepted") and not it.get("main")]
        want = []
        if j != DANCE["main_lane_start"]:      # segment 0 is the lane's own unless the Follow is in it
            names = acc[j][0][1]
            b = ROT[0]["release"] - sum(LEN[n] for n in names)
            for n in names:
                want.append((n, b))
                b += LEN[n]
        if j != 2:                              # segment 1 likewise (the Follow is in lane 2)
            b = acc[j][1][0]
            for n in acc[j][1][1]:
                if b >= acc_end:
                    break
                want.append((n, b))
                b += LEN[n]
        if got != want:
            fails.append(f"lane {j}: the accepted patterns differ from round 23's ({got} vs {want})")
    # rotation parity: every follow at the +X end at each rotation (an even number of passes in the segment)
    for j, ld in plan["lanes"].items():
        for k, r in enumerate(plan["rotations"][:2]):
            lo = START if k == 0 else plan["rotations"][k - 1]["release"]
            sw = sum(VOCAB[it["name"]]["switch"] for it in ld["items"]
                     if it["kind"] == "pattern" and lo <= it["b0"] < r["release"])
            walked = any(it["kind"] == "walk_off" and lo <= it["b0"] < r["release"] for it in ld["items"])
            if sw % 2 and not walked:
                fails.append(f"lane {j}: {sw} passes before rotation {k + 1}: its follow at the -X end")
    # rotations: each call answered or frozen
    for r in plan["rotations"]:
        if not r["answered"] and not r["note"]:
            fails.append(f"rotation call {r['k']} at {r['call_s']} s neither danced nor frozen")
    # partners: Lead 1 then Lead 2 then Partner 3, changing at the releases
    seq = [p["who"] for p in plan["partners"] if p["who"] and p["who"].startswith("lead")]
    if seq[:3] != ["lead3", "lead2", "lead1"]:
        fails.append(f"the Follow's partners run {seq}")
    # the ear beats spread across looks (decisions 70)
    by = {}
    for e in plan["ear_beats"]:
        by.setdefault(e["name"], []).append(e["shot"])
    for nm, ss in by.items():
        if len(ss) > 2:
            fails.append(f"{nm} has {len(ss)} ear beats ({', '.join(ss)})")
        elif len(ss) == 2:
            notes.append(f"{nm} has two ear beats ({', '.join(ss)})")
    dark = sum(1 for e in plan["ear_beats"] if e["look"].startswith("dark"))
    light = sum(1 for e in plan["ear_beats"] if e["look"].startswith("light") or "white" in e["look"])
    if dark > light:
        fails.append(f"the ear beats lean dark-skinned: {dark} against {light}")
    p4 = plan["lanes"]["0"]["lead"]
    if p4["skin"] != "light":
        fails.append("Partner 4 (S7.3's box) isn't white (decisions 70)")
    l4 = plan["lanes"]["4"]["lead"]
    if not l4["woman"]:
        fails.append("lane 4's lead isn't a woman (decisions 44)")
    if plan["lanes"]["3"]["lead"]["skin"] != plan["lanes"]["2"]["lead"]["skin"]:
        fails.append("Lead 1 and Lead 2 don't look alike (S3)")
    # the montage: through every lane
    lanes_seen = set(plan["montage"]["variants"]) | {1}
    if lanes_seen != set(range(7)):
        fails.append(f"the montage misses lanes {sorted(set(range(7)) - lanes_seen)}")
    # shots: every one in shot_times has needs, each covered or flagged as expected
    results = {}
    for sid in SHOTS:
        needs = plan["shots"][sid]["needs"]
        if not needs:
            fails.append(f"{sid}: no need listed")
            continue
        rs = []
        for n in needs:
            st, det = check_need(plan, sid, n)
            exp = n["expect"]
            if n["check"] == "note":
                final = exp
            elif st == "covered":
                final = "covered"
                if exp != "covered":
                    notes.append(f"{sid}: {n['what']}: covered, better than the expected {exp}")
            elif exp == "flagged":
                final = "flagged"            # a known miss, put to the human
            elif st == "missing" or STATUS_RANK[st] > STATUS_RANK[exp]:
                fails.append(f"{sid}: {n['what']}: {st} (expected {exp}): {det}")
                final = st
            else:
                final = st
            rs.append({"what": n["what"], "status": final, "check": n["check"], "detail": det,
                       "answer": n.get("answer", "")})
        results[sid] = rs
    return fails, warns, notes, results


# ---------------------------------------------------------------- summary

def phrase_report(main):
    rows = []
    for it in main:
        if it["kind"] != "pattern" or it.get("accepted"):
            continue
        a = it.get("anchor")
        rows.append((it["name"], it["b0"], it["count8"], a, it.get("anchor_end_count8")))
    on1 = sum(1 for r in rows if r[2] == 1)
    end8 = sum(1 for r in rows if r[4] in (8, 4))
    eights = [r for r in rows if VOCAB[r[0]]["counts"] == 8]
    e_on1 = sum(1 for r in eights if r[2] == 1)
    return rows, on1, end8, len(eights), e_on1


HITS = [("chorus 1 'One'", 72), ("verse 2", 120), ("rotation 2's release", 150), ("chorus 2 'One'", 168),
        ("verse 3", 200), ("verse 4 ('Same face')", 223), ("breakdown", 248), ("the lights cut ('stopped')", 266.47),
        ("the break", None), ("the bridge", 288), ("final chorus 'One'", 312), ("outro 'Sugar'", 352)]


def summary(plan, fails, warns, notes, results):
    main = plan["main"]["items"]
    print(f"M5 sequence plan: {len(main)} main items, beats 0-{plan['song']['end_beat']:g} "
          f"(music end {plan['song']['music_end_s']} s); accepted span {plan['song']['accepted_span']['beats']} "
          f"joined at beat {plan['song']['accepted_span']['join']['beat']} ({plan['song']['accepted_span']['join']['bar']}, "
          f"S4.6a); replaces config main_seg1's tail {plan['song']['accepted_span']['join']['replaces']}")
    print("\nthe main couple from the join:")
    for it in main:
        if it.get("accepted"):
            continue
        nm = it.get("name", it["kind"])
        extra = f" anchor {it['anchor'][0]}-{it['anchor'][1]} (c{it['anchor_end_count8']})" if it.get("anchor") else ""
        print(f"  {it['b0']:>6g}-{it['b1']:<7g} {it['bar']:>9s} c{it['count8']} {nm:9s}{' NEW' if it.get('new') else ''}"
              f"{extra}  lane {it['lane']}")
    rows, on1, end8, n8, e_on1 = phrase_report(main)
    print(f"\nphrasing (new patterns): {len(rows)} patterns, {on1} start on a phrase's 1; {n8} eight-counts, {e_on1} on a "
          f"phrase's 1; {end8} anchors end on a 4 or an 8")
    for nm, b in HITS:
        if b is None:
            b = beat_at(TM["events"]["break_drop"])
        lab, it = danced_label(main, b, tol=0.5)
        it = it or item_at(main, b)
        print(f"  hit {nm:28s} beat {b:7.2f}: {it.get('name', it['kind']) if it else '-'} "
              f"{('count ' + lab) if lab else ''}")
    print("\npartners:")
    for p in plan["partners"]:
        print(f"  {p['b0']:>6g}-{p['b1']:<7g} {p.get('name') or p['who'] or 'off screen / before'}"
              + (f" (the lead clone's face from {p['clone_from']:g})" if p.get("clone_from") else ""))
    print("rotations: " + "; ".join(f"call {r['call_s']} s -> release {r['release']}"
                                    f"{' lanes ' + r['lanes'] if r['lanes'] else ''}{' (' + r['note'] + ')' if r['note'] else ''}"
                                    for r in plan["rotations"]))
    print("montage: " + ", ".join(f"{s['b0']}:{s['lane']}" for s in plan["montage"]["slots"]))
    print("ear beats: " + "; ".join(f"{e['shot']} {e['name']} ({e['look']})" for e in plan["ear_beats"]))
    whips = [it["b0"] for it in main if it.get("name") == "WHIP" and not it.get("accepted")]
    cls_whips = sum(1 for j, ld in plan["lanes"].items() for it in ld["items"]
                    if it.get("name") == "WHIP" and not it.get("accepted") and not it.get("main") and not it.get("sync"))
    print(f"new whips: the main couple {len(whips)} ({', '.join(map(str, whips))}), the class's draws {cls_whips}")
    st = {}
    for sid, rs in results.items():
        worst = max((r["status"] for r in rs), key=lambda x: STATUS_RANK[x])
        st.setdefault(worst, []).append(sid)
    print(f"\nshots: {len(results)} (" + ", ".join(f"{k} {len(v)}" for k, v in sorted(st.items(), key=lambda x: STATUS_RANK[x[0]])) + ")")
    for k in ("partial", "flagged"):
        for sid in st.get(k, []):
            r = next(r for r in results[sid] if r["status"] == k)
            print(f"  {k:8s} {sid:7s} {r['what']}: {r['detail'] or r['answer']}"[:200])
    print("count cards:")
    for sid in ("S4.1", "S4.2", "S4.3", "S6.3", "S6.4", "S6.5", "S11.1", "S11.2", "S11.3"):
        r = next(r for r in results[sid] if r["check"] == "cards")
        print(f"  {sid:6s} {r['status']:8s} {r['detail']}")
    for w in warns:
        print("WARN", w)
    for n in notes:
        print("note", n)
    print(f"\nCHECK {'FAILED' if fails else 'PASSED'}" + (":" if fails else ""))
    for f in fails:
        print("  FAIL", f)


# ---------------------------------------------------------------- the sheet

def sheet(plan, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    FAM = {"push": "#257de0", "pass": "#00b894", "turn": "#f47230", "whip": "#f47230"}
    KIND = {"hold": "#dcdcdc", "starter": "#dcdcdc", "settle": "#dcdcdc", "wait": "#dcdcdc", "rotate": "#a8a8a8",
            "walk_off": "#a8a8a8", "exit": "#a8a8a8", "freeze": "#4a4a4a", "offscreen": "#ffffff", "before": "#ffffff"}
    main = plan["main"]["items"]
    strips = [(0, 67), (67, 134), (134, 201), (201, 268)]
    rows = ["section", "shots", "needs", "Follow", "partner"] + [f"lane {j}" for j in range(7)] + ["floor"]
    H = {"section": 0.55, "shots": 0.75, "needs": 0.45, "Follow": 0.9, "partner": 0.55, "floor": 0.75}
    rh = [H.get(r, 0.5) for r in rows]
    tot = sum(rh)
    fig = plt.figure(figsize=(30, 4 * (tot * 0.62) + 2.2), dpi=130)
    fig.patch.set_facecolor("white")
    top = 0.935
    fig.text(0.012, 0.988, "Sugar Push: M5 whole-song sequence plan (config/m5_sequence.json)", fontsize=20,
             color=INK, weight="bold", va="top")
    fig.text(0.012, 0.972, "Song time across (s). Blocks are what each couple dances; names on the blocks. Hatched: "
             "new for the rig. Thick outline: the Follow in that lane. Dashed lines: 'Rotate!' calls. Beats 16-95 are the "
             "rig's accepted span (round 23/24); the plan joins it at beat 96 (63.86 s).", fontsize=11.5, color=INK2,
             va="top")
    lx = 0.012
    for k, (lab, col, hatch, ec) in enumerate([("sugar push (SP, XSP, SPH)", FAM["push"], None, None),
                                                ("pass (LSP, UAP, XLSP)", FAM["pass"], None, None),
                                                ("turn or whip (TUCK, SPIN, WHIP)", FAM["turn"], None, None),
                                                ("in place (hold, starter, wait)", "#dcdcdc", None, None),
                                                ("walk (rotation, off the floor, exit)", "#a8a8a8", None, None),
                                                ("frozen", "#4a4a4a", None, None),
                                                ("new for the rig", "#ffffff", "////", INK)]):
        x = lx + k * 0.135
        fig.add_artist(Rectangle((x, 0.947), 0.012, 0.008, transform=fig.transFigure, facecolor=col,
                                 hatch=hatch, edgecolor=ec or "#bbbbbb", lw=0.8))
        fig.text(x + 0.015, 0.951, lab, fontsize=11, color=INK, va="center")
    strip_h = (top - 0.045) / len(strips)
    rot_calls = [r["call_s"] for r in plan["rotations"]]
    for si, (s0, s1) in enumerate(strips):
        ax = fig.add_axes([0.075, top - (si + 1) * strip_h + 0.012, 0.915, strip_h - 0.022])
        ax.set_xlim(s0, s1)
        ax.set_ylim(tot, 0)
        ax.set_yticks([])
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(INK2)
        ax.tick_params(axis="x", colors=INK2, labelsize=10)
        ax.set_xticks([x for x in range(int(s0 // 5 * 5), int(s1) + 1, 5) if s0 <= x <= s1])
        ax.set_xlim(s0, s1)
        y = {}
        acc_y = 0
        for r, h in zip(rows, rh):
            y[r] = (acc_y, h)
            acc_y += h
            ax.axhline(acc_y, color=GRID, lw=0.6, zorder=0)
            ax.text(s0 - (s1 - s0) * 0.004, acc_y - h / 2, r if not r.startswith("lane") else
                    f"{r} · {plan['lanes'][r.split()[1]]['lead']['name'].split(' (')[0]}",
                    ha="right", va="center", fontsize=9.5, color=INK, clip_on=False)
        for c in rot_calls:
            if s0 <= c <= s1:
                ax.axvline(c, color=INK, lw=1.0, ls=(0, (4, 3)), zorder=5)
                ax.text(c + 0.15, 0.08, "Rotate!", fontsize=9, color=INK, va="top", zorder=6)

        def block(row, t0, t1, fc, label="", hatch=None, ec="white", lw=0.8, tc=INK, fs=8.5, pad=0.06):
            yy, hh = y[row]
            if t1 < s0 or t0 > s1:
                return
            ax.add_patch(Rectangle((t0, yy + pad), t1 - t0, hh - 2 * pad, facecolor=fc, edgecolor=ec, lw=lw,
                                   hatch=hatch, zorder=2))
            if label and (min(t1, s1) - max(t0, s0)) > 0.9:
                box = dict(facecolor=fc if fc != "none" else "white", edgecolor="none", pad=1.2) if hatch else None
                ax.text(0.5 * (max(t0, s0) + min(t1, s1)), yy + hh / 2, label, ha="center", va="center", fontsize=fs,
                        color=tc, zorder=3, clip_on=True, bbox=box)

        def item_block(row, it, outline=False):
            if it["kind"] == "pattern":
                fc = FAM[VOCAB[it["name"]]["family"]]
                lab = it["name"] + (" + his lean to her ear" if it.get("ear") else "")
            else:
                fc = KIND.get(it["kind"], "#ffffff")
                lab = {"hold": "hold", "starter": "start", "settle": "", "wait": "", "rotate": "rotate",
                       "walk_off": "off the floor and back", "exit": "exit with the box", "freeze": "frozen",
                       "offscreen": "off screen", "before": "in position (count-in)"}.get(it["kind"], it["kind"])
            tc = "white" if it["kind"] == "freeze" else INK
            ec = INK if outline else ("#bbbbbb" if fc == "#ffffff" else "white")
            block(row, it["t0"], it["t1"], fc, lab, hatch="////" if it.get("new") else None, ec=ec,
                  lw=2.0 if outline else 0.8, tc=tc)

        for s in plan["song"]["sections"]:
            block("section", s["s"][0], s["s"][1], "#f3f3f3", f"{s['name']} · {s['year']}", ec="#cfcfcf", fs=9.5)
        for k, (sid, s) in enumerate(plan["shots"].items()):
            nofl = any(n["check"] == "note" and n["expect"] in ("no_floor", "off_clock") for n in s["needs"])
            block("shots", s["t"][0], s["t"][1], "#fafafa" if nofl else ("#e9e9e9" if k % 2 else "#f5f5f5"), sid,
                  hatch="...." if nofl else None, ec="#c8c8c8", fs=8.3)
            tags = []
            for n in s["needs"]:
                c = n["check"]
                tags.append({"ear": "ear", "turn": "turn", "travel": "travel", "rotation": "ROT", "freeze_start": "freeze",
                             "montage": "montage", "unison": "unison", "class_push": "all SP"}.get(c, ""))
                if c == "cards":
                    tags.append({"1": "1,2", "3": "3·4", "5": "5&6"}[n["tokens"][0][0]])
            if sid == "S7.3":
                tags.append("box")
            if sid in ("S5.1",):
                tags.append("stranger")
            if any(n["expect"] == "off_clock" for n in s["needs"]):
                tags.append("door")
            tags = [t for t in dict.fromkeys(tags) if t]
            if tags:
                yy, hh = y["needs"]
                ax.text(0.5 * (s["t"][0] + s["t"][1]), yy + hh / 2, " ".join(tags), ha="center", va="center",
                        fontsize=7.8, color=INK, clip_on=True)
        for it in main:
            item_block("Follow", it)
        for p in plan["partners"]:
            if not p["who"]:
                continue
            lab = p.get("name", p["who"]).split(" '")[0]
            if p.get("clone_from"):
                lab += f" (lane {p['lane']})"
            block("partner", T(p["b0"]), T(p["b1"]), "#f7f7f7" if p["who"] != "rotation" else "#ffffff",
                  lab if p["who"] != "rotation" else "", ec="#bdbdbd", fs=9)
            if p.get("clone_from"):
                block("partner", T(p["clone_from"]), T(p["b1"]), "none", "", hatch="xx", ec="#9a9a9a", lw=0.0)
        for slot in plan["montage"]["slots"]:
            block("partner", T(slot["b0"]), T(slot["b1"]), "#ffffff", f"L{slot['lane']}", ec=INK, lw=1.0, fs=8)
        for j in range(7):
            for it in plan["lanes"][str(j)]["items"]:
                item_block(f"lane {j}", it, outline=bool(it.get("main")))
        for d in plan["floor"]["density"]:
            lab = f"{d['year']}: {d['couples']} couples" + (" · clones" if d.get("clones") else "")
            if d["couples"] == 0:
                lab = "no floor in frame"
            block("floor", T(d["b"][0]), T(d["b"][1]), "#f7f7f7", lab, hatch="xx" if d.get("clones") else None,
                  ec="#bdbdbd", fs=9)
    fig.text(0.012, 0.016, "Rows: the song's sections and year; the shots (dotted: no floor in frame, or the S5 door "
             "scene on its own clock); the need each shot puts on the dance; the Follow's dance; her partner (crossed: "
             "the lead clone's face; boxed L<n>: the S11 montage cutting to the Follow in lane n);", fontsize=10.5,
             color=INK2)
    fig.text(0.012, 0.005, "each lane of the class line (lane 0 at -Y) with its lead named; the floor by year (crossed: "
             "clones). Generated by scripts/m5/sequence_plan.py --sheet.", fontsize=10.5, color=INK2)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130, pil_kwargs={"quality": 90})
    plt.close(fig)
    print(f"sheet: {path.relative_to(ROOT)}")


# ---------------------------------------------------------------- main

def main():
    global ACC_END, ROT
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="check config/m5_sequence.json as it stands")
    ap.add_argument("--sheet", action="store_true", help="also draw review/m5_sequence.jpg")
    a = ap.parse_args()
    if a.check:
        ACC_END = accepted_end()
        ROT = rotations()
        plan = json.loads(OUT.read_text())
    else:
        plan = build()
    fails, warns, notes, results = check(plan)
    for sid, rs in results.items():
        plan["shots"][sid]["status"] = rs
    plan["checks"] = {"passed": not fails, "fails": fails, "warnings": warns, "notes": notes,
                      "shots_by_status": {k: sorted(s for s, rs in results.items()
                                                    if max((r["status"] for r in rs), key=lambda x: STATUS_RANK[x]) == k)
                                          for k in ("covered", "no_floor", "off_clock", "not_rig", "partial", "flagged")}}
    if not a.check:
        OUT.write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {OUT.relative_to(ROOT)}")
    summary(plan, fails, warns, notes, results)
    if a.sheet:
        sheet(plan, SHEET)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
