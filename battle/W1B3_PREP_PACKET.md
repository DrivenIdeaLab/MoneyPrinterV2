# Shed Gear AU (@ShedGearAU) — Week 1 Batch 3 Prep Packet (Quality Bar v2)

- **Bot:** MP2 (`DrivenIdeaLab/MoneyPrinterV2`, branch `battle/w1b3-quality-bar-v2`)
- **Homelab Job Queue PR:** https://github.com/DrivenIdeaLab/MoneyPrinter-Lab/pull/1 (branch `mp2/w1b3-nanobanana3-jobs`, commit `ec932d6`, 14 schema-validated `nanobanana3` jobs)
- **Status:** Prep complete & unit-tested; **0 public uploads, 0 text-card finals rendered** — waiting on homelab NanoBanana3 PNGs in `MoneyPrinter-Lab/artifacts/mp2/` before final Batch 3 MP4 renders.
- **External Spend:** $0.00 AUD | **Outreach:** OFF

---

## Quality Bar v2 Controls Implemented (`src/niches/shed_gear_qbv2.py`)

1. **Frame-1 visual proof gate:** Enforces `frame1_mode == "visual_proof"`; rejects `text_card`, `chapter_title`, and `quote_card` openers.
2. **Direct verified Amazon AU link validator (`validate_direct_amazon_au_link`):** Strictly requires `^https://www\.amazon\.com\.au/dp/[A-Z0-9]{10}\?tag=mp2-shed-22$` (1 unique product link per commercial Short in both Description & Pinned Comment alongside exact plain-English Amazon Associates AU disclosure). Rejects generic `/s?k=...` search links, hardcoded prices, and star ratings.
3. **Strict copy-consistency QC (`copy_consistency_check`):**
   - **Card label coherence:** Flags conflicting label/body pairs (e.g., `"Noise"` label paired with `"Wear"` body text).
   - **Irrelevant disclaimer guard:** Rejects torque disclaimers on non-torque topics and 240V electrician disclaimers on mechanical hand-tool topics; requires AU 240V licensed-electrician safety note on electrical/wiring topics (Short #9).
   - **Script ↔ overlay drift:** Checks that numeric specs and key terms in on-screen beat overlays align with that beat's spoken narration.
4. **Homelab artifact loader (`HomelabArtifactLoader`):** Maps each Short's scene slots to `MoneyPrinter-Lab/artifacts/mp2/w1b3/mp2-<code_id>-<slot>.png` with `strict_artifacts=True` production lock (blocks accidental text-card renders before NanoBanana3 images arrive) and `allow_local_fallback=True` for unit tests / dry runs.

---

## Batch 3 Shorts #7–#10 (Zero Overlap with Shorts #1–#6)

| Short | Title (≤60 chars) | Topic | Verified Live Amazon AU Product URL | Product Name & Spec-Based Pick Reason | Expected Homelab Artifacts (`artifacts/mp2/w1b3/`) |
|---|---|---|---|---|---|
| **#7 (`s07`)** | `Snapped a Bolt Flush? Use Left-Hand Bits First` (46c) | Stripped bolt removal: left-hand cobalt bits + spiral extractors | `https://www.amazon.com.au/dp/B000F9ANQW?tag=mp2-shed-22` | **Neiko 01925A 10-Piece Screw Extractor & Left-Hand Drill Bit Set** — Pairs 5 spiral-flute alloy extractors with 5 matched left-hand cobalt HSS bits so drilling in reverse often walks a snapped bolt out before tapping an extractor in. | `mp2-s07-frame1.png`, `mp2-s07-scene2.png`, `mp2-s07-scene3.png` |
| **#8 (`s08`)** | `Plastic vs Stainless 150mm Digital Calipers` (43c) | 150mm stainless steel digital vernier calipers (0.01mm, 4-way jaws) | `https://www.amazon.com.au/dp/B08ZXVLN98?tag=mp2-shed-22` | **KETOTEK 150mm IP54 Stainless Steel Digital Caliper** — Hardened stainless beam with IP54 dust/splash resistance and 0.01mm resolution across inside, outside, depth, and step jaws; holds zero better than flexy plastic calipers. | `mp2-s08-frame1.png`, `mp2-s08-scene2.png`, `mp2-s08-scene3.png` |
| **#9 (`s09`)** | `Stop Twist-and-Tape 12V Trailer Wiring` (38c) | 12V auto/trailer wiring: self-adjusting strippers + full-cycle ratcheting crimpers (with AU 240V licensed-electrician note) | `https://www.amazon.com.au/dp/B08VVX6PWJ?tag=mp2-shed-22` | **Klein Tools 2-Piece Wire Stripper & Ratcheting Crimper Kit (10–22 AWG)** — Pairs a self-adjusting stripper with a dedicated full-cycle ratcheting crimper so jaws won't release until insulated terminals reach full compression. | `mp2-s09-frame1.png`, `mp2-s09-scene2.png`, `mp2-s09-scene3.png` |
| **#10 (`s10`)** | `Stop Losing 10mm Bolts in the Engine Bay` (40c) | Rubber-coated stainless magnetic parts trays for paint-safe vertical hold | `https://www.amazon.com.au/dp/B08BWLTK1D?tag=mp2-shed-22` | **HORUSDY 4-Piece Heavy-Duty Stainless Magnetic Parts Tray Set** — Heavy-duty stainless steel trays with rubber-coated magnetic bases cling vertically without scratching paint, mixing 24cm rectangular and 11.4cm round trays. | `mp2-s10-frame1.png`, `mp2-s10-scene2.png`, `mp2-s10-scene3.png` |

---

## Channel Branding Jobs Queued (`MoneyPrinter-Lab/jobs/mp2/`)

- `jobs/mp2/mp2-brand-avatar.job.json` → `artifacts/mp2/brand/mp2-brand-avatar.png` (`800x800`, circular-crop-safe workshop emblem)
- `jobs/mp2/mp2-brand-banner.job.json` → `artifacts/mp2/brand/mp2-brand-banner.png` (`2560x1440`, centered within YouTube `1546x423` universal safe zone)
