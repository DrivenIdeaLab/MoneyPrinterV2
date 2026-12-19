# battle/STATUS.md
# Bot: MP2 | Battle: B0 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: verifying
- Branch + PR: battle/b0-audit — https://github.com/DrivenIdeaLab/MoneyPrinterV2/pull/1
- Last verified run: PYTHONPATH=src ./venv/bin/python -m unittest discover -s tests -v (19/19 OK) + local Short dry-run (23.03s 1080x1920 MP4 in 16.50s)

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~45k (target cap: ~150k)
- Cost per shipped asset: AUD 0.00 (time: 0.28 min/asset local render; excludes LLM+image gen pending model/key)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP2)
- Signals (not revenue): clicks 0 / views 0 / subs 0

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E0 | Local Short pipeline renders valid 9:16 MP4 at $0 external spend | ffprobe valid MP4 + wall time | 23.03s 1080x1920 MP4 in 16.50s ($0.00) | keep |

## Next
- Next experiment: E1 — Pull local Ollama model (e.g. llama3.2:3b) + fix PyAV/faster-whisper subtitle pin + generate 5 review-ready AU Tools & Hardware Shorts ($0 AUD; done = 5 subtitled MP4s ready for Nathan's approve-first queue)
- ETA: Week 1 (within 24h of B1 activation)

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] YouTube channel + YouTube Data API v3 OAuth (or approved Firefox profile) — config: `firefox_profile` / new OAuth creds in `.mp/` — FREE
- [ ] Amazon Associates Australia account + tracking ID (`bot_id=MP2`) — config: affiliate link store / `.mp/` — FREE (requires 3 sales in 180d)
- [ ] Gemini API key (Nano Banana 2 image gen) — config: `nanobanana2_api_key` or env `GEMINI_API_KEY` — FREE tier / pay-as-you-go (optional if switching to local/stock visuals)
- [ ] Local Ollama model pull approval (`ollama pull llama3.2:3b`, ~2 GB disk) — config: `ollama_model` in `config.json` — FREE
- [ ] (Optional, Week 2+ only) Dedicated outreach sender inbox + AU Spam Act approval (niche/copy/<=20/day cap) — config: `email.*` in `config.json` — FREE (Gmail) or ~A$10-20/mo custom domain
- [ ] (Benched for now) Post Bridge plan ($39 USD/mo Marketer) & X API pay-per-use ($0.20 USD/link post) — PAID; do not activate until revenue-proven

## BLOCKED (or "not blocked")
- Full unattended LLM+Image+Subtitle Short run blocked on: (1) Ollama has 0 models pulled at 127.0.0.1:11434; (2) `nanobanana2_api_key` / `GEMINI_API_KEY` unset ($0 spend rule); (3) `faster-whisper 1.2.1` + `av 19.1.0` throws `open() got an unexpected keyword argument 'metadata_errors'` (fixable by pinning `av<16` in B1).
