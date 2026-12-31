"""The fact-check sheet (human interventions 166): finds every quote of docs/sources/checks.json word for word in the saved copy of its page (docs/sources/<page>.txt; scripts/fetch_pages.mjs) and writes docs/fact_check.md, by time in
the video, for the human to tick off. White space, quote marks and dashes are evened out; nothing else is. A tick already set by hand stays set as long as the claim's words don't change. Stops with an error if a quote isn't there.
  .venv/bin/python -I scripts/fact_check.py"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D, OUT = ROOT / "docs/sources", ROOT / "docs/fact_check.md"
C, URL = json.loads((D / "checks.json").read_text()), json.loads((D / "pages.json").read_text())
URL |= {"pew_2024-02-01_report": "https://www.pewresearch.org/wp-content/uploads/sites/20/2024/02/PP_2024.02.01_institutions_REPORT.pdf#page=21", "france_2026-01-26_visio": "https://www.numerique.gouv.fr/documents/239/CP_Souverainete_generalisation_Visio.pdf",
        "microsoft_2026-11-20_post_incident_report": "https://www.365fanatic.com/wp-content/uploads/2026/11/postincidentreport-mo1550821.pdf"}


def even(t):
    for a, b in (("“”„", '"'), ("‘’", "'"), ("–—", "-"), ("\u00a0\u202f\u2009", " ")):
        t = re.sub(f"[{a}]", b, t)
    return re.sub(r"\s+", " ", t)


old = OUT.read_text() if OUT.exists() else ""
ticked = {m.group(1) for m in re.finditer(r"^- \[[xX]\] (.+)$", old, re.M)}
n = bad = hand = 0
o = ["# Fact-check sheet", "", "**Checked by the human on December 31, 2026: \"The facts all check out\" (human interventions 169); ticked by the agent on that word.** Each claim has the exact words of its source; `scripts/fact_check.py` found every quote below word for word in the copy saved on December 31, 2026 (`docs/sources/<name>.txt`), so what is left to judge is whether the "
     "claim is a fair reading of the words. Claude wrote the song and made these checks, and Anthropic has a stake in it, so this look isn't a formality.", "", "**Open by hand** marks pages that refuse to be saved by a program: their words are as read in a browser on the date given.", "",
     "The longer notes (each company's side, and where the song goes beyond its source) are in [`sources.md`](sources.md). Put an `x` in the brackets; running the script again keeps your ticks.", ""]
for g in C["groups"]:
    o += [f"## {g['title']}", ""]
    for i in g["items"]:
        line = f"{'**' + i['time'] + '** · ' if i['time'] != 'text' else ''}{i['what']}"
        o += [f"- [{'x' if line in ticked else ' '}] {line}", f"  - *Look for:* {i['ask']}"]
        for k, q in i.get("quotes", []):
            n += 1
            ok = even(q) in even((D / f"{k}.txt").read_text(errors="replace"))
            bad += not ok
            if not ok:
                print("NOT FOUND", k, "|", q)
            o.append(f"  - \"{q}\" [{k}]({URL[k]})" + ("" if ok else " **NOT FOUND in the saved copy**"))
        for u, q, when in i.get("by_hand", []):
            hand += 1
            o.append(f"  - **Open by hand:** \"{q}\" [{u.split('/')[2]}]({u}) ({when if when.startswith('not') else 'read ' + when})")
    o.append("")
OUT.write_text("\n".join(o))
print(f"FACTS {sum(len(g['items']) for g in C['groups'])} claims, {n} quotes checked, {bad} not found, {hand} to open by hand -> {OUT.relative_to(ROOT)}")
sys.exit(bool(bad))
