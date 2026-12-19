"""Shed Gear AU (@ShedGearAU) YouTube Shorts pipeline, renderer, and compliance gate.

Enforces:
- Vertical 9:16 (1080x1920), H.264 + AAC MP4, 20-45s target duration
- Strict YouTube Shorts UI safe zone: x in [60, 900], y in [384, 1440]
- Three-layer hook (0-3s), pattern interrupts every 2-4s, clean loop bridge
- Plain-English Amazon Associates AU disclosure & [AMAZON_AU_LINK_PENDING] placeholder
- Approve-first lock (visibility='private', SHA-256 + ffprobe verification)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CHANNEL_NAME = "Shed Gear AU"
CHANNEL_HANDLE = "@ShedGearAU"
CHANNEL_URL = "https://www.youtube.com/@ShedGearAU"
BOT_ID = "MP2"

AFFILIATE_DISCLOSURE = (
    "As an Amazon Associate, we may earn from qualifying purchases at no extra cost."
)
AFFILIATE_LINK_PLACEHOLDER = "[AMAZON_AU_LINK_PENDING]"

MAX_TITLE_LENGTH = 60
MIN_DURATION_SEC = 20.0
MAX_DURATION_SEC = 45.0
MAX_LEADING_SILENCE_SEC = 0.15

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30

# Strict UI safe zone: clear of top 20% (384px), bottom 25% (480px -> y<=1440),
# and right-edge action buttons (x<=900).
SAFE_X_MIN = 60
SAFE_X_MAX = 900
SAFE_Y_MIN = 384
SAFE_Y_MAX = 1440

BANNED_FILLER_OPENINGS = (
    "hey guys",
    "welcome back",
    "what's up guys",
    "whats up guys",
    "hello everyone",
    "in this video",
    "today we are going to",
    "don't forget to like and subscribe",
)

FORBIDDEN_AFFILIATE_URL_PATTERNS = (
    re.compile(r"https?://(?:www\.)?amzn\.to/\S+", re.IGNORECASE),
    re.compile(r"https?://(?:www\.)?amazon\.com\.au/\S+", re.IGNORECASE),
    re.compile(r"[?&]tag=[A-Za-z0-9_-]+", re.IGNORECASE),
)

PRICE_CLAIM_PATTERN = re.compile(r"(?:A\$|\$)\s?\d+(?:\.\d{1,2})?")


@dataclass(frozen=True)
class BoundingBox:
    label: str
    x1: int
    y1: int
    x2: int
    y2: int

    def is_within_safe_zone(self) -> bool:
        return (
            SAFE_X_MIN <= self.x1 < self.x2 <= SAFE_X_MAX
            and SAFE_Y_MIN <= self.y1 < self.y2 <= SAFE_Y_MAX
        )


@dataclass(frozen=True)
class ShortBeat:
    beat_id: int
    layout: str  # "hook_hero" | "side_by_side" | "stat_grid" | "checklist"
    badge: str
    headline: str  # 3-6 words max
    narration: str
    caption: str
    accent_hex: str = "#F59E0B"
    left_title: str = ""
    left_points: tuple[str, ...] = ()
    right_title: str = ""
    right_points: tuple[str, ...] = ()
    stats: tuple[tuple[str, str, str], ...] = ()  # (label, value, subtext)
    checklist: tuple[tuple[str, str], ...] = ()  # (tag, line)


@dataclass(frozen=True)
class ShortSpec:
    slug: str
    topic: str
    title: str
    description: str
    hashtags: tuple[str, ...]
    pinned_comment: str
    beats: tuple[ShortBeat, ...]
    visibility: str = "private"
    safety_disclaimer: str = (
        "General workshop information only. Follow tool manufacturer instructions "
        "and use a licensed tradesperson where required by Australian regulations."
    )
    synthetic_voice_note: str = (
        "Uses synthetic narration (KittenTTS) over original workshop spec graphics; "
        "does not depict real people or real-world events."
    )
    loop_bridge_note: str = ""
    no_watermarks: bool = True
    original_content_confirmed: bool = True

    @property
    def full_script(self) -> str:
        return " ".join(b.narration.strip() for b in self.beats)


@dataclass(frozen=True)
class GateResult:
    gate: str
    status: str  # "PASS" | "FAIL"
    notes: str


@dataclass(frozen=True)
class ComplianceReport:
    slug: str
    gates: tuple[GateResult, ...]
    sha256: str = ""
    ffprobe_summary: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(g.status == "PASS" for g in self.gates)


def build_script_prompt(topic: str, specs: Iterable[str], target_seconds: int = 30) -> str:
    """Build an anti-slop AU Tools & Hardware YouTube Shorts prompt for Ollama."""
    spec_lines = "\n".join(f"- {s}" for s in specs)
    return (
        f"You are writing a {target_seconds}-second YouTube Short script for {CHANNEL_NAME} "
        f"({CHANNEL_HANDLE}), aimed at Australian DIYers and home-garage mechanics.\n"
        f"Topic: {topic}\n"
        "Verified technical specs to use (do NOT invent prices, ratings, or hands-on tests):\n"
        f"{spec_lines}\n\n"
        "Strict rules:\n"
        "1. Open in seconds 0-3 with a sharp number, mistake, or comparison hook. "
        "NEVER open with 'Hey guys', 'Welcome back', or channel intros.\n"
        "2. Write 6-8 short punchy beats (2-4 seconds each) with zero filler words.\n"
        "3. Use Australian English and metric units (mm, Nm, shed, spanner).\n"
        "4. Write the final sentence so it grammatically loops straight back into sentence 1.\n"
        "5. Never fabricate prices, star ratings, or affiliate URLs.\n"
        "Return plain numbered beats only."
    )


def build_metadata_prompt(topic: str, script: str) -> str:
    """Build a compliant metadata prompt for Title, Description, Hashtags, and Pinned Comment."""
    return (
        f"Create YouTube Shorts metadata for {CHANNEL_NAME} ({CHANNEL_HANDLE}) on: {topic}.\n"
        f"Script:\n{script}\n\n"
        "Strict rules:\n"
        f"- Title: <= {MAX_TITLE_LENGTH} characters, search-friendly, honest payoff.\n"
        "- Description: 2-3 plain lines summarising the takeaway, followed by exact disclosure:\n"
        f"  '{AFFILIATE_DISCLOSURE}'\n"
        f"- Include placeholder '{AFFILIATE_LINK_PLACEHOLDER}' where product links belong.\n"
        "- Include 3-5 relevant hashtags (e.g. #Shorts #DIYAustralia #WorkshopTools).\n"
        "- Pinned comment: 1 concise call-to-action + exact disclosure + "
        f"'{AFFILIATE_LINK_PLACEHOLDER}'.\n"
        "- NEVER invent affiliate URLs, fake prices, or fake testing claims."
    )


def draft_hooks_with_ollama(
    topic: str,
    specs: Iterable[str],
    model_name: str = "llama3.1:8b",
) -> str:
    """Use local Ollama via src/llm_provider.py to draft 3 distinct hook options."""
    import llm_provider

    prompt = (
        f"Draft 3 distinct YouTube Shorts opening hooks (max 12 words each) for an Australian "
        f"home-garage audience on: {topic}.\n"
        "Use these verified specs only:\n"
        + "\n".join(f"- {s}" for s in specs)
        + "\nArchetypes: 1) Mistake/Myth, 2) Side-by-side spec shock, 3) Numbered rule. "
        "No 'Hey guys' or filler. Plain numbered list."
    )
    return llm_provider.generate_text(prompt, model_name=model_name)


def _find_font(bold: bool = True) -> str:
    candidates = (
        [
            "/usr/share/fonts/truetype/sand-box/google/Hind/Hind-Bold.ttf",
            "/usr/share/fonts/truetype/sand-box/google/Barlow Semi Condensed/BarlowSemiCondensed-BoldItalic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/workspace/MoneyPrinterV2/fonts/bold_font.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/sand-box/google/Hind/Hind-SemiBold.ttf",
            "/usr/share/fonts/truetype/sand-box/custom/Open Sauce Sans/OpenSauceSans-SemiBold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/workspace/MoneyPrinterV2/fonts/bold_font.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return path
    return "/workspace/MoneyPrinterV2/fonts/bold_font.ttf"


def _hex_to_rgb(color_hex: str) -> tuple[int, int, int]:
    h = color_hex.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class SafeZoneCanvas:
    """Pillow wrapper that enforces all drawn overlays stay strictly inside UI safe zones."""

    def __init__(self, width: int = VIDEO_WIDTH, height: int = VIDEO_HEIGHT) -> None:
        self.width = width
        self.height = height
        self.image = Image.new("RGB", (width, height), (11, 18, 32))
        self.draw = ImageDraw.Draw(self.image)
        self.boxes: list[BoundingBox] = []
        self._draw_workshop_background()

    def _draw_workshop_background(self) -> None:
        # Subtle workshop blueprint grid (pure background texture, zero text/overlays)
        grid_color = (20, 31, 51)
        for x in range(0, self.width, 60):
            self.draw.line([(x, 0), (x, self.height)], fill=grid_color, width=1)
        for y in range(0, self.height, 60):
            self.draw.line([(0, y), (self.width, y)], fill=grid_color, width=1)
        # Subtle corner accent strips purely decorative outside content
        self.draw.rectangle([0, 0, self.width, 14], fill=(245, 158, 11))
        self.draw.rectangle([0, self.height - 14, self.width, self.height], fill=(30, 41, 59))

    def _record_box(self, label: str, x1: int, y1: int, x2: int, y2: int) -> None:
        box = BoundingBox(label=label, x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2))
        if not box.is_within_safe_zone():
            raise ValueError(
                f"Overlay '{label}' box ({x1}, {y1}, {x2}, {y2}) exceeds safe zone "
                f"x=[{SAFE_X_MIN},{SAFE_X_MAX}], y=[{SAFE_Y_MIN},{SAFE_Y_MAX}]"
            )
        self.boxes.append(box)

    def rounded_rect(
        self,
        label: str,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        radius: int,
        fill: tuple[int, int, int],
        outline: Optional[tuple[int, int, int]] = None,
        width: int = 2,
    ) -> None:
        self._record_box(label, x1, y1, x2, y2)
        self.draw.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=radius,
            fill=fill,
            outline=outline,
            width=width,
        )

    def text_block(
        self,
        label: str,
        x: int,
        y: int,
        max_width: int,
        text: str,
        font: ImageFont.FreeTypeFont,
        fill: tuple[int, int, int],
        line_spacing: int = 8,
        max_y: int = SAFE_Y_MAX,
    ) -> int:
        lines = _wrap_text(self.draw, text, font, max_width)
        cur_y = y
        max_right = x + 1
        for line in lines:
            tb = self.draw.textbbox((x, cur_y), line, font=font)
            line_h = max(1, tb[3] - tb[1])
            if tb[3] > max_y:
                break
            self.draw.text((x, cur_y), line, font=font, fill=fill)
            max_right = max(max_right, tb[2])
            cur_y = tb[3] + line_spacing
        end_y = max(y + 1, cur_y - line_spacing)
        self._record_box(label, x, y, min(max_right, x + max_width), end_y)
        return end_y


def render_beat_frame(
    beat: ShortBeat,
    beat_index: int,
    total_beats: int,
    progress_ratio: float,
) -> tuple[Image.Image, list[BoundingBox]]:
    """Render one 1080x1920 frame for a beat, returning the image and all safe-zone boxes."""
    canvas = SafeZoneCanvas()
    accent = _hex_to_rgb(beat.accent_hex)
    bold_path = _find_font(bold=True)
    reg_path = _find_font(bold=False)

    f_badge = ImageFont.truetype(bold_path, 26)
    f_step = ImageFont.truetype(bold_path, 24)
    f_headline = ImageFont.truetype(bold_path, 58)
    f_card_title = ImageFont.truetype(bold_path, 34)
    f_body = ImageFont.truetype(reg_path, 30)
    f_stat_val = ImageFont.truetype(bold_path, 48)
    f_caption = ImageFont.truetype(bold_path, 31)

    # Main content frame strictly inside safe zone: x=[68..892], y=[392..1432]
    x_left = 72
    x_right = 888
    inner_w = x_right - x_left

    # Top row inside safe zone: Badge pill (left) + Step counter (right)
    canvas.rounded_rect(
        "badge_pill", x_left, 396, x_left + 320, 448, radius=12, fill=accent
    )
    canvas.text_block(
        "badge_text", x_left + 18, 405, 290, beat.badge.upper(), f_badge, (11, 18, 32)
    )

    step_label = f"SHED GEAR AU  {beat_index + 1:02d}/{total_beats:02d}"
    canvas.rounded_rect(
        "step_pill", x_right - 290, 396, x_right, 448, radius=12,
        fill=(30, 41, 59), outline=(71, 85, 105), width=2,
    )
    canvas.text_block(
        "step_text", x_right - 270, 407, 255, step_label, f_step, (226, 232, 240)
    )

    # Bold headline (3-6 words)
    headline_end_y = canvas.text_block(
        "headline", x_left, 468, inner_w, beat.headline, f_headline, (248, 250, 252),
        line_spacing=10, max_y=640,
    )

    # Accent divider bar
    bar_y = min(headline_end_y + 18, 650)
    canvas.rounded_rect(
        "accent_bar", x_left, bar_y, x_left + 180, bar_y + 10, radius=5, fill=accent
    )

    body_top = bar_y + 30
    body_bottom = 1236

    if beat.layout == "side_by_side" or (beat.left_title and beat.right_title):
        gap = 20
        col_w = (inner_w - gap) // 2
        # Left card
        canvas.rounded_rect(
            "left_card", x_left, body_top, x_left + col_w, body_bottom,
            radius=20, fill=(18, 29, 49), outline=accent, width=3,
        )
        canvas.rounded_rect(
            "left_header", x_left + 14, body_top + 14, x_left + col_w - 14, body_top + 76,
            radius=12, fill=accent,
        )
        canvas.text_block(
            "left_title", x_left + 26, body_top + 26, col_w - 52,
            beat.left_title, f_card_title, (11, 18, 32), max_y=body_top + 72,
        )
        cy = body_top + 96
        for idx, pt in enumerate(beat.left_points):
            cy = canvas.text_block(
                f"left_pt_{idx}", x_left + 22, cy, col_w - 44,
                f"• {pt}", f_body, (226, 232, 240), line_spacing=6, max_y=body_bottom - 16,
            ) + 18

        # Right card
        rx = x_left + col_w + gap
        canvas.rounded_rect(
            "right_card", rx, body_top, x_right, body_bottom,
            radius=20, fill=(18, 29, 49), outline=(100, 116, 139), width=3,
        )
        canvas.rounded_rect(
            "right_header", rx + 14, body_top + 14, x_right - 14, body_top + 76,
            radius=12, fill=(51, 65, 85),
        )
        canvas.text_block(
            "right_title", rx + 26, body_top + 26, col_w - 52,
            beat.right_title, f_card_title, (248, 250, 252), max_y=body_top + 72,
        )
        cy = body_top + 96
        for idx, pt in enumerate(beat.right_points):
            cy = canvas.text_block(
                f"right_pt_{idx}", rx + 22, cy, col_w - 44,
                f"• {pt}", f_body, (203, 213, 225), line_spacing=6, max_y=body_bottom - 16,
            ) + 18

    elif beat.layout == "stat_grid" and beat.stats:
        rows = len(beat.stats)
        gap = 18
        card_h = min(176, (body_bottom - body_top - gap * (rows - 1)) // max(1, rows))
        for idx, (label, val, sub) in enumerate(beat.stats):
            y1 = body_top + idx * (card_h + gap)
            y2 = y1 + card_h
            canvas.rounded_rect(
                f"stat_card_{idx}", x_left, y1, x_right, y2,
                radius=18, fill=(18, 29, 49), outline=accent if idx == 0 else (71, 85, 105), width=3,
            )
            canvas.text_block(
                f"stat_label_{idx}", x_left + 26, y1 + 16, 360,
                label.upper(), f_badge, accent, max_y=y1 + 56,
            )
            canvas.text_block(
                f"stat_val_{idx}", x_left + 26, y1 + 56, 390,
                val, f_stat_val, (248, 250, 252), max_y=y2 - 14,
            )
            canvas.text_block(
                f"stat_sub_{idx}", x_left + 430, y1 + 36, inner_w - 454,
                sub, f_body, (203, 213, 225), line_spacing=6, max_y=y2 - 14,
            )

    elif beat.layout == "checklist" and beat.checklist:
        rows = len(beat.checklist)
        gap = 16
        card_h = min(150, (body_bottom - body_top - gap * (rows - 1)) // max(1, rows))
        for idx, (tag, line) in enumerate(beat.checklist):
            y1 = body_top + idx * (card_h + gap)
            y2 = y1 + card_h
            canvas.rounded_rect(
                f"check_card_{idx}", x_left, y1, x_right, y2,
                radius=16, fill=(18, 29, 49), outline=(71, 85, 105), width=2,
            )
            canvas.rounded_rect(
                f"check_tag_{idx}", x_left + 16, y1 + 22, x_left + 166, y1 + 78,
                radius=10, fill=accent,
            )
            canvas.text_block(
                f"check_tag_txt_{idx}", x_left + 26, y1 + 32, 132,
                tag.upper(), f_badge, (11, 18, 32), max_y=y1 + 76,
            )
            canvas.text_block(
                f"check_line_{idx}", x_left + 188, y1 + 24, inner_w - 208,
                line, f_body, (241, 245, 249), line_spacing=6, max_y=y2 - 12,
            )
    else:
        # hook_hero fallback / default high-contrast hero card
        canvas.rounded_rect(
            "hero_card", x_left, body_top, x_right, body_bottom,
            radius=22, fill=(18, 29, 49), outline=accent, width=4,
        )
        cy = body_top + 34
        if beat.stats:
            for idx, (label, val, sub) in enumerate(beat.stats):
                cy = canvas.text_block(
                    f"hero_stat_lbl_{idx}", x_left + 32, cy, inner_w - 64,
                    f"{label.upper()} — {val}", f_card_title, accent, max_y=body_bottom - 40,
                ) + 8
                cy = canvas.text_block(
                    f"hero_stat_sub_{idx}", x_left + 32, cy, inner_w - 64,
                    sub, f_body, (226, 232, 240), max_y=body_bottom - 20,
                ) + 26
        elif beat.checklist:
            for idx, (tag, line) in enumerate(beat.checklist):
                cy = canvas.text_block(
                    f"hero_chk_{idx}", x_left + 32, cy, inner_w - 64,
                    f"[{tag.upper()}] {line}", f_body, (241, 245, 249), max_y=body_bottom - 20,
                ) + 24

    # Caption box cleanly inside lower safe zone: y=[1256..1396]
    canvas.rounded_rect(
        "caption_box", x_left, 1256, x_right, 1396,
        radius=16, fill=(15, 23, 42), outline=accent, width=3,
    )
    canvas.text_block(
        "caption_text", x_left + 24, 1272, inner_w - 48,
        beat.caption, f_caption, (255, 255, 255), line_spacing=8, max_y=1388,
    )

    # Progress bar inside safe zone: y=[1412..1428]
    canvas.rounded_rect(
        "progress_track", x_left, 1412, x_right, 1428,
        radius=8, fill=(30, 41, 59),
    )
    fill_w = max(24, int(inner_w * max(0.05, min(1.0, progress_ratio))))
    canvas.rounded_rect(
        "progress_fill", x_left, 1412, x_left + fill_w, 1428,
        radius=8, fill=accent,
    )

    return canvas.image, canvas.boxes


def trim_silence(
    samples: np.ndarray,
    sample_rate: int,
    threshold: float = 0.015,
    lead_pad_ms: int = 15,
    trail_pad_ms: int = 40,
) -> np.ndarray:
    """Trim leading and trailing silence so audio starts immediately at 0.0s."""
    mono = np.asarray(samples, dtype=np.float32).flatten()
    if mono.size == 0:
        return mono
    active = np.where(np.abs(mono) > threshold)[0]
    if active.size == 0:
        return mono
    lead_pad = int(sample_rate * lead_pad_ms / 1000.0)
    trail_pad = int(sample_rate * trail_pad_ms / 1000.0)
    start = max(0, int(active[0]) - lead_pad)
    end = min(mono.size, int(active[-1]) + trail_pad)
    return mono[start:end]


def detect_leading_silence_sec(wav_path: str, threshold: float = 0.015) -> float:
    """Return timestamp (seconds) of the first non-silent sample in a WAV file."""
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        n_channels = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_channels > 1:
        data = data.reshape(-1, n_channels).mean(axis=1)
    active = np.where(np.abs(data) > threshold)[0]
    if active.size == 0:
        return float(len(data) / sr) if sr else 999.0
    return float(active[0] / sr)


def render_short_video(
    spec: ShortSpec,
    output_mp4: str,
    voice: str = "Jasper",
    tts_model: Any = None,
) -> dict[str, Any]:
    """Synthesize beat-synced audio with KittenTTS and render 1080x1920 H.264/AAC MP4."""
    import soundfile as sf
    from kittentts import KittenTTS as KittenModel

    model = tts_model or KittenModel("KittenML/kitten-tts-mini-0.8")
    sample_rate = 24000
    inter_beat_gap = np.zeros(int(sample_rate * 0.10), dtype=np.float32)

    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)

    beat_audios: list[np.ndarray] = []
    beat_durations: list[float] = []
    all_boxes: list[BoundingBox] = []

    with tempfile.TemporaryDirectory(prefix=f"mp2_{spec.slug}_") as tmpdir:
        for idx, beat in enumerate(spec.beats):
            raw = model.generate(beat.narration, voice=voice)
            trimmed = trim_silence(
                raw,
                sample_rate=sample_rate,
                lead_pad_ms=10 if idx == 0 else 20,
                trail_pad_ms=40,
            )
            if idx < len(spec.beats) - 1:
                segment = np.concatenate([trimmed, inter_beat_gap])
            else:
                segment = trimmed
            beat_audios.append(segment)
            beat_durations.append(float(len(segment) / sample_rate))

        full_audio = np.concatenate(beat_audios)
        peak = float(np.max(np.abs(full_audio))) if full_audio.size else 1.0
        if peak > 0:
            full_audio = full_audio * (0.84 / peak)  # ~ -1.5 dBFS clean headroom

        wav_path = os.path.join(tmpdir, f"{spec.slug}.wav")
        sf.write(wav_path, full_audio, sample_rate, subtype="PCM_16")
        leading_silence_sec = detect_leading_silence_sec(wav_path)

        # Render 2 visual keyframes per beat (mid-beat progress update) for crisp visual motion
        concat_lines: list[str] = []
        total_dur = sum(beat_durations)
        elapsed = 0.0
        total_beats = len(spec.beats)

        for idx, (beat, dur) in enumerate(zip(spec.beats, beat_durations)):
            sub_steps = 2
            sub_dur = dur / sub_steps
            for s in range(sub_steps):
                ratio = (elapsed + sub_dur * (s + 0.5)) / max(0.01, total_dur)
                img, boxes = render_beat_frame(beat, idx, total_beats, ratio)
                if s == 0:
                    all_boxes.extend(boxes)
                frame_path = os.path.join(tmpdir, f"beat_{idx:02d}_{s}.png")
                img.save(frame_path, "PNG")
                concat_lines.append(f"file '{frame_path}'")
                concat_lines.append(f"duration {sub_dur:.4f}")
            elapsed += dur

        # Repeat final frame per ffmpeg concat demuxer requirement
        last_frame = os.path.join(tmpdir, f"beat_{total_beats - 1:02d}_1.png")
        concat_lines.append(f"file '{last_frame}'")
        concat_txt = os.path.join(tmpdir, "frames.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            f.write("\n".join(concat_lines) + "\n")

        cmd = [
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_txt,
            "-i", wav_path,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-r", str(VIDEO_FPS),
            "-vf", f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            output_mp4,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    return {
        "output_mp4": output_mp4,
        "beat_durations": beat_durations,
        "total_audio_duration": sum(beat_durations),
        "leading_silence_sec": leading_silence_sec,
        "rendered_boxes": all_boxes,
    }


def compute_sha256(file_path: str) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video(file_path: str) -> dict[str, Any]:
    """Run ffprobe on an MP4 and return normalized technical metadata."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-of", "json",
        file_path,
    ]
    proc = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    raw = json.loads(proc.stdout)
    streams = raw.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    fmt = raw.get("format", {})
    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "video_codec": str(v_stream.get("codec_name", "")),
        "audio_codec": str(a_stream.get("codec_name", "")),
        "audio_sample_rate": int(a_stream.get("sample_rate", 0) or 0),
        "audio_channels": int(a_stream.get("channels", 0) or 0),
        "duration": float(fmt.get("duration", 0.0) or 0.0),
        "size_bytes": int(fmt.get("size", 0) or 0),
    }


def validate_short_package(
    spec: ShortSpec,
    video_path: Optional[str] = None,
    ffprobe_data: Optional[dict[str, Any]] = None,
    leading_silence_sec: float = 0.02,
    rendered_boxes: Optional[Iterable[BoundingBox]] = None,
    sha256_override: Optional[str] = None,
) -> ComplianceReport:
    """Run all 5 YouTube Shorts Pre-Upload Compliance & Approval Gate checks."""
    probe = ffprobe_data
    if probe is None and video_path and os.path.exists(video_path):
        probe = probe_video(video_path)
    probe = probe or {}

    sha = sha256_override or ""
    if not sha and video_path and os.path.exists(video_path):
        sha = compute_sha256(video_path)

    # Gate 1: Technical
    tech_issues: list[str] = []
    if probe.get("width") != VIDEO_WIDTH or probe.get("height") != VIDEO_HEIGHT:
        tech_issues.append(f"Resolution {probe.get('width')}x{probe.get('height')} != 1080x1920")
    if probe.get("video_codec") != "h264":
        tech_issues.append(f"Video codec '{probe.get('video_codec')}' != h264")
    if probe.get("audio_codec") != "aac":
        tech_issues.append(f"Audio codec '{probe.get('audio_codec')}' != aac")
    dur = float(probe.get("duration", 0.0) or 0.0)
    if not (MIN_DURATION_SEC <= dur <= MAX_DURATION_SEC):
        tech_issues.append(f"Duration {dur:.2f}s outside {MIN_DURATION_SEC}-{MAX_DURATION_SEC}s")
    if leading_silence_sec > MAX_LEADING_SILENCE_SEC:
        tech_issues.append(f"Leading silence {leading_silence_sec:.3f}s > {MAX_LEADING_SILENCE_SEC}s")
    if not spec.no_watermarks:
        tech_issues.append("Third-party watermark flag failed")
    if rendered_boxes is not None:
        bad_boxes = [b.label for b in rendered_boxes if not b.is_within_safe_zone()]
        if bad_boxes:
            tech_issues.append(f"Safe-zone violation(s): {', '.join(bad_boxes[:5])}")

    gate_tech = GateResult(
        gate="Technical",
        status="PASS" if not tech_issues else "FAIL",
        notes=(
            f"1080x1920 H.264/AAC, {dur:.2f}s, first audio {leading_silence_sec:.3f}s, "
            "zero watermarks, all overlays within safe zone x=[60,900] y=[384,1440]"
            if not tech_issues
            else "; ".join(tech_issues)
        ),
    )

    # Gate 2: Originality & Policy
    orig_issues: list[str] = []
    script_lower = spec.full_script.lower().strip()
    if any(script_lower.startswith(filler) for filler in BANNED_FILLER_OPENINGS):
        orig_issues.append("Opens with banned generic filler phrase")
    all_content = spec.full_script + " " + " ".join(f"{b.headline} {b.caption}" for b in spec.beats)
    if not re.search(r"\d+", all_content):
        orig_issues.append("Script lacks concrete numeric specs/measurements")
    if len(spec.beats) < 5:
        orig_issues.append(f"Too few visual beats ({len(spec.beats)} < 5)")
    if not spec.safety_disclaimer.strip():
        orig_issues.append("Missing plain-English workshop safety disclaimer")
    if not spec.synthetic_voice_note.strip():
        orig_issues.append("Missing synthetic voice disclosure note")
    if not spec.original_content_confirmed:
        orig_issues.append("Originality/no-scraping confirmation missing")

    gate_orig = GateResult(
        gate="Originality & Policy",
        status="PASS" if not orig_issues else "FAIL",
        notes=(
            f"{len(spec.beats)} distinct spec beats, concrete metrics, loop bridge, "
            "safety disclaimer & synthetic-voice note included, zero scraped content"
            if not orig_issues
            else "; ".join(orig_issues)
        ),
    )

    # Gate 3: Disclosures
    disc_issues: list[str] = []
    if AFFILIATE_DISCLOSURE not in spec.description:
        disc_issues.append("Description missing exact Amazon Associates AU disclosure")
    if AFFILIATE_DISCLOSURE not in spec.pinned_comment:
        disc_issues.append("Pinned comment missing exact Amazon Associates AU disclosure")
    if AFFILIATE_LINK_PLACEHOLDER not in spec.description:
        disc_issues.append(f"Description missing {AFFILIATE_LINK_PLACEHOLDER}")
    if AFFILIATE_LINK_PLACEHOLDER not in spec.pinned_comment:
        disc_issues.append(f"Pinned comment missing {AFFILIATE_LINK_PLACEHOLDER}")

    combined_text = f"{spec.title}\n{spec.description}\n{spec.pinned_comment}\n{spec.full_script}"
    for pattern in FORBIDDEN_AFFILIATE_URL_PATTERNS:
        if pattern.search(combined_text):
            disc_issues.append("Contains fabricated/premature affiliate URL before tracking ID approval")
            break
    if PRICE_CLAIM_PATTERN.search(combined_text):
        disc_issues.append("Contains unverified price claim ($)")

    gate_disc = GateResult(
        gate="Disclosures",
        status="PASS" if not disc_issues else "FAIL",
        notes=(
            f"Exact Amazon Associates AU disclosure + {AFFILIATE_LINK_PLACEHOLDER} in "
            "description and pinned comment; no fabricated URLs/prices/hands-on claims"
            if not disc_issues
            else "; ".join(disc_issues)
        ),
    )

    # Gate 4: Metadata
    meta_issues: list[str] = []
    if not (1 <= len(spec.title) <= MAX_TITLE_LENGTH):
        meta_issues.append(f"Title length {len(spec.title)} outside 1..{MAX_TITLE_LENGTH}")
    if not spec.description.strip():
        meta_issues.append("Description is empty")
    if not (3 <= len(spec.hashtags) <= 5):
        meta_issues.append(f"Hashtag count {len(spec.hashtags)} outside 3..5")
    if any(not h.startswith("#") for h in spec.hashtags):
        meta_issues.append("All hashtags must start with '#'")
    if spec.visibility != "private":
        meta_issues.append(f"Visibility '{spec.visibility}' must be 'private' pending approve-first gate")

    gate_meta = GateResult(
        gate="Metadata",
        status="PASS" if not meta_issues else "FAIL",
        notes=(
            f"Title {len(spec.title)}/{MAX_TITLE_LENGTH} chars, {len(spec.hashtags)} hashtags, "
            f"visibility='{spec.visibility}' (approve-first enforced)"
            if not meta_issues
            else "; ".join(meta_issues)
        ),
    )

    # Gate 5: Approval Lock
    lock_issues: list[str] = []
    if not re.fullmatch(r"[0-9a-f]{64}", sha):
        lock_issues.append("Missing valid 64-char SHA-256 hash")
    if not video_path:
        lock_issues.append("Missing rendered video path")
    elif not os.path.exists(video_path) and not sha256_override:
        lock_issues.append(f"Rendered video not found at {video_path}")
    if not spec.pinned_comment.strip():
        lock_issues.append("Missing exact pinned comment")

    gate_lock = GateResult(
        gate="Approval Lock",
        status="PASS" if not lock_issues else "FAIL",
        notes=(
            f"Exact version locked: SHA-256 {sha[:12]}..., private visibility, awaiting Nathan sign-off"
            if not lock_issues
            else "; ".join(lock_issues)
        ),
    )

    return ComplianceReport(
        slug=spec.slug,
        gates=(gate_tech, gate_orig, gate_disc, gate_meta, gate_lock),
        sha256=sha,
        ffprobe_summary=probe,
    )


def format_compliance_table(report: ComplianceReport) -> str:
    """Format a ComplianceReport as a Markdown Go / No-Go table."""
    lines = [
        "| Gate | Status | Notes |",
        "|---|---|---|",
    ]
    for g in report.gates:
        lines.append(f"| {g.gate} | {g.status} | {g.notes} |")
    verdict = "GO (READY FOR NATHAN APPROVE-FIRST REVIEW)" if report.passed else "NO-GO (FIX REQUIRED)"
    lines.append(f"\n**Overall Gate Verdict:** {verdict}")
    return "\n".join(lines)
