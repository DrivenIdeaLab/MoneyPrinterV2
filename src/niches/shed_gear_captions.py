"""ASS / libass kinetic karaoke caption builder for Shed Gear AU Shorts.

Architecture informed by:
- tkarabela/pysubs2 (MIT): ASS PlayRes coordinate system & override-tag structure.
- harry0703/MoneyPrinterTurbo (MIT): spring-pop active-word kinetic caption styling.

Renders via FFmpeg's native libass filter (C-speed, anti-aliased vector typography),
eliminating Python PIL per-frame caption rendering bottlenecks while keeping every
caption strictly inside YouTube Shorts UI safe zones (x in [60, 900], y in [384, 1440]).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Sequence

from niches.shed_gear_au import (
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
)
from niches.shed_gear_voice import WordTiming

# Center of the horizontal safe zone [60, 900] is x=480; caption band sits in y in [1200, 1395].
CAPTION_CENTER_X = 480
CAPTION_CENTER_Y = 1295
CAPTION_MAX_WIDTH = 780  # stays inside [90, 870], strictly within [60, 900]
CAPTION_FONT_NAME = "Inter"
CAPTION_FONT_SIZE = 54


@dataclass(frozen=True)
class KineticWordCue:
    beat_index: int
    phrase_words: tuple[str, ...]
    active_index: int
    start: float
    end: float


def hex_to_ass_bgr(color_hex: str) -> str:
    """Convert #RRGGBB hex color into ASS &H00BBGGRR& format."""
    cleaned = color_hex.lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {color_hex!r}")
    r, g, b = cleaned[0:2].upper(), cleaned[2:4].upper(), cleaned[4:6].upper()
    return f"&H00{b}{g}{r}&"


def _format_ass_time(seconds: float) -> str:
    sec = max(0.0, float(seconds))
    cs_total = int(round(sec * 100.0))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _escape_ass_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def build_kinetic_word_cues(
    words: Sequence[WordTiming],
    beat_index: int,
    beat_start: float,
    beat_end: float,
    max_words_per_phrase: int = 4,
    max_chars_per_phrase: int = 24,
) -> list[KineticWordCue]:
    """Group word timings into crisp 2-4 word phrases with per-word active windows."""
    if not words:
        return []

    phrases: list[list[WordTiming]] = []
    current: list[WordTiming] = []
    current_chars = 0
    for w in words:
        token = w.text.strip()
        if not token:
            continue
        add_len = len(token) + (1 if current else 0)
        if current and (len(current) >= max_words_per_phrase or current_chars + add_len > max_chars_per_phrase):
            phrases.append(current)
            current = []
            current_chars = 0
        current.append(w)
        current_chars += len(token) + (1 if len(current) > 1 else 0)
        if token.endswith((".", "!", "?", ";", ":")):
            phrases.append(current)
            current = []
            current_chars = 0
    if current:
        phrases.append(current)

    cues: list[KineticWordCue] = []
    for p_idx, phrase in enumerate(phrases):
        phrase_texts = tuple(w.text.strip() for w in phrase)
        next_phrase_start = phrases[p_idx + 1][0].start if p_idx + 1 < len(phrases) else beat_end
        for w_idx, w in enumerate(phrase):
            start = max(beat_start, w.start)
            if w_idx + 1 < len(phrase):
                end = max(start + 0.04, phrase[w_idx + 1].start)
            else:
                end = max(start + 0.06, min(beat_end, next_phrase_start))
            cues.append(
                KineticWordCue(
                    beat_index=beat_index,
                    phrase_words=phrase_texts,
                    active_index=w_idx,
                    start=start,
                    end=end,
                )
            )
    return cues


def build_ass_document(
    cues: Iterable[KineticWordCue],
    accent_hex: str = "#F59E0B",
    inactive_hex: str = "#F1F5F9",
    outline_hex: str = "#090D13",
    font_name: str = CAPTION_FONT_NAME,
    font_size: int = CAPTION_FONT_SIZE,
    pos_x: int = CAPTION_CENTER_X,
    pos_y: int = CAPTION_CENTER_Y,
) -> str:
    """Generate a complete ASS subtitle script with active-word spring-pop highlighting."""
    accent_bgr = hex_to_ass_bgr(accent_hex)
    inactive_bgr = hex_to_ass_bgr(inactive_hex)
    outline_bgr = hex_to_ass_bgr(outline_hex)

    # MarginL/MarginR enforce safe-zone horizontal margins inside 1080px width:
    # left >= 70px, right >= 190px (x <= 890, strictly inside [60, 900]).
    header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {VIDEO_WIDTH}",
        f"PlayResY: {VIDEO_HEIGHT}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Kinetic,{font_name},{font_size},{inactive_bgr},{accent_bgr},{outline_bgr},&H88000000&,"
        f"-1,0,0,0,100,100,0,0,1,5,2,5,70,190,480,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    lines = list(header)
    for cue in cues:
        start_ts = _format_ass_time(cue.start)
        end_ts = _format_ass_time(cue.end)
        rendered_words: list[str] = []
        for idx, word in enumerate(cue.phrase_words):
            safe_word = _escape_ass_text(word)
            if idx == cue.active_index:
                # Spring-pop scale 110% -> 100% over 95ms + accent color pop
                rendered_words.append(
                    rf"{{\c{accent_bgr}\fscx110\fscy110\t(0,95,\fscx100\fscy100)}}{safe_word}"
                    rf"{{\c{inactive_bgr}\fscx100\fscy100}}"
                )
            else:
                rendered_words.append(safe_word)
        body = " ".join(rendered_words)
        text = rf"{{\an5\pos({pos_x},{pos_y})}}{body}"
        lines.append(f"Dialogue: 0,{start_ts},{end_ts},Kinetic,,0,0,0,,{text}")

    return "\n".join(lines) + "\n"


_POS_RE = re.compile(r"\\pos\((\d+),\s*(\d+)\)")


def validate_ass_safe_zone(ass_text: str) -> tuple[bool, list[str]]:
    """Verify every positioned ASS event sits strictly within the YouTube Shorts UI safe zone."""
    issues: list[str] = []
    if f"PlayResX: {VIDEO_WIDTH}" not in ass_text or f"PlayResY: {VIDEO_HEIGHT}" not in ass_text:
        issues.append("ASS PlayRes does not match 1080x1920.")

    positions = _POS_RE.findall(ass_text)
    if not positions:
        issues.append("ASS document has no positioned Dialogue events.")
        return False, issues

    half_w = CAPTION_MAX_WIDTH // 2
    half_h = 85  # generous 2-line height envelope around anchor
    for x_str, y_str in positions:
        x, y = int(x_str), int(y_str)
        if x - half_w < SAFE_X_MIN or x + half_w > SAFE_X_MAX:
            issues.append(f"Caption x={x} (+/-{half_w}) exceeds safe X [{SAFE_X_MIN}, {SAFE_X_MAX}].")
        if y - half_h < SAFE_Y_MIN or y + half_h > SAFE_Y_MAX:
            issues.append(f"Caption y={y} (+/-{half_h}) exceeds safe Y [{SAFE_Y_MIN}, {SAFE_Y_MAX}].")
    return len(issues) == 0, issues
