"""M1 spot checks: listening clips from the draft and a second WhisperX pass on short windows of the vocals.

The full-stem transcripts (timing/whisper_{lead,backing}.json) miss or mishear a few lines that matter to the video and
the fact card. Each window here is cut from the draft (for the human's listen, audio/check/<name>.wav) and from the
lead + backing stems summed (transcribed alone, so Whisper has no earlier context to lean on).
Usage: NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python scripts/m1_spot_checks.py  ->  timing/m1_spot_checks.json
"""
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import whisperx

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
# name: (start s, end s, what the brief has there)
WINDOWS = {
    "v1_tapes": (12.5, 19.5, "Free little dance, free little dance, / All you wanted was the tapes."),
    "ch1_whispers": (64.0, 79.0, "I don't leave anymore. / [Low whisper] Cancel anytime. (once)"),
    "ch2_whisper": (124.0, 134.0, "I don't leave anymore. / [Low whisper] Cancel anytime."),
    "breakdown_march": (160.0, 168.0, "Never had a name of its own. / March, twelve strangers in L.A."),
    "breakdown_end": (179.0, 188.0, "And we all held hands in the dark, / Nobody let go."),
    "bridge_whisper": (202.0, 212.0, "Foot going one, two... / [Low whisper] They all come back."),
    "final_whisper": (225.0, 238.0, "Don't leave, don't leave anymore. / [Low whisper] Cancel anytime."),
    "outro": (234.0, 254.0, "Sugar... push. Sugar... push. / The faces change, the hands don't..."),
    # second pass (M2): the first pass clamped the chorus 2 and bridge whispers to their windows' starts, where the
    # lead is singing other words; these windows are the gaps the stems' levels point to (production log 5)
    "ch2_whisper_gap": (130.4, 133.3, "[Low whisper] Cancel anytime."),
    "bridge_whisper_gap": (206.6, 209.1, "[Low whisper] They all come back."),
    "final_backing_whisper": (225.6, 229.6, "(lead) Don't leave, don't leave anymore. (backing: a whisper?)"),
    "outro_sugar_push": (235.8, 241.9, "Sugar... push. Sugar... push. (very quiet: human interventions 7)"),
}


def load(p):
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    assert sr == SR
    return x


def main():
    draft = load(ROOT / "audio/track/sugar-push-draft.wav")
    lead = load(ROOT / "audio/stems/0 Lead Vocals.aif")
    back = load(ROOT / "audio/stems/1 Backing Vocals.aif")
    n = min(len(lead), len(back))
    vox = (lead[:n] + back[:n]).mean(1)
    check = ROOT / "audio/check"
    check.mkdir(parents=True, exist_ok=True)
    model = whisperx.load_model("large-v3", "cuda", compute_type="float16", language="en",
                                vad_options={"vad_onset": 0.2, "vad_offset": 0.15},
                                asr_options={"beam_size": 5, "condition_on_previous_text": False})
    align_model, meta = whisperx.load_align_model(language_code="en", device="cuda")
    out = {}
    for name, (s, e, brief) in WINDOWS.items():
        a, b = int(s * SR), int(e * SR)
        sf.write(str(check / f"{name}.wav"), draft[a:b], SR, subtype="PCM_24")
        clip = vox[a:b]
        peak = float(np.abs(clip).max()) or 1.0
        x16 = librosa.resample(clip / peak * 0.9, orig_sr=SR, target_sr=16000).astype(np.float32)
        res = model.transcribe(x16, batch_size=4, language="en")
        res = whisperx.align(res["segments"], align_model, meta, x16, "cuda", return_char_alignments=False)
        words = [{"w": w["word"], "t": round(s + w["start"], 2) if "start" in w else None,
                  "score": round(w.get("score", 0), 2)} for seg in res["segments"] for w in seg["words"]]
        text = " ".join(seg["text"].strip() for seg in res["segments"])
        out[name] = {"window_s": [s, e], "brief": brief, "heard": text, "words": words,
                     "clip": f"audio/check/{name}.wav"}
        print(f"{name:16s} {s:6.1f}-{e:6.1f}  heard: {text}\n{'':16s} brief: {brief}")
    (ROOT / "timing/m1_spot_checks.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
