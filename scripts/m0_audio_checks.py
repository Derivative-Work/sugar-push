"""M0 audio checks on the imported Sugar Push audio (CPU only).

1. Edit map: where each stretch of the draft mix comes from in Suno's take (the post-filtered take, which keeps the
   take's timing), by cross-correlating onset envelopes in 4 s windows.
2. What the draft was mixed from: the draft against the sum of the 13 Logic stems (sample-aligned least squares),
   and against the post-filtered take at the mapped offsets.
3. Activity of the instructor and phone stems (where they sound), and the silences in the draft.
4. Tempo from the drums stem (librosa beat tracker) and a beat-interval histogram.

Usage: .venv/bin/python -I scripts/m0_audio_checks.py [--out timing/m0_audio_checks.json]
"""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
HOP = 480  # 10 ms envelope frames


def load(p, mono=True):
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    assert sr == SR, (p, sr)
    return x.mean(1) if mono else x


def env(x):
    """Onset-strength-like envelope: positive log-energy flux per 10 ms frame."""
    n = len(x) // HOP
    e = np.sqrt((x[: n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-10)
    le = np.log(e + 1e-4)
    d = np.maximum(np.diff(le, prepend=le[0]), 0)
    return (d - d.mean()) / (d.std() + 1e-9)


def activity(x, thr_db=-50.0, min_gap=0.4):
    """Spans (s) where the 10 ms RMS is above thr_db dBFS, gaps shorter than min_gap merged."""
    n = len(x) // HOP
    r = 20 * np.log10(np.sqrt((x[: n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-12)
    on = r > thr_db
    spans, start = [], None
    for i, v in enumerate(on):
        if v and start is None:
            start = i
        if not v and start is not None:
            spans.append([start, i])
            start = None
    if start is not None:
        spans.append([start, n])
    merged = []
    for s, e in spans:
        if merged and (s - merged[-1][1]) * HOP / SR < min_gap:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return [[round(s * HOP / SR, 2), round(e * HOP / SR, 2), round(float(r[s:e].max()), 1)] for s, e in merged]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="timing/m0_audio_checks.json")
    a = ap.parse_args()
    out = {}

    draft = load(ROOT / "audio/track/sugar-push-draft.wav")
    take = load(ROOT / "audio/postfilter/sugar-push-deslopped.wav")
    stems_dir = ROOT / "audio/stems"
    stems = {p.stem: load(p) for p in sorted(stems_dir.glob("*.aif"))}
    out["durations_s"] = {"draft": len(draft) / SR, "postfiltered_take": len(take) / SR,
                          **{k: len(v) / SR for k, v in stems.items()}}

    # 1. Edit map (4 s windows, 1 s hop; lags searched over +-12 s)
    ed, et = env(draft), env(take)
    W, STEP, MAXL = 400, 100, 1200
    rows = []
    for s in range(0, len(ed) - W, STEP):
        seg = ed[s: s + W]
        best = (-2.0, 0)
        for lag in range(-MAXL, MAXL + 1, 1):
            t0 = s + lag
            if t0 < 0 or t0 + W > len(et):
                continue
            bb = et[t0: t0 + W]
            cc = float(np.dot(seg - seg.mean(), bb - bb.mean()) / (seg.std() * bb.std() * W + 1e-9))
            if cc > best[0]:
                best = (cc, lag)
        rows.append({"draft_s": s / 100, "take_minus_draft_s": best[1] / 100, "corr": round(best[0], 3)})
    out["edit_map_windows"] = rows
    # collapse into runs of a constant offset (corr >= 0.5)
    runs = []
    for r in rows:
        if r["corr"] < 0.5:
            continue
        if runs and abs(runs[-1]["offset_s"] - r["take_minus_draft_s"]) <= 0.02:
            runs[-1]["draft_end_s"] = r["draft_s"] + 4
            runs[-1]["n"] += 1
        else:
            runs.append({"draft_start_s": r["draft_s"], "draft_end_s": r["draft_s"] + 4,
                         "offset_s": r["take_minus_draft_s"], "n": 1})
    out["edit_map_runs"] = [r for r in runs if r["n"] >= 2]

    # refine each run's offset to the sample on the waveforms
    for r in out["edit_map_runs"]:
        s = int((r["draft_start_s"] + 1) * SR)
        e = int((r["draft_end_s"] - 1) * SR)
        e = min(e, s + 20 * SR)
        o = int(round(r["offset_s"] * SR))
        seg = draft[s:e]
        best = (-2.0, 0)
        for d in range(-600, 601):
            t0 = s + o + d
            if t0 < 0 or t0 + len(seg) > len(take):
                continue
            bb = take[t0: t0 + len(seg)]
            cc = float(np.dot(seg, bb) / (np.linalg.norm(seg) * np.linalg.norm(bb) + 1e-9))
            if cc > best[0]:
                best = (cc, d)
        r["offset_samples"] = o + best[1]
        r["offset_s_exact"] = round((o + best[1]) / SR, 5)
        r["waveform_corr"] = round(best[0], 4)

    # 2. Draft vs sum of stems (sample-aligned): least-squares gain and residual
    n = min(len(draft), *(len(v) for v in stems.values()))
    ssum = np.zeros(n, np.float32)
    for v in stems.values():
        ssum[: len(v)] += v[:n] if len(v) >= n else np.pad(v, (0, n - len(v)))
    g = float(np.dot(draft[:n], ssum) / np.dot(ssum, ssum))
    res = draft[:n] - g * ssum
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)  # noqa: E731
    out["draft_vs_stem_sum"] = {"gain": round(g, 4), "draft_rms_db": round(db(draft[:n]), 2),
                                "residual_db_rel": round(db(res) - db(draft[:n]), 2)}
    # per-2 s window residual, worst windows
    win = 2 * SR
    wres = []
    for s in range(0, n - win, win):
        d0 = db(draft[s: s + win])
        if d0 < -60:
            continue
        wres.append((round(db(res[s: s + win]) - d0, 1), s / SR))
    wres.sort(reverse=True)
    out["draft_vs_stem_sum"]["worst_2s_windows"] = [{"t_s": t, "residual_db_rel": r} for r, t in wres[:8]]
    out["draft_vs_stem_sum"]["median_window_residual_db_rel"] = float(np.median([r for r, _ in wres]))

    # 3. Activity of the added stems; silences in the draft
    for k in stems:
        if k.startswith("Instructor") or k == "Phone":
            out[f"activity_{k}"] = activity(stems[k], -50.0, 0.4)
    n10 = len(draft) // HOP
    r10 = 20 * np.log10(np.sqrt((draft[: n10 * HOP].reshape(n10, HOP) ** 2).mean(1)) + 1e-12)
    quiet, st = [], None
    for i, v in enumerate(r10 < -60):
        if v and st is None:
            st = i
        if not v and st is not None:
            if (i - st) * HOP / SR >= 0.25:
                quiet.append([round(st * HOP / SR, 2), round(i * HOP / SR, 2)])
            st = None
    if st is not None and (n10 - st) * HOP / SR >= 0.25:
        quiet.append([round(st * HOP / SR, 2), round(n10 * HOP / SR, 2)])
    out["draft_silences_below_-60dB_over_0.25s"] = quiet
    # the same with the instructor and phone removed (the music's own silences)
    music = np.zeros(n, np.float32)
    for k, v in stems.items():
        if not (k.startswith("Instructor") or k == "Phone"):
            music += v[:n]
    r10m = 20 * np.log10(np.sqrt((music[: (n // HOP) * HOP].reshape(-1, HOP) ** 2).mean(1)) + 1e-12)
    quiet, st = [], None
    for i, v in enumerate(r10m < -60):
        if v and st is None:
            st = i
        if not v and st is not None:
            if (i - st) * HOP / SR >= 0.25:
                quiet.append([round(st * HOP / SR, 2), round(i * HOP / SR, 2)])
            st = None
    out["music_stems_silences_below_-60dB_over_0.25s"] = quiet

    # 4. Tempo from the drums stem
    drums = stems.get("2 Drums")
    y = librosa.resample(drums, orig_sr=SR, target_sr=22050)
    tempo, beats = librosa.beat.beat_track(y=y, sr=22050, units="time", start_bpm=92)
    ibi = np.diff(beats)
    out["tempo_drums"] = {"librosa_bpm": round(float(np.atleast_1d(tempo)[0]), 2),
                          "median_ibi_bpm": round(60 / float(np.median(ibi)), 2),
                          "n_beats": int(len(beats)), "first_beat_s": round(float(beats[0]), 3),
                          "last_beat_s": round(float(beats[-1]), 3)}
    out["beats_drums_s"] = [round(float(b), 3) for b in beats]

    Path(ROOT / a.out).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / a.out).write_text(json.dumps(out, indent=1, default=float))
    show = {k: v for k, v in out.items() if k not in ("edit_map_windows", "beats_drums_s")}
    print(json.dumps(show, indent=1, default=float))


if __name__ == "__main__":
    main()
