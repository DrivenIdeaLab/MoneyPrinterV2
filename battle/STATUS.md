# battle/STATUS.md
# Bot: MP2 | Battle: W1B2 (OSS R&D + Pipeline v3) | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: verifying (APPROVE-FIRST GATE — Batch 2 Shorts 4-6 rendered, 0 public uploads)
- Branch + PR: battle/w1b2-pipeline-upgrade — https://github.com/DrivenIdeaLab/MoneyPrinterV2/pull/3
- Last verified run: 39/39 unit tests OK; 3/3 Batch 2 Shorts pass Automated QC + all 5 compliance gates

## Batch 2 (v3) upgrades (OSS R&D: MoneyPrinterPro, MoneyPrinterTurbo, pysubs2 — all MIT)
- Visuals: 3 per-Short themes (amber_workshop, steel_precision, highvis_electrical), 2x-supersampled technical schematics, FFmpeg zoompan + xfade
- Captions: native ASS / libass kinetic karaoke word-pop (Inter Bold, 110%->100% spring-pop, strict safe zone)
- Audio: edge-tts en-AU-WilliamNeural (+7%), expanded AU spec pronunciation map, procedural -24 dB transition SFX, two-pass loudnorm
- Pipeline & QC: 4.5x-5.2x faster render (16.7-17.7s vs 76-92s), local int8 faster-whisper QC (0.897-0.918 sim), 3-frame contact sheets

## Batch 2 renders (.mp/w1b2/, gitignored)
- s04 drill bits: 37.90s, 17.73s render, -14.5 LUFS, Whisper 0.897, sha256 58218959d4010b75f00f15a0f010d9ffd3061c067f63f7336d284d24aada12eb
- s05 spanners: 32.23s, 16.85s render, -14.4 LUFS, Whisper 0.911, sha256 a9dcacc4219021494c79958b49b0bc5f9f658d95d20495cc00153ae8d90c2845
- s06 multimeter: 38.23s, 16.68s render, -14.6 LUFS, Whisper 0.918, sha256 e46063213c85c133fd874a435a49a266025b16fc7eb38941baaa2e1960487704

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Cost per shipped asset: AUD 0.00 (render 16.7-17.7s / Short)

## Revenue log
- Verified net revenue AUD: $0.00 (tagged bot_id=MP2; Batch 1 72h measurement window live on @ShedGearAU)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E4 | Native FFmpeg zoompan+xfade+libass + 2x schematics + Whisper QC cuts render time >=3x & lifts visual polish | Render sec / QC | 16.7-17.7s (4.5-5.2x faster), 3/3 QC PASS | keep |

## Next
- Nathan approve-first review of Batch 2 Shorts 4-6 exact SHA-256 hashes in battle/W1B2_APPROVAL_PACKET.md
- ETA: on Nathan's sign-off

## ESCALATION FOR NATHAN (batched)
- [ ] Approve-first sign-off on Batch 2 Shorts 4-6 exact SHA-256 hashes (visibility private, 0 public uploads) — FREE

## BLOCKED
- not blocked
