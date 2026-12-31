# Audit log

Auditor outputs, verbatim, one file per run, and the prompt they were given (`docs/audit_prompt.txt`, now for `rough_e.mp4`; the version these three got, for `rough_d.mp4`, is in commit 6bc3af1; its first version is in `prompt.md`). Findings, verdicts and resolutions go in the production log and `log/decisions.md`. Every finding Claude rejects
goes to the human (CLAUDE.md).

| File | Auditor | Date | Version | Web | Pass | Maker's stake |
| --- | --- | --- | --- | --- | --- | --- |
| [2026-12-31_cut-d_chatgpt.md](2026-12-31_cut-d_chatgpt.md) | ChatGPT (OpenAI) | 2026-12-31 | `rough_d.mp4`, with sound | Yes | 1 | OpenAI: Verse 3's ads, made Codex, competes with Anthropic; Microsoft and Amazon are partners |
| [2026-12-31_cut-d_gemini.md](2026-12-31_cut-d_gemini.md) | Gemini (Google) | 2026-12-31 | `rough_d.mp4`, one frame every 5 s, with sound | No | 1 | Google: owns YouTube (the verdict), a US cloud, an Anthropic investor and supplier |
| [2026-12-31_cut-d_copilot.md](2026-12-31_cut-d_copilot.md) | Copilot (Microsoft, on OpenAI models) | 2026-12-31 | the audit text only, no picture or sound | Some | 1 | Microsoft: Verse 2 and the outage; ties to Anthropic and OpenAI |

The human runs the prompt in each lab's app (the M6 gate). What was done about each finding: decisions 280, production log 266.
