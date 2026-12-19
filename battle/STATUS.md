# battle/STATUS.md
# Bot: MP2 | Battle: W1 (v2 re-render) | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: verifying (APPROVE-FIRST GATE — v2 Shorts rendered, 0 public uploads)
- Branch + PR: battle/w1-shed-gear-au — https://github.com/DrivenIdeaLab/MoneyPrinterV2/pull/2
- Last verified run: 32/32 unit tests OK; 3/3 v2 Shorts pass all 5 compliance gates
- Nathan review of v1: HELD, 5/10 — "the AI voices are pretty bad". v1 hashes superseded.

## v2 upgrades
- Voice: edge-tts en-AU-WilliamNeural (Australian neural), rate +8%; spoken-form fixes (quarter-inch, three-eighths-inch, half-inch, ISO sixty-seven eighty-nine, Newton-metres)
- Loop endings rewritten so no line ends on a dangling "because"
- Mastering: two-pass loudnorm -14 LUFS / -1.5 dBTP; leading dead air trimmed to ~0.025s without clipping consonants
- Captions: word-synced phrase captions from edge-tts WordBoundary, active word highlighted, all inside safe zone
- Visuals: beat progress segments, active-row highlight, subtle beat entrance + 0.12s crossfades, filled card rows
- Affiliate: live Amazon AU search links tagged mp2-shed-22 (all 3 verified to return results pages, not 404)

## v2 renders (.mp/w1/, gitignored)
- s01 sockets: 29.65s, -14.5 LUFS, mean -17.7 / max -4.4 dB, start 0.024s, sha256 bd25babc4c9432958bb66cb4e4b0d9e2a68b6ef4931b5d15b8628be57da6c15d
- s02 torque: 30.43s, -14.5 LUFS, mean -17.5 / max -4.3 dB, start 0.025s, sha256 7a0b6cc4d03f75001f907e4ef5c615beba725f873dbeaf36da3fa47d1ec52cf4
- s03 impact: 30.00s, -14.4 LUFS, mean -17.4 / max -4.3 dB, start 0.030s, sha256 069ddcbe42b4d4833280e6e40b384b395c93bf346e049c8e0d6ec58a50ce89df

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Cost per shipped asset: AUD 0.00 (render ~76-92s per Short incl. frame rendering)

## Revenue log
- Verified net revenue AUD: $0.00 (tagged bot_id=MP2)
- Signals: clicks 0 / views 0 / subs 0 (nothing uploaded)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E1 | Local KittenTTS Shorts pipeline | Nathan score | 5/10, held (voice) | pivot |
| E3 | AU neural voice + synced captions + polish lifts approval | Nathan score | pending review | pending |

## Next
- Nathan approve-first review of v2 exact hashes in battle/W1_APPROVAL_PACKET.md
- ETA: on Nathan's sign-off

## ESCALATION FOR NATHAN (batched)
- [ ] Approve-first sign-off on v2 Shorts 1-3 exact SHA-256 hashes (visibility private) — FREE
- [ ] One-time YouTube Data API v3 OAuth consent using .mp/client_secret.json once approved — FREE

## BLOCKED
- not blocked
