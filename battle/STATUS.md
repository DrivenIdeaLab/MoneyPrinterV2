# battle/STATUS.md
# Bot: MP2 | Battle: W1B3 (Quality Bar v2 + NanoBanana3 Queue) | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: prep verified (awaiting homelab NanoBanana3 renders into MoneyPrinter-Lab/artifacts/mp2/)
- Branch + PRs:
  - MoneyPrinter-Lab: mp2/w1b3-nanobanana3-jobs — https://github.com/DrivenIdeaLab/MoneyPrinter-Lab/pull/1
  - MoneyPrinterV2: battle/w1b3-quality-bar-v2 — https://github.com/DrivenIdeaLab/MoneyPrinterV2/pull/4
- Last verified run: 49/49 unit tests OK; 4/4 Batch 3 Shorts (#7-#10) pass Quality Bar v2 QC + core compliance

## Quality Bar v2 upgrades shipped
- Frame-1 visual proof gate (rejects text_card / chapter_title / quote_card openers)
- Direct Amazon AU dp/<ASIN>?tag=mp2-shed-22 link validator (rejects /s?k=... search URLs, prices, ratings)
- Strict copy-consistency QC (mismatched card labels like Noise/Wear, irrelevant torque/240V disclaimers, script<->overlay drift)
- HomelabArtifactLoader consuming MoneyPrinter-Lab/artifacts/mp2/ (strict production lock + test fallback)
- 14 schema-validated NanoBanana3 jobs queued (2 channel branding + 12 Shorts #7-#10 photorealistic scenes)

## Costs (cumulative this battle)
- External spend AUD: $0.00 (hard cap $0.00)
- Cost per shipped asset: AUD 0.00 (homelab NanoBanana3 + local FFmpeg/Whisper + edge-tts)

## Revenue log
- Verified net revenue AUD: $0.00 (Batch 1 Shorts 1-3 live; Batch 2 Shorts 4-6 scheduled Sun-Mon; tag mp2-shed-22)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E1 | Baseline MP2 pipeline audit | Preflight + dry-run | 30/30 B0 pts | keep |
| E2 | AU neural voice + live mp2-shed-22 links (B1) | Approve-first review | Shorts 1-3 live | keep |
| E3 | OSS v3 pipeline + kinetic ASS captions (B2) | Approve-first review | Shorts 4-6 scheduled | keep |
| E4 | Quality Bar v2 + NanoBanana3 photorealistic Frame-1 (B3) | QC + homelab renders | Prep 49/49 OK; queued | keep |

## Next
- Next step: Pull homelab NanoBanana3 PNGs from MoneyPrinter-Lab/artifacts/mp2/ once OpenBot completes jobs, then render final Batch 3 Shorts #7-#10 (approve-first, 0 public uploads).

## ESCALATION FOR NATHAN
- [ ] Merge MoneyPrinter-Lab PR #1 and run local OpenBot / NanoBanana3 worker on the 14 queued jobs under jobs/mp2/ (outputs to artifacts/mp2/).

## BLOCKED
- not blocked (waiting on async homelab NanoBanana3 image renders before final Batch 3 MP4 renders)
