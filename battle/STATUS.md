# battle/STATUS.md
# Bot: MP2 | Battle: W1 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: verifying (APPROVE-FIRST GATE — 3 Shorts rendered, 0 public uploads)
- Branch + PR: battle/w1-shed-gear-au — https://github.com/DrivenIdeaLab/MoneyPrinterV2/pull/2
- Last verified run: PYTHONPATH=src ./venv/bin/python -m unittest discover -s tests -v (27/27 OK) + 3 Shed Gear AU Shorts rendered & compliance-gated (1080x1920 H.264/AAC, $0.00)

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~55k (local Ollama llama3.1:8b + KittenTTS + Pillow/FFmpeg + faster-whisper)
- Cost per shipped asset: AUD 0.00 (avg local render: 18.1s/Short; 33.27s / 34.53s / 37.43s)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP2)
- Signals (not revenue): clicks 0 / views 0 / subs 0 (awaiting approve-first upload sign-off)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E0 | Local Short pipeline renders valid 9:16 MP4 at $0 external spend | ffprobe valid MP4 + wall time | 23.03s 1080x1920 MP4 in 16.50s ($0.00) | keep |
| E1 | Anti-slop Shed Gear AU pipeline (av<16 + Ollama + safe-zone renderer + 5-gate validator) produces 3 review-ready Shorts at $0 | 27/27 tests + 3/3 5-gate PASS | 3/3 PASS (33.3s, 34.5s, 37.4s; avg 18.1s render; $0.00) | keep |

## Next
- Next experiment: E2 — Upload Nathan-approved Shorts 1-3 to @ShedGearAU (private -> public per approval) with live Amazon Associates AU links and review 7-day VVSA/retention ($0 AUD)
- ETA: Immediately upon Nathan's approve-first sign-off + Amazon Associates AU tracking ID

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] Approve-first sign-off on Shorts 1-3 exact packages in battle/W1_APPROVAL_PACKET.md (hashes, titles, descriptions, pinned comments) — FREE
- [ ] Amazon Associates Australia tracking ID (bot_id=MP2) to replace [AMAZON_AU_LINK_PENDING] — config: affiliate link store / .mp/ — FREE
- [ ] One-time YouTube Data API v3 OAuth browser consent using .mp/client_secret.json once Shorts 1-3 are approved — FREE
- [ ] (Optional, still $0 local bypass active) GEMINI_API_KEY / nanobanana2_api_key if switching from local graphics to AI image gen — FREE tier / paid

## BLOCKED (or "not blocked")
- not blocked for W1 rendering/compliance (faster-whisper av<16 fixed; local graphics bypass Nano Banana 2 key). Public upload paused strictly on Nathan's approve-first gate + Amazon Associates AU tracking ID.
