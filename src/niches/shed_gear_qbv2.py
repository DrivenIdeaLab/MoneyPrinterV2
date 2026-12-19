"""Quality Bar v2 enforcement & MoneyPrinter-Lab homelab artifact loader for Shed Gear AU (MP2).

Enforces the 4 mandatory Quality Bar v2 standards for Batch 3 (Shorts #7-#10) onward:
1. Frame-1 visual proof (no text-card, chapter-title, or quote-card openers).
2. 1 verified live Amazon AU direct product link per commercial Short
   (https://www.amazon.com.au/dp/<ASIN>?tag=mp2-shed-22; rejects generic /s?k=... search links).
3. Strict copy-consistency QC:
   - Catches mismatched card labels vs body text (e.g. "Noise" label paired with "Wear" text).
   - Catches irrelevant copy-pasted disclaimers (e.g. torque disclaimers on non-torque topics,
     or 240V electrician disclaimers on pure mechanical hand-tool topics; requires 240V disclaimer
     on electrical/wiring topics).
   - Catches script <-> overlay drift (numeric specs & key terms shown on beat overlays must
     align with that beat's spoken narration).
4. Homelab artifact loader consuming rendered NanoBanana3 PNGs from
   MoneyPrinter-Lab/artifacts/mp2/ with strict production guard and graceful local fallback for tests.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Sequence

from PIL import Image, ImageDraw

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    ANY_URL_PATTERN,
    APPROVED_DIRECT_PRODUCT_URL_PATTERN,
    BANNED_FILLER_OPENINGS,
    MAX_TITLE_LENGTH,
    PRICE_CLAIM_PATTERN,
    ShortBeat,
    ShortSpec,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
)

DEFAULT_LAB_DIR = "/workspace/MoneyPrinter-Lab"

ALLOWED_FRAME1_MODES = ("visual_proof",)
REJECTED_FRAME1_MODES = ("text_card", "chapter_title", "quote_card")

GENERIC_SEARCH_URL_PATTERN = re.compile(
    r"https?://(?:www\.)?amazon\.com\.au/s\?", re.IGNORECASE
)
RATING_CLAIM_PATTERN = re.compile(
    r"\b\d(?:\.\d)?\s*(?:/\s*5|out of 5|stars?)\b", re.IGNORECASE
)

# Domain-coherence categories for card label vs body consistency checks.
# If a card label belongs to category A, and the body text references a conflicting
# category B without mentioning any keyword from category A, flag CARD_LABEL_MISMATCH.
LABEL_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "noise": ("noise", "decibel", "db", "quiet", "loud", "sound", "rattle", "vibration"),
    "wear": ("wear", "abrasion", "rust", "corrosion", "corrode", "blunt", "durability", "durable", "fray", "scratch"),
    "torque": ("torque", "nm", "newton", "ft-lb", "calibrate", "calibration", "click-type"),
    "voltage": ("volt", "voltage", "12v", "240v", "amp", "current", "circuit", "awg", "watt", "continuity"),
    "precision": ("precision", "accuracy", "0.01", "0.02", "resolution", "tolerance", "zero", "calibrate", "mm"),
    "price": ("price", "cost", "budget", "cheap", "expensive", "value", "dollar", "aud"),
    "weight": ("weight", "gram", "kg", "heavy", "lightweight", "mass"),
    "speed": ("speed", "rpm", "fast", "slow", "quick", "seconds", "rapid"),
}

# Pairs of categories that represent clear semantic mismatches if swapped between label & body
CONFLICTING_CATEGORY_PAIRS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"noise", "wear"}),
        frozenset({"noise", "price"}),
        frozenset({"noise", "precision"}),
        frozenset({"weight", "voltage"}),
        frozenset({"weight", "noise"}),
        frozenset({"price", "torque"}),
        frozenset({"speed", "wear"}),
        frozenset({"torque", "voltage"}),
    }
)

ELECTRICAL_TOPIC_KEYWORDS = (
    "wiring",
    "wire",
    "12v",
    "240v",
    "multimeter",
    "electrical",
    "crimper",
    "stripper",
    "terminal",
    "voltage",
    "circuit",
    "battery",
)

TORQUE_TOPIC_KEYWORDS = (
    "torque wrench",
    "torque spec",
    "torque",
    "newton metre",
    "nm range",
)

STOPWORDS = frozenset(
    {
        "the", "and", "for", "with", "that", "this", "from", "your", "into", "onto",
        "over", "when", "what", "will", "just", "only", "more", "than", "then", "them",
        "they", "have", "does", "dont", "stop", "keep", "make", "need", "best", "shed",
        "tool", "tools", "gear", "aussie", "right", "clean", "every", "first", "before",
    }
)


class MissingHomelabArtifactError(FileNotFoundError):
    """Raised in strict production mode when NanoBanana3 homelab PNGs are not yet present."""


@dataclass(frozen=True)
class QualityBarV2Plan:
    """Batch 3+ Short plan binding script, direct verified ASIN, and NanoBanana3 artifact slots."""

    short_code: str  # e.g. "s07"
    spec: ShortSpec
    theme_key: str
    asin: str
    product_title: str
    pick_reason: str
    frame1_mode: str = "visual_proof"
    artifact_slots: tuple[str, ...] = ("frame1", "scene2", "scene3")
    beat_to_slot: tuple[str, ...] = ("frame1", "scene2", "scene2", "scene3", "scene3")
    voice: str = "en-AU-WilliamNeural"
    rate: str = "+7%"


@dataclass(frozen=True)
class ArtifactResolution:
    short_code: str
    slot: str
    expected_path: str
    job_file: str
    source: str  # "homelab_artifact" | "local_fallback"
    path: Optional[str]


@dataclass(frozen=True)
class QualityBarV2Report:
    slug: str
    passed: bool
    link_issues: tuple[str, ...] = ()
    copy_issues: tuple[str, ...] = ()
    metadata_issues: tuple[str, ...] = ()

    @property
    def all_issues(self) -> tuple[str, ...]:
        return self.link_issues + self.copy_issues + self.metadata_issues


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower()))


def _detect_categories(text: str) -> set[str]:
    low = text.lower()
    found: set[str] = set()
    for cat, keywords in LABEL_CATEGORY_KEYWORDS.items():
        if any(re.search(rf"\b{re.escape(kw)}\b", low) for kw in keywords):
            found.add(cat)
    return found


def _extract_numeric_tokens(text: str) -> set[str]:
    """Extract normalized numbers (e.g. '150', '0.01', '10', '12', '240') for drift checks."""
    return set(re.findall(r"(?<![a-zA-Z0-9])\d+(?:\.\d+)?", text))


def validate_direct_amazon_au_link(spec: ShortSpec) -> list[str]:
    """Enforce 1 verified live https://www.amazon.com.au/dp/<ASIN>?tag=mp2-shed-22 per commercial Short."""
    issues: list[str] = []
    combined = f"{spec.title}\n{spec.description}\n{spec.pinned_comment}\n{spec.full_script}"

    # Reject generic Amazon AU search links anywhere
    if GENERIC_SEARCH_URL_PATTERN.search(spec.affiliate_url) or GENERIC_SEARCH_URL_PATTERN.search(combined):
        issues.append("DIRECT_LINK_REQUIRED: generic Amazon AU /s?k=... search link is forbidden under Quality Bar v2")

    if not spec.affiliate_url or not APPROVED_DIRECT_PRODUCT_URL_PATTERN.match(spec.affiliate_url):
        issues.append(
            f"INVALID_DIRECT_URL: affiliate_url '{spec.affiliate_url}' must match "
            "https://www.amazon.com.au/dp/<10-char-ASIN>?tag=mp2-shed-22"
        )

    # Check exact single unique URL across description & pinned comment
    found_urls = [u.rstrip(").,;!") for u in ANY_URL_PATTERN.findall(combined)]
    unique_urls = sorted(set(found_urls))
    for url in unique_urls:
        if not APPROVED_DIRECT_PRODUCT_URL_PATTERN.match(url):
            issues.append(f"UNAPPROVED_URL: '{url}' is not a direct Amazon AU dp/<ASIN>?tag=mp2-shed-22 URL")
    if len(unique_urls) != 1:
        issues.append(
            f"PRODUCT_LINK_COUNT: expected exactly 1 unique Amazon AU product link per commercial Short, found {len(unique_urls)}"
        )

    if spec.affiliate_url:
        if spec.affiliate_url not in spec.description:
            issues.append("DESCRIPTION_MISSING_LINK: Description must contain the verified direct Amazon AU dp/<ASIN> link")
        if spec.affiliate_url not in spec.pinned_comment:
            issues.append("PINNED_COMMENT_MISSING_LINK: Pinned comment must contain the verified direct Amazon AU dp/<ASIN> link")

    if AFFILIATE_DISCLOSURE not in spec.description:
        issues.append("DESCRIPTION_MISSING_DISCLOSURE: Description missing exact Amazon Associates AU disclosure")
    if AFFILIATE_DISCLOSURE not in spec.pinned_comment:
        issues.append("PINNED_COMMENT_MISSING_DISCLOSURE: Pinned comment missing exact Amazon Associates AU disclosure")

    if PRICE_CLAIM_PATTERN.search(combined):
        issues.append("FABRICATED_PRICE_CLAIM: Do not hardcode live prices in Short scripts or metadata")
    if RATING_CLAIM_PATTERN.search(combined):
        issues.append("FABRICATED_RATING_CLAIM: Do not hardcode star ratings in Short scripts or metadata")

    return issues


def _check_card_label_coherence(beat: ShortBeat) -> list[str]:
    """Catch mismatched card labels vs body text (e.g. 'Noise' label paired with 'Wear' text)."""
    issues: list[str] = []
    pairs: list[tuple[str, str, str]] = []
    for label, val, sub in beat.stats:
        pairs.append(("stat", label, f"{val} {sub}".strip()))
    for tag, line in beat.checklist:
        pairs.append(("checklist", tag, line.strip()))

    for kind, label, body in pairs:
        if not label.strip() or not body.strip():
            issues.append(f"BEAT_{beat.beat_id}_EMPTY_CARD: empty {kind} label or body")
            continue
        label_cats = _detect_categories(label)
        body_cats = _detect_categories(body)
        if not label_cats or not body_cats:
            continue
        # If body contains none of the label's categories and hits a conflicting category -> mismatch
        if not (label_cats & body_cats):
            for lc in label_cats:
                for bc in body_cats:
                    if frozenset({lc, bc}) in CONFLICTING_CATEGORY_PAIRS:
                        issues.append(
                            f"CARD_LABEL_MISMATCH (beat {beat.beat_id}): label '{label}' ({lc}) "
                            f"conflicts with body '{body}' ({bc})"
                        )
    return issues


def _check_disclaimer_relevance(
    spec: ShortSpec,
    require_electrical_disclaimer: Optional[bool] = None,
) -> list[str]:
    """Catch irrelevant copy-pasted disclaimers and enforce required 240V electrical disclaimers."""
    issues: list[str] = []
    topic_blob = f"{spec.topic} {spec.title} {spec.full_script}".lower()
    disclaimer_blob = f"{spec.safety_disclaimer} {spec.description}".lower()

    is_torque_topic = any(kw in topic_blob for kw in TORQUE_TOPIC_KEYWORDS)
    if not is_torque_topic and "torque" in spec.safety_disclaimer.lower():
        issues.append(
            "IRRELEVANT_TORQUE_DISCLAIMER: torque disclaimer found on a non-torque topic"
        )

    is_electrical_topic = (
        require_electrical_disclaimer
        if require_electrical_disclaimer is not None
        else any(re.search(rf"\b{re.escape(kw)}\b", topic_blob) for kw in ELECTRICAL_TOPIC_KEYWORDS)
    )
    has_240v = "240v" in disclaimer_blob
    has_electrician = "licensed electrician" in disclaimer_blob

    if is_electrical_topic:
        if not (has_240v and has_electrician):
            issues.append(
                "MISSING_ELECTRICAL_DISCLAIMER: electrical/wiring topic must include AU 240V licensed electrician safety note"
            )
    else:
        if has_240v or has_electrician:
            issues.append(
                "IRRELEVANT_ELECTRICAL_DISCLAIMER: 240V licensed-electrician disclaimer pasted onto non-electrical tool topic"
            )

    if spec.safety_disclaimer.strip() and spec.safety_disclaimer not in spec.description:
        issues.append("DESCRIPTION_MISSING_SAFETY_DISCLAIMER: Description must include the Short's safety_disclaimer")

    return issues


def _check_script_overlay_drift(beat: ShortBeat) -> list[str]:
    """Verify on-screen beat overlays align with the beat's spoken narration."""
    issues: list[str] = []
    narration_tokens = _tokenize(beat.narration)
    narration_nums = _extract_numeric_tokens(beat.narration)

    overlay_parts = [beat.headline, beat.caption]
    for label, val, sub in beat.stats:
        overlay_parts.extend([label, val, sub])
    for tag, line in beat.checklist:
        overlay_parts.extend([tag, line])
    overlay_parts.extend(beat.left_points)
    overlay_parts.extend(beat.right_points)
    overlay_text = " ".join(p for p in overlay_parts if p)

    # 1. Numeric specs on screen (excluding beat step numbers like "1", "2", "3") should appear in narration
    overlay_nums = _extract_numeric_tokens(overlay_text)
    meaningful_nums = {n for n in overlay_nums if float(n) >= 4 or "." in n or n == "0"}
    missing_nums = sorted(n for n in meaningful_nums if n not in narration_nums)
    if missing_nums:
        issues.append(
            f"SCRIPT_OVERLAY_NUMBER_DRIFT (beat {beat.beat_id}): overlay number(s) {missing_nums} "
            "not mentioned in beat narration"
        )

    # 2. Headline + caption must share meaningful lexical overlap with narration
    hc_tokens = {t for t in _tokenize(f"{beat.headline} {beat.caption}") if len(t) >= 3 and t not in STOPWORDS}
    if hc_tokens and not (hc_tokens & narration_tokens):
        issues.append(
            f"SCRIPT_OVERLAY_LEXICAL_DRIFT (beat {beat.beat_id}): headline/caption '{beat.headline} | {beat.caption}' "
            "shares no content keywords with spoken narration"
        )

    return issues


def copy_consistency_check(
    spec: ShortSpec,
    *,
    frame1_mode: str = "visual_proof",
    require_electrical_disclaimer: Optional[bool] = None,
) -> list[str]:
    """Run all Quality Bar v2 copy-consistency, disclaimer, drift, and Frame-1 checks."""
    issues: list[str] = []

    # 1. Frame-1 visual proof gate (no text-card openers)
    if frame1_mode not in ALLOWED_FRAME1_MODES:
        issues.append(
            f"FRAME1_VISUAL_PROOF_REQUIRED: frame1_mode='{frame1_mode}' rejected; "
            "Quality Bar v2 requires 'visual_proof' (no text-card, chapter-title, or quote-card openers)"
        )

    # 2. Opening hook anti-slop guard
    script_lower = spec.full_script.lower().strip()
    if any(script_lower.startswith(filler) for filler in BANNED_FILLER_OPENINGS):
        issues.append("BANNED_FILLER_OPENING: script opens with a banned generic filler phrase")

    # 3. Irrelevant / missing disclaimer check
    issues.extend(_check_disclaimer_relevance(spec, require_electrical_disclaimer=require_electrical_disclaimer))

    # 4. Per-beat card-label coherence + script <-> overlay drift
    for beat in spec.beats:
        issues.extend(_check_card_label_coherence(beat))
        issues.extend(_check_script_overlay_drift(beat))

    return issues


def validate_quality_bar_v2(
    plan: QualityBarV2Plan,
    *,
    require_electrical_disclaimer: Optional[bool] = None,
) -> QualityBarV2Report:
    """Run full Quality Bar v2 validation on a Batch 3+ Short plan."""
    spec = plan.spec
    link_issues = validate_direct_amazon_au_link(spec)
    copy_issues = copy_consistency_check(
        spec,
        frame1_mode=plan.frame1_mode,
        require_electrical_disclaimer=require_electrical_disclaimer,
    )
    meta_issues: list[str] = []
    if len(spec.title) > MAX_TITLE_LENGTH:
        meta_issues.append(f"TITLE_TOO_LONG: {len(spec.title)} > {MAX_TITLE_LENGTH} chars")
    if spec.visibility != "private":
        meta_issues.append(f"APPROVE_FIRST_VIOLATION: visibility='{spec.visibility}' must remain 'private'")
    if len(spec.beats) < 5:
        meta_issues.append(f"TOO_FEW_BEATS: {len(spec.beats)} < 5")
    if not plan.pick_reason.strip():
        meta_issues.append("MISSING_PICK_REASON: commercial Short must state one clear spec-based reason to pick the tool")
    if len(plan.beat_to_slot) != len(spec.beats):
        meta_issues.append(
            f"BEAT_SLOT_MAP_MISMATCH: beat_to_slot has {len(plan.beat_to_slot)} entries for {len(spec.beats)} beats"
        )
    if plan.beat_to_slot and plan.beat_to_slot[0] != "frame1":
        meta_issues.append("FRAME1_SLOT_MISMATCH: Beat 1 must map to artifact slot 'frame1'")

    all_ok = not (link_issues or copy_issues or meta_issues)
    return QualityBarV2Report(
        slug=spec.slug,
        passed=all_ok,
        link_issues=tuple(link_issues),
        copy_issues=tuple(copy_issues),
        metadata_issues=tuple(meta_issues),
    )


class HomelabArtifactLoader:
    """Consumes rendered NanoBanana3 images from MoneyPrinter-Lab/artifacts/mp2/."""

    def __init__(self, lab_dir: Optional[str | Path] = None) -> None:
        base = lab_dir or os.environ.get("MONEYPRINTER_LAB_DIR") or DEFAULT_LAB_DIR
        self.lab_dir = Path(base)
        self.artifacts_dir = self.lab_dir / "artifacts" / "mp2"
        self.jobs_dir = self.lab_dir / "jobs" / "mp2"

    def expected_scene_path(self, short_code: str, slot: str) -> Path:
        return self.artifacts_dir / "w1b3" / f"mp2-{short_code}-{slot}.png"

    def expected_job_path(self, short_code: str, slot: str) -> Path:
        return self.jobs_dir / f"mp2-{short_code}-{slot}.job.json"

    def expected_brand_path(self, asset: str) -> Path:
        # asset: "avatar" | "banner"
        return self.artifacts_dir / "brand" / f"mp2-brand-{asset}.png"

    def resolve_beat_image(
        self,
        short_code: str,
        slot: str,
        *,
        strict_artifacts: bool = True,
        allow_local_fallback: bool = False,
    ) -> ArtifactResolution:
        expected = self.expected_scene_path(short_code, slot)
        job_path = self.expected_job_path(short_code, slot)
        if expected.is_file() and expected.stat().st_size > 0:
            return ArtifactResolution(
                short_code=short_code,
                slot=slot,
                expected_path=str(expected),
                job_file=str(job_path),
                source="homelab_artifact",
                path=str(expected),
            )
        if strict_artifacts or not allow_local_fallback:
            raise MissingHomelabArtifactError(
                f"Homelab NanoBanana3 artifact not ready: {expected} "
                f"(queued job: {job_path}). Wait for homelab render or pass "
                "strict_artifacts=False, allow_local_fallback=True for dry-run tests."
            )
        return ArtifactResolution(
            short_code=short_code,
            slot=slot,
            expected_path=str(expected),
            job_file=str(job_path),
            source="local_fallback",
            path=None,
        )

    def resolve_plan_artifacts(
        self,
        plan: QualityBarV2Plan,
        *,
        strict_artifacts: bool = True,
        allow_local_fallback: bool = False,
    ) -> list[ArtifactResolution]:
        return [
            self.resolve_beat_image(
                plan.short_code,
                slot,
                strict_artifacts=strict_artifacts,
                allow_local_fallback=allow_local_fallback,
            )
            for slot in plan.artifact_slots
        ]

    def load_image_canvas(
        self,
        resolution: ArtifactResolution,
        *,
        fallback_color: tuple[int, int, int] = (11, 18, 32),
    ) -> Image.Image:
        """Load a 1080x1920 photorealistic artifact (center-cropped/resized cleanly) or dark canvas fallback."""
        if resolution.path and os.path.isfile(resolution.path):
            with Image.open(resolution.path) as raw:
                img = raw.convert("RGB")
                if img.size != (VIDEO_WIDTH, VIDEO_HEIGHT):
                    # Aspect-preserving cover crop to 1080x1920
                    src_w, src_h = img.size
                    scale = max(VIDEO_WIDTH / src_w, VIDEO_HEIGHT / src_h)
                    new_w = max(VIDEO_WIDTH, int(round(src_w * scale)))
                    new_h = max(VIDEO_HEIGHT, int(round(src_h * scale)))
                    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    left = (new_w - VIDEO_WIDTH) // 2
                    top = (new_h - VIDEO_HEIGHT) // 2
                    img = resized.crop((left, top, left + VIDEO_WIDTH, top + VIDEO_HEIGHT))
                return img

        canvas = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), fallback_color)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, 0, VIDEO_WIDTH, 16], fill=(245, 158, 11))
        return canvas
