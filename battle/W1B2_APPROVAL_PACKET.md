# Shed Gear AU (@ShedGearAU) — Week 1 Batch 2 Approve-First Packet

- **Bot:** MP2 (`bot_id=MP2`) | **Branch:** `battle/w1b2-pipeline-upgrade`
- **Channel:** Shed Gear AU (`@ShedGearAU`, https://www.youtube.com/@ShedGearAU)
- **External Spend:** `$0.00 AUD` | **Public Uploads:** `0` (Approve-First Locked — `visibility: private`) | **Outreach:** `OFF`
- **Amazon Associates AU Tracking ID:** `mp2-shed-22` (all 3 live search links verified via web fetch)
- **Mandatory Disclosure:** `As an Amazon Associate, we may earn from qualifying purchases at no extra cost.`

---

## 1. Open-Source R&D Summary & Before/After Upgrade Table

### Audited Upstream Repositories (MIT / AGPL-3.0)
1. **`office233/MoneyPrinterPro`** (MIT License) — Adapted *Publish-Guard numeric quality thresholds* (`publish_guard_thresholds.json`, `scoring-service/main.py`) into `shed_gear_pipeline.py` (`run_automated_qc`) and *visual theme/scene consistency* (`scene-validator.js`, `motion.js`) into `shed_gear_themes.py`.
2. **`harry0703/MoneyPrinterTurbo`** (MIT License) — Adapted *spring-pop active-word kinetic captions*, *smooth beat transitions & subtle audio cues* (`video.py`, `bgm.py`), and *local CPU int8 `faster-whisper` speech verification* (`subtitle.py`).
3. **`tkarabela/pysubs2`** (MIT License) — Adapted *ASS/libass PlayRes coordinate & override-tag architecture* into `shed_gear_captions.py` for C-speed FFmpeg native vector typography.
4. **`FujiwaraChoki/MoneyPrinterV2`** (AGPL-3.0) — Existing upstream base repository.

### Before (Batch 1 v2) vs After (Batch 2 v3)
| Dimension | Batch 1 (v2) | Batch 2 (v3) | Impact |
|---|---|---|---|
| **Render Wall Time** | 76–92s / Short (900 PIL frames in Python) | **16.7–17.7s / Short** (5 supersampled PNGs + native FFmpeg) | **4.5x–5.2x faster** |
| **Captions** | PIL frame-by-frame bitmap overlay | **Native ASS / libass kinetic karaoke** (`Inter` Bold, 110%->100% spring-pop, active-word color highlight) | Sharper typography + C-speed render |
| **Visuals & Motion** | Single palette, rounded text cards, 0.12s fades | **3 per-Short themes** (`amber_workshop`, `steel_precision`, `highvis_electrical`), **2x-supersampled technical schematics** (drill bits, 5°/30° protractor, flare-nut jaw, CAT tiers, 12V LCD meter), **FFmpeg `zoompan` + `xfade`** | Major visual variety & frame-1 contrast |
| **Audio & Dialog** | Voiceover only, +8% rate | **AU neural `en-AU-WilliamNeural` (+7%)** + expanded AU metalwork/electrical pronunciation map + **procedural -24 dB transition SFX** + two-pass `loudnorm` | Tighter rhythm, zero robotic pauses |
| **Automated QC** | `ffprobe` + loudness | **Publish-guard QC runner**: `ffprobe` + loudness + silence + **local `faster-whisper` (`tiny.en`, int8) transcript similarity (>=0.78)** + **3-frame contact sheets** + 5-gate validator | Catches speech/visual regressions automatically |

---

## 2. Short 4: HSS vs Cobalt vs Titanium Drill Bits

- **File Path:** `/workspace/MoneyPrinterV2/.mp/w1b2/shed_gear_au_w1b2_s04_drill_bits.mp4`
- **SHA-256:** `58218959d4010b75f00f15a0f010d9ffd3061c067f63f7336d284d24aada12eb`
- **Theme:** `amber_workshop` | **Render Wall Time:** `17.73s`
- **ffprobe:** `1080x1920`, `h264` / `aac` (48000 Hz, 2ch), duration `37.90s`, size `8,565,309` bytes
- **Voice & Audio:** `edge-tts en-AU-WilliamNeural rate +7%` + procedural transition SFX (-24 dB); mean `-17.5 dB`, peak `-4.3 dB`, integrated `-14.5 LUFS`, start `0.025s`, silences >=0.75s: `0`
- **Whisper QC (`tiny.en`, int8):** similarity **`0.897`** (PASS >= 0.78) | **Captions:** 121 kinetic ASS word cues inside safe zone
- **Visibility:** `private` (Approve-First Locked)
- **Live Affiliate Link:** https://www.amazon.com.au/s?k=m35+cobalt+drill+bit+set+metric&tag=mp2-shed-22

### Exact Metadata
- **Title (55/60 chars):** `HSS vs Cobalt vs Titanium Drill Bits: What Lasts Longer`
- **Hashtags:** `#Shorts #DIYAustralia #Metalworking #DrillBits #ShedGearAU`
- **Description:**
```text
Snapping or bluing drill bits in steel? Here is why thin titanium nitride coating disappears after one resharpen, while M35 5% cobalt alloy stays hard right through the core for stainless steel and tough shed metalwork.

M35 cobalt metric drill sets: https://www.amazon.com.au/s?k=m35+cobalt+drill+bit+set+metric&tag=mp2-shed-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
General workshop information only. Wear eye protection and follow tool manufacturer safety instructions; use a licensed tradesperson where required.

#Shorts #DIYAustralia #Metalworking #DrillBits #ShedGearAU
```
- **Pinned Comment:**
```text
Drilling stainless or tough steel in the shed? Browse M35 5% cobalt metric drill sets here: https://www.amazon.com.au/s?k=m35+cobalt+drill+bit+set+metric&tag=mp2-shed-22 (As an Amazon Associate, we may earn from qualifying purchases at no extra cost.)
```

| Gate | Status | Notes |
|---|---|---|
| Technical | PASS | 1080x1920 H.264/AAC, 37.90s, start 0.025s, -14.5 LUFS / peak -4.3 dB, Whisper 0.897, safe zone x=[60,900] y=[384,1440] |
| Originality & Policy | PASS | 5 distinct spec beats, custom 3-bit & heat-bar schematics, clean loop, workshop disclaimer, zero scraped content |
| Disclosures | PASS | Exact Amazon Associates AU disclosure + live `mp2-shed-22` link in description & pinned comment; no fake prices/claims |
| Metadata | PASS | Title 55/60 chars, 5 hashtags, visibility='private' |
| Approval Lock | PASS | SHA-256 `58218959d401...` locked, awaiting Nathan sign-off |

---

## 3. Short 5: Ratcheting vs Standard vs Flare-Nut Spanners

- **File Path:** `/workspace/MoneyPrinterV2/.mp/w1b2/shed_gear_au_w1b2_s05_spanners.mp4`
- **SHA-256:** `a9dcacc4219021494c79958b49b0bc5f9f658d95d20495cc00153ae8d90c2845`
- **Theme:** `steel_precision` | **Render Wall Time:** `16.85s`
- **ffprobe:** `1080x1920`, `h264` / `aac` (48000 Hz, 2ch), duration `32.23s`, size `7,623,756` bytes
- **Voice & Audio:** `edge-tts en-AU-WilliamNeural rate +7%` + procedural transition SFX (-24 dB); mean `-17.5 dB`, peak `-4.0 dB`, integrated `-14.4 LUFS`, start `0.025s`, silences >=0.75s: `0`
- **Whisper QC (`tiny.en`, int8):** similarity **`0.911`** (PASS >= 0.78) | **Captions:** 108 kinetic ASS word cues inside safe zone
- **Visibility:** `private` (Approve-First Locked)
- **Live Affiliate Link:** https://www.amazon.com.au/s?k=metric+ratcheting+spanner+set&tag=mp2-shed-22

### Exact Metadata
- **Title (51/60 chars):** `Ratcheting vs Flare-Nut Spanners: Save Rounded Nuts`
- **Hashtags:** `#Shorts #DIYAustralia #MechanicsTools #HandTools #ShedGearAU`
- **Description:**
```text
Know which spanner to grab before you strip a soft brake fitting or bust a ratchet pawl. We compare 72-tooth 5-degree ratcheting arcs, standard ring ends for seized bolts, and 5-flat flare-nut spanners for hydraulic and fuel lines.

Metric ratcheting spanner sets: https://www.amazon.com.au/s?k=metric+ratcheting+spanner+set&tag=mp2-shed-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
General workshop information only. Wear eye protection and follow tool manufacturer safety instructions; use a licensed tradesperson where required.

#Shorts #DIYAustralia #MechanicsTools #HandTools #ShedGearAU
```
- **Pinned Comment:**
```text
Upgrading your metric spanner roll? Compare 72-tooth ratcheting spanner sets here: https://www.amazon.com.au/s?k=metric+ratcheting+spanner+set&tag=mp2-shed-22 (As an Amazon Associate, we may earn from qualifying purchases at no extra cost.)
```

| Gate | Status | Notes |
|---|---|---|
| Technical | PASS | 1080x1920 H.264/AAC, 32.23s, start 0.025s, -14.4 LUFS / peak -4.0 dB, Whisper 0.911, safe zone x=[60,900] y=[384,1440] |
| Originality & Policy | PASS | 5 distinct spec beats, custom 5°/30° protractor & 5-flat flare-nut jaw schematics, clean loop, workshop disclaimer |
| Disclosures | PASS | Exact Amazon Associates AU disclosure + live `mp2-shed-22` link in description & pinned comment; no fake prices/claims |
| Metadata | PASS | Title 51/60 chars, 5 hashtags, visibility='private' |
| Approval Lock | PASS | SHA-256 `a9dcacc42190...` locked, awaiting Nathan sign-off |

---

## 4. Short 6: Digital Multimeter CAT Ratings & 12V Ute Battery Checks

- **File Path:** `/workspace/MoneyPrinterV2/.mp/w1b2/shed_gear_au_w1b2_s06_multimeter.mp4`
- **SHA-256:** `e46063213c85c133fd874a435a49a266025b16fc7eb38941baaa2e1960487704`
- **Theme:** `highvis_electrical` | **Render Wall Time:** `16.68s`
- **ffprobe:** `1080x1920`, `h264` / `aac` (48000 Hz, 2ch), duration `38.23s`, size `8,516,929` bytes
- **Voice & Audio:** `edge-tts en-AU-WilliamNeural rate +7%` + procedural transition SFX (-24 dB); mean `-17.7 dB`, peak `-4.2 dB`, integrated `-14.6 LUFS`, start `0.029s`, silences >=0.75s: `0`
- **Whisper QC (`tiny.en`, int8):** similarity **`0.918`** (PASS >= 0.78) | **Captions:** 108 kinetic ASS word cues inside safe zone
- **Visibility:** `private` (Approve-First Locked)
- **Live Affiliate Link:** https://www.amazon.com.au/s?k=cat+iii+digital+multimeter&tag=mp2-shed-22

### Exact Metadata
- **Title (55/60 chars):** `Multimeter CAT Ratings & 12V Ute Battery Test Explained`
- **Hashtags:** `#Shorts #DIYAustralia #AutoElectrical #Multimeter #ShedGearAU`
- **Description:**
```text
Not all multimeters are safe in the shed. Learn what CAT II, CAT III, and CAT IV ratings and ceramic HRC fuses actually mean, plus the exact DC voltage readings for a healthy 12V ute battery and charging alternator.

CAT III digital multimeters: https://www.amazon.com.au/s?k=cat+iii+digital+multimeter&tag=mp2-shed-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
General 12V automotive and safety information only. In Australia, fixed 240V mains electrical work must only be carried out by a licensed electrician.

#Shorts #DIYAustralia #AutoElectrical #Multimeter #ShedGearAU
```
- **Pinned Comment:**
```text
Looking for a properly fused shed meter for 12V auto checks? Browse CAT III digital multimeters here: https://www.amazon.com.au/s?k=cat+iii+digital+multimeter&tag=mp2-shed-22 (As an Amazon Associate, we may earn from qualifying purchases at no extra cost.)
```

| Gate | Status | Notes |
|---|---|---|
| Technical | PASS | 1080x1920 H.264/AAC, 38.23s, start 0.029s, -14.6 LUFS / peak -4.2 dB, Whisper 0.918, safe zone x=[60,900] y=[384,1440] |
| Originality & Policy | PASS | 5 distinct spec beats, custom CAT II/III/IV & 12V LCD meter schematics, clean loop, **AU 240V licensed-electrician safety disclaimer** |
| Disclosures | PASS | Exact Amazon Associates AU disclosure + live `mp2-shed-22` link in description & pinned comment; no fake prices/claims |
| Metadata | PASS | Title 55/60 chars, 5 hashtags, visibility='private' |
| Approval Lock | PASS | SHA-256 `e46063213c85...` locked, awaiting Nathan sign-off |

---

## 5. Future Homelab Wishlist (`DrivenIdeaLab/MoneyPrinter-Lab`)
Capabilities we'd love in future batches (non-blocking for Batch 2):
1. **Local NanoBanana3 / Flux.1-schnell workshop B-roll & tool close-up stills** (photorealistic workbench macro backgrounds behind our safe-zone spec overlays, $0 API spend).
2. **Local GPU NVENC (`h264_nvenc`) + real-time 60fps compositor** for faster batch rendering and smoother micro-motion.
3. **Local open-source AU voice cloning / expressive TTS (Chatterbox / Kokoro / F5-TTS)** as an offline zero-network backup to `edge-tts` with richer workshop cadence.
4. **Local Foley/SFX pack generator (AudioGen / Stable Audio Open)** for subtle real-world wrench clicks, drill whirs, and multimeter beeps.
