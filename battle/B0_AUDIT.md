# Battle B0 Audit — MoneyPrinterV2 (BOT 3 / MP2)

**Date:** Saturday, 19 December 2026 (AEST / UTC+10)  
**Repo:** `DrivenIdeaLab/MoneyPrinterV2`  
**Branch:** `battle/b0-audit`  
**Bot ID:** `MP2`  
**External Spend:** $0.00 AUD | **Public Posts:** 0 | **Outreach Sends:** 0

---

## Deliverable 1 — Bootstrap & Preflight

### Environment Discovery
- **Host Python:** `/usr/bin/python3` = **Python 3.13.5** (`python3.12` not installed on system PATH; `uv 0.13.8` available).
- **Media / Local Tools:** `ffmpeg 7.1.6`, `ffprobe 7.1.6`, ImageMagick (`/usr/bin/magick`, `/usr/bin/convert`), `go` (`/usr/local/bin/go`), `google-chrome` (`/usr/bin/google-chrome`).
- **Missing Tools:** `firefox` / `firefox-esr` not installed (required by existing Selenium automation in `YouTube.py`, `Twitter.py`, `AFM.py`).
- **Ollama:** Service reachable at `http://127.0.0.1:11434`, but `/api/tags` returns `{"models":[]}` (0 models pulled).

### Before Fixes (Raw Baseline)
1. **`bash scripts/setup_local.sh` (on host Python 3.13.5): FAILED (exit 1)**
   - Exact error: `ERROR: Could not find a version that satisfies the requirement misaki>=0.9.4 (from kittentts)` because `misaki>=0.9.4` requires `Python >=3.8,<3.13`.
2. **Python 3.12.16 venv via `uv venv --python 3.12 --seed venv` + `bash scripts/setup_local.sh`:** Installed all packages, **but 4/9 core modules failed to import:**
   - `classes.Twitter`: `ModuleNotFoundError: No module named 'selenium.webdriver.firefox.firefox_binary'` (unused `from selenium_firefox import *` incompatible with Selenium 4.55.0).
   - `classes.AFM`: Same `selenium_firefox` import failure.
   - `cron`: Same `selenium_firefox` import failure.
   - `classes.YouTube`: `ModuleNotFoundError: No module named 'moviepy.editor'` (unpinned `moviepy` installed `2.2.1`, which removed `moviepy.editor`).
3. **Runtime bug in `YouTube.combine()`:** `moviepy==1.0.3` calls `PIL.Image.ANTIALIAS`, which was removed in `Pillow>=10.0.0` (`Pillow 11.3.0` installed).

### Minimal Reliability Fixes Applied on `battle/b0-audit`
All changes serve **throughput/reliability** and **compliance risk reduction** (zero feature bloat):
1. `scripts/setup_local.sh`: Prefer `python3.12` or `uv venv --python 3.12 --seed venv` before falling back to `python3`. **Before:** exit 1 on Python 3.13 host. **After:** clean Python 3.12.16 install.
2. `requirements.txt`: Pin `moviepy==1.0.3`. **Before:** `YouTube.py` import failed (`No module named 'moviepy.editor'`). **After:** imports and renders cleanly.
3. `src/classes/Twitter.py`, `src/classes/AFM.py`, `src/classes/YouTube.py`: Remove dead `from selenium_firefox import *`. **Before:** 4/9 modules failed import. **After:** 10/10 modules import cleanly.
4. `src/classes/YouTube.py`: Add Pillow>=10 `Image.ANTIALIAS` compat shim + `launch_browser: bool = True` parameter (guards `upload_video()` when `False`). **Before:** impossible to assemble a local dry-run Short without Firefox/YouTube Studio. **After:** safe local-only rendering with zero risk of accidental live upload.

### After Fixes — Verified Preflight & Test Output
- **Import smoke test:** **10/10 OK** (`config`, `llm_provider`, `classes.Tts`, `classes.PostBridge`, `classes.Outreach`, `classes.Twitter`, `classes.AFM`, `classes.YouTube`, `cron`, `main`).
- **Unit tests (`PYTHONPATH=src ./venv/bin/python -m unittest discover -s tests -v`):** **19/19 OK** in 0.010s.
- **`./venv/bin/python scripts/preflight_local.py` (exit 1 — expected, 1 blocking key unset):**
  - `[OK] stt_provider=local_whisper`
  - `[OK] imagemagick_path exists: /usr/bin/magick`
  - `[WARN] firefox_profile is empty. Twitter/YouTube automation requires this.`
  - `[OK] Ollama reachable at http://127.0.0.1:11434`
  - `[WARN] No models found on Ollama. Pull a model first (e.g. 'ollama pull llama3.2:3b').`
  - `[FAIL] nanobanana2_api_key is empty (and GEMINI_API_KEY is not set)`
  - `[OK] Nano Banana 2 base URL reachable: https://generativelanguage.googleapis.com/v1beta`
  - `[OK] faster-whisper is installed`

---

## Deliverable 2 — Module Readiness Map

| Module | Status | Exact `config.json` keys / env vars | Free vs Paid | TOS / Spam Risk Rating | Guardrail Settings |
|---|---|---|---|---|---|
| **YouTube Shorts** (`src/classes/YouTube.py`) | `needs-key` / `needs-approval` | `firefox_profile`, `headless`, `ollama_base_url`, `ollama_model`, `nanobanana2_api_key` (or `GEMINI_API_KEY`), `nanobanana2_model`, `nanobanana2_aspect_ratio`, `is_for_kids`, `threads`, `zip_url`, `font`, `imagemagick_path`, `script_sentence_length` | **Free** (local TTS/Whisper/Ollama + YouTube upload); **Free tier / Paid** for Gemini image API | **Medium** (Selenium upload to YouTube Studio is fragile/gray-area; upgrade to official YouTube Data API v3 OAuth in Week 1; disclose `#ad` affiliate links) | `launch_browser=False` for dry-run; approve-first for first 10 posts; `is_for_kids: false`; tag `bot_id=MP2` |
| **Twitter / X** (`src/classes/Twitter.py`) | `bench-it` | `firefox_profile`, `headless`, `twitter_language`, `ollama_base_url`, `ollama_model` | **Free** via Selenium (high ban risk); **Paid** if migrated to X API ($0.015 USD/post, **$0.20 USD/link post**, $0.005/read pay-per-use; Free/Basic tiers retired in 2026) | **High** (Selenium browser automation violates X automation rules; 0-follower link tweets get suppressed/flagged as spam) | Keep OFF in Week 1; zero auto-posting, zero follow-churn/pods; require X API migration + approval before activation |
| **AFM / Amazon Affiliate** (`src/classes/AFM.py`) | `bench-it` (as standalone Selenium scraper) / `needs-approval` (for links in YT Shorts) | `firefox_profile`, `headless`, `ollama_base_url`, `ollama_model` + Amazon Associates AU tracking ID (not yet in config) | **Free** (Amazon Associates AU is free; requires 3 qualifying sales within 180 days) | **High** in current code (scrapes Amazon via Selenium + auto-tweets via Selenium — violates Amazon Associates Operating Agreement against scraping & automated spam) | Do NOT run `AFM.py` Selenium scraper; instead use manual/PA-API-compliant Amazon AU affiliate links in YouTube Shorts descriptions with mandatory Amazon Associates disclosure & `bot_id=MP2` |
| **Outreach** (`src/classes/Outreach.py`) | `needs-approval` (**DEFAULTS OFF**) | `google_maps_scraper`, `google_maps_scraper_niche`, `scraper_timeout`, `outreach_message_subject`, `outreach_message_body_file`, `email.smtp_server`, `email.smtp_port`, `email.username`, `email.password` | **Free** (Gmail SMTP) or **Paid** (~A$10–20/mo dedicated sending domain + inbox) | **CRITICAL / HIGHEST** (Current `Outreach.py` has NO daily cap, NO unsubscribe link, NO suppression list, NO AU Spam Act 2003 consent check — raw run would violate AU Spam Act) | **MUST STAY OFF** until Nathan approves niche, copy, sender ID, working unsubscribe, suppression CSV, and hard daily cap <=20/day |
| **PostBridge Cross-Post** (`src/classes/PostBridge.py`, `src/post_bridge_integration.py`) | `bench-it` | `post_bridge.enabled`, `post_bridge.api_key` (or `POST_BRIDGE_API_KEY`), `post_bridge.platforms`, `post_bridge.account_ids`, `post_bridge.auto_crosspost` | **Paid** (7-day trial, then **Marketer $39 USD/mo** / ~A$60/mo for 15 accounts; Operator $99 USD/mo; X link add-on +$10 USD/mo) | **Low** (official OAuth API aggregator, 19/19 unit tests cover it) | Keep `post_bridge.enabled: false` & `auto_crosspost: false` until primary channel generates verified AUD > A$100/mo |
| **Cron Scheduler** (`src/cron.py`) | `needs-approval` | CLI args: `<youtube\|twitter> <account_uuid> <ollama_model>`; reads `.mp/youtube.json` or `.mp/twitter.json` | **Free** | **Medium–High** (immediately calls `upload_video()` or `twitter.post()` with no dry-run flag or approval gate) | Do NOT wire cron until first 10 approve-first posts pass with zero warnings; add `--dry-run` / approval queue before scheduling |
| **TTS / Art / STT / LLM Pipeline** (`Tts.py`, `llm_provider.py`, `YouTube.py`) | `ready` (TTS + MoviePy) / `needs-key` (Gemini image) / `needs-model` (Ollama) | `tts_voice` (`"Jasper"`), `stt_provider` (`"local_whisper"`), `whisper_model` (`"base"`), `whisper_device`, `whisper_compute_type`, `ollama_base_url`, `ollama_model`, `nanobanana2_api_key` (`GEMINI_API_KEY`), `assembly_ai_api_key` | **Free** (KittenTTS, faster-whisper, MoviePy, ImageMagick, Ollama); **Free tier / Paid** (Gemini image API, AssemblyAI) | **Low** (100% internal asset generation; ensure royalty-free music in `Songs/` to avoid YouTube Content ID claims) | Pin `av<16` in B1 to fix `faster-whisper 1.2.1` `metadata_errors` bug; stock `Songs/` with verified CC0/royalty-free audio only |

---

## Deliverable 3 — Internal End-to-End Short Production (Zero Uploads)

- **Safety check:** `scripts/upload_video.sh` calls `src/cron.py youtube <id>`, which immediately executes `youtube.upload_video()` (no dry-run flag). To strictly obey zero public uploads, we added `launch_browser=False` to `YouTube.__init__` and invoked `TTS.synthesize()` + `YouTube.combine()` directly.
- **What ran end-to-end ($0.00 AUD):**
  - Local 30s royalty-free ambient chord track generated via `ffmpeg` into gitignored `Songs/dryrun_ambient.wav`.
  - 3 vertical 1080×1920 frames generated locally via `Pillow` (simulating image provider output while `nanobanana2_api_key` is unset).
  - Sample AU Tools & Hardware script (with affiliate disclosure) synthesized locally via `KittenTTS` (`KittenML/kitten-tts-mini-0.8`, voice `Jasper`, 24 kHz WAV).
  - Assembled via `YouTube.combine()` (MoviePy 1.0.3 + FFmpeg 7.1.6).
- **Exact Timings & Verification:**
  - Slides prep: **0.11s**
  - KittenTTS local voiceover: **4.66s** (`.mp/86adf5da-6167-4e7e-b623-50fdc3ce9665.wav`)
  - MoviePy `YouTube.combine()` + encode: **11.73s**
  - **Total wall-clock time:** **16.50s** (0.28 min/asset)
  - **Output artifact (gitignored local path):** `/workspace/MoneyPrinterV2/.mp/3d086d23-925d-4996-9f09-6d9d1029c72c.mp4`
  - **`ffprobe` verified metadata:** H.264 video, **1080×1920 (9:16)**, **30 fps**, MP3 audio **44,100 Hz stereo**, duration **23.03s**, size **434 KB** (154 kbps).
- **Cost-per-Asset Baseline:**
  - External API cost: **$0.00 AUD**
  - Est. LLM chat tokens for B0 audit: ~45k (production uses local Ollama = 0 chat tokens/asset)
  - **Cost per rendered Short:** **A$0.00** (local CPU only; if Gemini image API is enabled later on paid tier, est. ~A$0.06–A$0.18 per 3-image Short).
- **Honest Blockers Observed During Run:**
  1. **Ollama:** Reachable at `127.0.0.1:11434` but 0 models pulled → script/metadata/prompts could not be LLM-generated automatically yet.
  2. **Image Gen:** `nanobanana2_api_key` / `GEMINI_API_KEY` unset → used local Pillow slides for dry-run.
  3. **Subtitles (`faster-whisper`):** `faster-whisper 1.2.1` with `av 19.1.0` threw `open() got an unexpected keyword argument 'metadata_errors'`; `YouTube.combine()` gracefully fell back to rendering without burned-in captions. Fix in B1: pin `av<16` in `requirements.txt`.

---

## Deliverable 4 — Revenue Wedge & Niche Ranking (Weeks 1–4)

### Grounded Australian Market Data (Verified Dec 2026)
- **Amazon Associates Australia (`affiliate-program.amazon.com.au/welcome/compensation`):**
  - **10.00%:** Tools & Hardware, Home & Furniture, Kitchen & Small Appliances, Clothing & Accessories, Echo/Fire TV, Jewellery, Watches.
  - **8.00%:** Beauty, Books, Toys & Games.
  - **5.00%:** Electronics, Lawn & Garden, Pet Supplies, Sports & Outdoors, Camera & Photo, Office Products, Industrial & Scientific.
  - **2.00%:** Automotive, Computers, Software, Video Games, Grocery, All Other.
- **YouTube Shorts RPM Australia (Jun 2026 benchmark):** A$0.10–$0.45 / 1,000 views general (A$0.30–$0.80 Finance/Property), **but requires YPP (1,000 subs + 10M Shorts views in 90d)** — too slow for Weeks 1–4; affiliate revenue pays from view #1.
- **X API Pricing (Dec 2026):** Free, Basic ($200/mo), and Pro ($5k/mo) tiers were **retired in 2026**. Now prepaid pay-per-use: $0.015 USD/post, **$0.20 USD (~A$0.31) per post with a link**, $0.005/read.
- **Post Bridge Pricing (Dec 2026):** Marketer **$39 USD/mo (~A$60/mo)** for 15 accounts; Operator $99 USD/mo; X link add-on +$10 USD/mo.
- **Australian Local Business Marketing Pricing (Sep 2026, `getdigitalmarketinghelp.com.au`):** GBP one-off setup/optimisation **A$300–A$1,500**; monthly GBP management **A$150–A$1,200/mo**; photo/video shoot **A$400–A$1,500**.

### 3 Number-Backed Niche / Wedge Hypotheses

1. **Hypothesis H1 — YouTube Shorts + Amazon AU 10% Tools & Garage DIY ("Aussie Shed Gear")**
   - **Category & Commission:** Amazon AU **Tools & Hardware (10.00%)** — e.g. workshop lights, torque wrenches, magnetic trays, socket organisers, cordless accessories (average order value A$45–A$120; commission **A$4.50–A$12.00/sale**).
   - **Demand & Conversion Math:** 2 Shorts/day = 60 Shorts/month. Conservative 800 views/Short = 48,000 views/mo → 1.2% description/pinned-comment CTR = 576 clicks → 3.5% Amazon AU conversion = **~20 orders/mo × A$7.00 avg commission = ~A$140/mo** (scales nonlinearly if 1–2 Shorts hit 20k+ views). Note: Amazon AU requires 3 qualifying sales in 180 days; 24h cookie captures full basket.
   - **External Cost:** **$0 AUD** (local Ollama + KittenTTS + Whisper + Pillow/free-tier visuals).

2. **Hypothesis H2 — YouTube Shorts + Amazon AU 10% Kitchen & Small Appliances / Smart Home ("Smart Aussie Home")**
   - **Category & Commission:** Amazon AU **Kitchen & Small Appliances / Home & Furniture (10.00%)** (AOV A$60–A$200; commission **A$6.00–A$20.00/sale**).
   - **Demand & Conversion Math:** High buyer intent ("best air fryer accessories AU", "budget smart plugs Home Assistant AU"). 45 Shorts/mo × 1,000 views = 45,000 views → 1.0% CTR = 450 clicks → 3.0% conv = **~13.5 orders/mo × A$10.00 = ~A$135/mo**.
   - **External Cost:** **$0 AUD**.

3. **Hypothesis H3 — Local-Business Outreach (SEQ Tradies & Auto Workshops: "GBP + 4 Local Promo Shorts Pack")**
   - **Pricing & Demand:** Market rate for AU GBP setup is A$300–A$1,500 and video shoots A$400–A$1,500. An entry-level **"Google Business Profile Refresh + 4 Vertical Promo Shorts"** priced at **A$390 one-off** (or **A$290/mo** for 4 Shorts + weekly GBP posts) is an easy impulse yes for Brisbane/Logan mechanics, mobile detailers, and tradies.
   - **Conversion Math (at compliant <=20/day cap):** 100 targeted, AU Spam Act-compliant outreach emails/week → 6% reply rate (6 replies) → 15–20% close rate = **1 client/week = A$390–A$780/week cleared AUD** (highest AUD/week ceiling, fastest cash once approved).
   - **Risk:** Highest compliance risk (AU Spam Act 2003 consent/unsubscribe rules); MUST stay OFF until Nathan approves sender inbox, copy, and suppression list.

### Path Ranking (Speed to First AUD, Effort, Risk)

| Rank | Path | Speed to First AUD | Effort | Compliance / Ban Risk | Week 1 Verdict |
|---|---|---|---|---|---|
| **1 (Primary Week 1)** | **YouTube Shorts + Amazon AU Affiliate (10% Tools & Hardware)** | Medium (2–4 wks to first qualifying sales; 60d payout cycle) | Low–Medium (16.5s local render) | **Low–Medium** (with `#ad` disclosure & OAuth upload) | **ACTIVATE IN WEEK 1** ($0 spend, zero cold-outreach risk) |
| **2 (Gated Week 2+)** | **Local-Business Outreach** (`Outreach.py` refactored for AU Spam Act) | **Fastest cash** (1–2 wks to A$390 cleared invoice once approved) | Medium–High (compliance refactor + sales follow-up) | **High** (AU Spam Act + domain reputation) | **PREPARE IN B1, ACTIVATE ONLY WITH NATHAN'S EXPLICIT APPROVAL** |
| **3 (Bench)** | **Twitter/X + AFM** | Very Slow (0-follower cold start + X throttles links) | Medium | **High** (Selenium ban risk; X API costs $0.20 USD/link post) | **BENCH** until audience or revenue justifies paid API |

### Week 1 Recommended Primary Wedge & Draft Priced Offer (AUD — DRAFT ONLY)
- **Primary Wedge (Week 1):** **YouTube Shorts + Amazon Associates Australia (Tools & Hardware — 10% tier)** under tag `bot_id=MP2`.
  - **Why:** Zero external spend, already proven to render locally in 16.5s, 10% commission tier (top of Amazon AU schedule), zero AU Spam Act liability, and builds an owned media asset that also doubles as a portfolio for Week 2+ local-business video offers.
- **Draft Priced Offer (AUD — for Affiliate Funnel + Optional Week 2 Local Service Upsell):**
  1. **Week 1 Affiliate Offer (Free to viewer, 10% Amazon AU commission):** Curated 25–35s Australian Garage & DIY Tool Shorts showcasing practical sub-A$100 workshop gear (magnetic trays, rechargeable inspection lights, torque tools, organiser racks) with transparent `#ad` Amazon.com.au links in description/pinned comment. Target AOV: **A$65 AUD** → **A$6.50 AUD** commission per qualifying sale.
  2. **Week 2+ Service Offer (DRAFT ONLY — NOT SENT):** *"SEQ Tradie Visibility Pack"* — **A$390 AUD (one-off, no lock-in)** for Brisbane/Logan automotive workshops & trades: full Google Business Profile audit & refresh + 4 custom 9:16 vertical promo Shorts (using MP2's local pipeline) ready for YouTube Shorts, Google Business Profile, and Reels. Optional ongoing care: **A$290 AUD/month** (4 new Shorts + 4 GBP posts/month). Why they pay: undercuts typical AU agency GBP+video pricing (A$700–A$2,500) with zero filming time required from the owner.

---

## Deliverable 5 — Monetisation Readiness Checklist (Batched for Nathan)

| Path | Needed Item | Exact Config Key / Env Var / Location | Free or Paid |
|---|---|---|---|
| YouTube Shorts | Dedicated YouTube channel + YouTube Data API v3 OAuth (preferred over Firefox Selenium) | `firefox_profile` in `config.json` (current) OR OAuth `client_secret.json` in `.mp/` (B1 upgrade) | **Free** |
| YouTube Shorts (LLM) | Pull 1 local Ollama model (`ollama pull llama3.2:3b`, ~2 GB) | `ollama_model` in `config.json` | **Free** |
| YouTube Shorts (Images) | Google Gemini API key for Nano Banana 2 (optional if using stock/Pillow templates) | `nanobanana2_api_key` in `config.json` or env `GEMINI_API_KEY` | **Free tier** (rate-limited) / Pay-as-you-go |
| Amazon AU Affiliate | Amazon Associates Australia account + tracking tag (`bot_id=MP2`) | Affiliate link catalog in `.mp/` | **Free** (3 qualifying sales in 180d required) |
| Local Outreach (Week 2+ Gated) | Dedicated sender inbox + explicit approval of niche, template, unsubscribe link, <=20/day cap | `email.smtp_server`, `email.smtp_port`, `email.username`, `email.password` in `config.json` | **Free** (Gmail) or **~A$10–20/mo** custom domain |
| PostBridge (Benched) | Post Bridge account & API key | `post_bridge.api_key` or `POST_BRIDGE_API_KEY` | **Paid:** $39 USD/mo (~A$60/mo) after 7d trial |
| X / Twitter (Benched) | X Developer pay-per-use credits + OAuth app | Not yet in `config.json` (repo uses Selenium) | **Paid:** $0.015 USD/post, $0.20 USD/link post |

---

## Deliverable 6 — Experiment Backlog (Next 5 Ranked by Expected AUD Impact/Week)

1. **E1 — Local Subtitle & Ollama End-to-End Pipeline Fix (Est. impact: unlocks A$35–A$70/wk affiliate velocity)**
   - **Hypothesis:** Pinning `av<16` (fixing `faster-whisper` `metadata_errors`), pulling `llama3.2:3b` on Ollama, and adding a clean CC0 music track + visual template lets MP2 produce 100% automated, subtitled 9:16 Shorts locally in <45s at $0.00 AUD/asset.
   - **Cost:** $0.00 AUD.
   - **Done-definition:** 5 complete subtitled AU Tools & Hardware Shorts rendered locally and queued for Nathan's approve-first review.
   - **Kill-rule:** If local subtitle + LLM render fails 3x or takes >5 min/asset on CPU, switch to lighter Whisper `tiny` model or template captions.
   - **Compliance:** Zero public uploads; royalty-free audio only; mandatory `#ad` disclosure baked into script & description template.

2. **E2 — YouTube Data API v3 OAuth Uploader (Est. impact: protects channel + enables A$35–A$150/wk Shorts-affiliate)**
   - **Hypothesis:** Replacing fragile Firefox Selenium uploads in `YouTube.py` with official YouTube Data API v3 OAuth (`private` / `unlisted` draft upload by default for approve-first review) eliminates Selenium ban risk and Firefox dependency.
   - **Cost:** $0.00 AUD (within free YouTube Data API daily quota: 10,000 units/day ≈ 6 uploads/day).
   - **Done-definition:** 1 test Short uploaded as `private` via OAuth after Nathan provides channel OAuth credentials; approve-first workflow verified for first 10 posts.
   - **Kill-rule:** If OAuth app verification blocks public uploads, keep uploads `unlisted` for manual 1-click publish by Nathan.
   - **Compliance:** Strict approve-first for first 10 videos; `is_for_kids: false`; zero deceptive metadata.

3. **E3 — 10-Short AU Tools & Hardware Affiliate Sprint (Est. impact: A$35–A$140/wk accrued commission)**
   - **Hypothesis:** Publishing 10 approved, high-intent sub-A$100 Tools & Hardware Shorts (10% Amazon AU tier) with pinned `bot_id=MP2` affiliate links generates >=3 qualifying sales within 14 days (locking in Amazon Associates AU approval).
   - **Cost:** $0.00 AUD.
   - **Done-definition:** 10 approved Shorts published, CTR and Amazon AU clicks/orders logged in `battle/REVENUE_LOG.csv`.
   - **Kill-rule:** If 10 Shorts average <200 views and <0.3% link CTR after 14 days, pivot hook style or test H2 (Kitchen & Small Appliances, also 10%).
   - **Compliance:** Exact Amazon Associates AU disclosure ("As an Amazon Associate I earn from qualifying purchases"), `#ad` tag, zero price-scraping claims.

4. **E4 — AU Spam Act-Compliant Outreach Refactor + Dry-Run List (Est. impact: A$390–A$780/wk once activated in Week 2+)**
   - **Hypothesis:** Refactoring `Outreach.py` to enforce a hard <=20/day cap, SQLite/CSV suppression list, working unsubscribe footer, sender ID, and `--dry-run` mode makes it safe to propose a 20-lead Brisbane/Logan auto-workshop pilot to Nathan.
   - **Cost:** $0.00 AUD.
   - **Done-definition:** PR with unit-tested cap/suppression/unsubscribe guardrails + 20 drafted (unsent) personalised emails for Nathan's review.
   - **Kill-rule:** Do not send a single email without Nathan's explicit sign-off; kill outreach if <2% positive reply rate on first 50 approved sends.
   - **Compliance:** AU Spam Act 2003 (inferred consent via conspicuously published business email relevant to role, accurate sender ID, functional unsubscribe honoured within 5 business days), <=20/day cap.

5. **E5 — Cross-Format Hook A/B Test: Tools & Hardware vs Kitchen & Small Appliances (Est. impact: +2x CTR / A$50–A$150/wk)**
   - **Hypothesis:** Testing 5 Kitchen & Small Appliances Shorts (10% AU tier, broader consumer audience) against 5 Tools & Hardware Shorts identifies the higher-converting Amazon AU vertical by revenue per 1,000 views.
   - **Cost:** $0.00 AUD.
   - **Done-definition:** 10 Shorts (5 vs 5) published under separate sub-tags, winner selected by verified AUD per 1k views.
   - **Kill-rule:** Kill the lower-converting vertical after 14 days and double down on the winner.
   - **Compliance:** Same approve-first + Amazon Associates AU disclosure rules.
