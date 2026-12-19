"""Quality Bar v2 photorealistic Shorts compositor for Shed Gear AU (Week 1 Batch 3+).

Consumes photorealistic 1080x1920 PNGs from MoneyPrinter-Lab/artifacts/mp2/ via
HomelabArtifactLoader (strict_artifacts=True in production) and composes:
- Immediate Frame-1 visual proof at t=0.0s (no text-card opener, no black fade-in).
- Subtle vertical gradient scrim behind the kinetic caption band for crisp readability
  over bright metallic or painted workshop imagery.
- Compact translucent safe-zone headline pill on Beats 1..N-1 leaving the central
  photo window (y in [500, 1180]) unobstructed.
- Smooth FFmpeg Ken Burns (zoompan) motion + clean xfade transitions + libass kinetic
  karaoke captions strictly inside YouTube Shorts UI safe zones.
- Natural AU neural voiceover (edge-tts en-AU-WilliamNeural) + subtle workshop SFX +
  two-pass EBU R128 loudness normalization (-14 LUFS) + automated QC & Quality Bar v2
  copy-consistency/link validation.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from niches import shed_gear_voice as voice_mod
from niches.shed_gear_au import (
    BoundingBox,
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    ShortBeat,
    VIDEO_FPS,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
)
from niches.shed_gear_captions import (
    build_ass_document,
    build_kinetic_word_cues,
    validate_ass_safe_zone,
)
from niches.shed_gear_pipeline import (
    _escape_ffmpeg_filter_path,
    run_automated_qc,
)
from niches.shed_gear_qbv2 import (
    HomelabArtifactLoader,
    QualityBarV2Plan,
    validate_quality_bar_v2,
)
from niches.shed_gear_themes import INNER_X_MAX, INNER_X_MIN, INNER_Y_MIN, get_theme

QBV2_XFADE_TRANSITIONS = ("fade", "smoothleft", "smoothright", "fade")
QBV2_XFADE_DURATION_SEC = 0.20

# Per-Short semantic beat -> artifact slot mapping (Beat 0 is always "frame1").
DEFAULT_BEAT_SLOT_MAPS: dict[str, tuple[str, ...]] = {
    "s07": ("frame1", "frame1", "scene2", "scene3", "scene3"),
    "s08": ("frame1", "scene2", "scene2", "scene3", "frame1"),
    "s09": ("frame1", "scene2", "scene3", "scene3", "scene2"),
    "s10": ("frame1", "scene2", "scene3", "scene3", "scene2"),
}


def _hex_rgba(color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = color.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


def _load_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/inter/Inter-Bold.ttf",
        "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def resolve_beat_slots(
    plan: QualityBarV2Plan,
    beat_slot_map: Optional[Sequence[str]] = None,
) -> tuple[str, ...]:
    """Map every beat index to one of the plan's artifact slots, locking Beat 0 to frame1."""
    n_beats = len(plan.spec.beats)
    if beat_slot_map is not None:
        slots = tuple(beat_slot_map)
    elif plan.short_code in DEFAULT_BEAT_SLOT_MAPS and len(DEFAULT_BEAT_SLOT_MAPS[plan.short_code]) == n_beats:
        slots = DEFAULT_BEAT_SLOT_MAPS[plan.short_code]
    else:
        available = list(plan.artifact_slots) or ["frame1"]
        mapped = ["frame1"]
        rest = [s for s in available if s != "frame1"] or ["frame1"]
        for i in range(1, n_beats):
            bucket = min(len(rest) - 1, int((i - 1) * len(rest) / max(1, n_beats - 1)))
            mapped.append(rest[bucket])
        slots = tuple(mapped)

    if len(slots) != n_beats:
        raise ValueError(f"beat_slot_map length {len(slots)} != beat count {n_beats} for {plan.short_code}")
    if slots[0] != "frame1":
        raise ValueError(f"Quality Bar v2 requires Beat 0 to use 'frame1', got {slots[0]!r}")
    for s in slots:
        if s not in plan.artifact_slots:
            raise ValueError(f"Slot {s!r} not in plan.artifact_slots {plan.artifact_slots!r}")
    return slots


def _apply_caption_scrim(base_rgba: Image.Image) -> None:
    """Apply a smooth dark gradient scrim behind the ASS caption band (y in [1120, 1490])."""
    w, h = base_rgba.size
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    arr = np.zeros((h, w, 4), dtype=np.uint8)

    y_top, y_peak_start, y_peak_end, y_bottom = 1120, 1215, 1375, 1495
    max_alpha = 152  # ~60% dark scrim for crisp white/accent ASS legibility

    ys = np.arange(h, dtype=np.float32)
    alpha = np.zeros(h, dtype=np.float32)
    rise = (ys >= y_top) & (ys < y_peak_start)
    flat = (ys >= y_peak_start) & (ys <= y_peak_end)
    fall = (ys > y_peak_end) & (ys <= y_bottom)
    alpha[rise] = max_alpha * (ys[rise] - y_top) / float(y_peak_start - y_top)
    alpha[flat] = max_alpha
    alpha[fall] = max_alpha * (1.0 - (ys[fall] - y_peak_end) / float(y_bottom - y_peak_end))

    arr[:, :, 0] = 8
    arr[:, :, 1] = 11
    arr[:, :, 2] = 16
    arr[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)[:, None]

    scrim = Image.fromarray(arr)
    base_rgba.alpha_composite(scrim)


def render_qbv2_scene_frame(
    photo: Image.Image,
    beat: ShortBeat,
    beat_index: int,
    total_beats: int,
    theme_key: str,
) -> tuple[Image.Image, list[BoundingBox]]:
    """Compose one 1080x1920 Quality Bar v2 beat frame over a photorealistic NanoBanana3 PNG.

    - Beat 0 (Frame 1): Pure photorealistic visual proof with subtle caption-band scrim only
      (ZERO text-card opener or header box obstructing the hero frame).
    - Beats 1..N-1: Full-bleed photorealistic image + subtle caption-band scrim + compact
      translucent glass headline pill strictly inside the top safe zone (y in [404, 496]).
    """
    if photo.size != (VIDEO_WIDTH, VIDEO_HEIGHT):
        raise ValueError(f"Expected {VIDEO_WIDTH}x{VIDEO_HEIGHT} photo, got {photo.size}")

    theme = get_theme(theme_key)
    canvas = photo.convert("RGBA")
    _apply_caption_scrim(canvas)
    boxes: list[BoundingBox] = []

    if beat_index == 0:
        # Frame-1 visual proof: keep hero photography completely unobstructed.
        return canvas.convert("RGB"), boxes

    # Beats 1..N-1: sleek translucent glass headline pill inside top safe zone [80, 880] x [404, 496].
    pill_x1 = INNER_X_MIN
    pill_x2 = INNER_X_MAX
    pill_y1 = INNER_Y_MIN
    pill_h = 88
    pill_y2 = pill_y1 + pill_h

    overlay = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Translucent dark slate pill with subtle accent border and left accent bar
    draw.rounded_rectangle(
        [pill_x1, pill_y1, pill_x2, pill_y2],
        radius=16,
        fill=(10, 14, 22, 198),
        outline=_hex_rgba(theme.accent, 180),
        width=2,
    )
    draw.rounded_rectangle(
        [pill_x1 + 2, pill_y1 + 10, pill_x1 + 12, pill_y2 - 10],
        radius=4,
        fill=_hex_rgba(theme.accent, 255),
    )

    headline = beat.headline.strip().upper()
    text_x = pill_x1 + 28
    max_text_w = (pill_x2 - pill_x1) - 46
    font_size = 36
    font = _load_bold_font(font_size)
    while font_size > 24:
        font = _load_bold_font(font_size)
        bbox = draw.textbbox((0, 0), headline, font=font)
        if (bbox[2] - bbox[0]) <= max_text_w:
            break
        font_size -= 2

    bbox = draw.textbbox((0, 0), headline, font=font)
    text_h = bbox[3] - bbox[1]
    text_y = pill_y1 + (pill_h - text_h) // 2 - bbox[1]
    draw.text((text_x, text_y), headline, font=font, fill=_hex_rgba(theme.text_primary, 255))

    canvas.alpha_composite(overlay)
    box = BoundingBox(label=f"beat_{beat_index}_headline_pill", x1=pill_x1, y1=pill_y1, x2=pill_x2, y2=pill_y2)
    if not (
        SAFE_X_MIN <= box.x1
        and box.x2 <= SAFE_X_MAX
        and SAFE_Y_MIN <= box.y1
        and box.y2 <= SAFE_Y_MAX
    ):
        raise ValueError(f"Overlay box {box} violates safe zone")
    boxes.append(box)
    return canvas.convert("RGB"), boxes


def extract_keyframe(mp4_path: str, timestamp_sec: float, out_png: str) -> str:
    """Extract a single lossless PNG keyframe at timestamp_sec for visual QC."""
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-ss",
            f"{max(0.0, timestamp_sec):.3f}",
            "-i",
            mp4_path,
            "-frames:v",
            "1",
            out_png,
        ],
        check=True,
    )
    return out_png


def render_qbv2_short(
    plan: QualityBarV2Plan,
    output_mp4: str,
    *,
    lab_dir: Optional[str | Path] = None,
    strict_artifacts: bool = True,
    allow_local_fallback: bool = False,
    fps: int = VIDEO_FPS,
    voice: str = voice_mod.TTS_VOICE,
    rate: str = "+7%",
    sfx_gain: float = 0.06,
    contact_sheet_png: Optional[str] = None,
    keyframe_dir: Optional[str] = None,
    run_whisper: bool = True,
    beat_slot_map: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
    """Render a Quality Bar v2 Short from NanoBanana3 artifacts with full automated QC."""
    import soundfile as sf

    t0 = time.monotonic()

    # 0. Pre-render Quality Bar v2 gate (Frame-1 proof, direct dp/<ASIN> link, copy-consistency)
    qbv2_report = validate_quality_bar_v2(plan)
    if not qbv2_report.passed:
        raise ValueError(f"Quality Bar v2 pre-render QC failed for {plan.short_code}: {qbv2_report.all_issues}")

    loader = HomelabArtifactLoader(lab_dir=lab_dir)
    resolutions = loader.resolve_plan_artifacts(
        plan,
        strict_artifacts=strict_artifacts,
        allow_local_fallback=allow_local_fallback,
    )
    res_by_slot = {r.slot: r for r in resolutions}
    beat_slots = resolve_beat_slots(plan, beat_slot_map=beat_slot_map)

    spec = plan.spec
    theme = get_theme(plan.theme_key)
    sr = voice_mod.TTS_SAMPLE_RATE
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)

    all_boxes: list[BoundingBox] = []
    beat_bounds: list[tuple[float, float]] = []
    cues = []

    with tempfile.TemporaryDirectory(prefix=f"mp2_qbv2_{spec.slug}_") as tmpdir:
        # 1. Synthesize AU neural voiceover per beat
        pieces: list[np.ndarray] = []
        cursor = 0.0
        gap = np.zeros(int(sr * voice_mod.INTER_BEAT_GAP_SEC), dtype=np.float32)
        pending_words: list[tuple[int, list[voice_mod.WordTiming], float]] = []

        for idx, beat in enumerate(spec.beats):
            audio = voice_mod.synthesize_beat(beat.narration, tmpdir, f"beat_{idx:02d}", voice, rate)
            beat_start = cursor
            dur = len(audio.samples) / sr
            shifted = [
                voice_mod.WordTiming(w.text, w.start + beat_start, w.end + beat_start)
                for w in audio.words
            ]
            pieces.append(audio.samples)
            cursor += dur
            if idx < len(spec.beats) - 1:
                pieces.append(gap)
                cursor += len(gap) / sr
            else:
                tail = np.zeros(int(sr * 0.14), dtype=np.float32)
                pieces.append(tail)
                cursor += len(tail) / sr
            pending_words.append((idx, shifted, beat_start))
            beat_bounds.append((beat_start, cursor))

        # Mix subtle procedural workshop transition SFX at beat boundaries
        full_audio = np.concatenate(pieces).astype(np.float32)
        if sfx_gain > 0.0:
            click_sfx = voice_mod.generate_transition_sfx(0.13, sr, style="click") * sfx_gain
            whoosh_sfx = voice_mod.generate_transition_sfx(0.16, sr, style="whoosh") * (sfx_gain * 0.85)
            for idx in range(len(beat_bounds) - 1):
                boundary_sec = beat_bounds[idx][1]
                sfx = click_sfx if idx % 2 == 0 else whoosh_sfx
                start_i = max(0, int((boundary_sec - 0.06) * sr))
                end_i = min(len(full_audio), start_i + len(sfx))
                if end_i > start_i:
                    full_audio[start_i:end_i] += sfx[: end_i - start_i]
            full_audio = np.clip(full_audio, -0.98, 0.98)

        raw_wav = os.path.join(tmpdir, "narration_raw.wav")
        norm_wav = os.path.join(tmpdir, "narration_norm.wav")
        sf.write(raw_wav, full_audio, sr, subtype="FLOAT")
        voice_mod.loudness_normalize(raw_wav, norm_wav)

        # 2. Build kinetic ASS karaoke captions strictly inside UI safe zones
        for idx, shifted, beat_start in pending_words:
            cues.extend(build_kinetic_word_cues(shifted, idx, beat_start, beat_bounds[idx][1]))
        ass_text = build_ass_document(cues, accent_hex=theme.accent)
        ass_ok, ass_issues = validate_ass_safe_zone(ass_text)
        if not ass_ok:
            raise ValueError(f"ASS caption safe-zone violation: {ass_issues}")
        ass_path = os.path.join(tmpdir, "captions.ass")
        with open(ass_path, "w", encoding="utf-8") as f:
            f.write(ass_text)

        # 3. Compose 1 photorealistic 1080x1920 PNG per beat from NanoBanana3 artifacts
        loaded_slot_imgs = {
            slot: loader.load_image_canvas(res_by_slot[slot])
            for slot in set(beat_slots)
        }
        beat_pngs: list[str] = []
        total_beats = len(spec.beats)
        for idx, beat in enumerate(spec.beats):
            slot = beat_slots[idx]
            frame_img, boxes = render_qbv2_scene_frame(
                loaded_slot_imgs[slot],
                beat,
                idx,
                total_beats,
                plan.theme_key,
            )
            all_boxes.extend(boxes)
            png_path = os.path.join(tmpdir, f"scene_{idx:02d}_{slot}.png")
            frame_img.save(png_path, format="PNG")
            beat_pngs.append(png_path)

        # 4. Compose via native FFmpeg filtergraph: smooth Ken Burns zoompan + xfade + libass
        cmd: list[str] = ["ffmpeg", "-y", "-v", "error"]
        for png in beat_pngs:
            cmd.extend(["-i", png])
        cmd.extend(["-i", norm_wav])

        filter_parts: list[str] = []
        fade = QBV2_XFADE_DURATION_SEC
        for idx, (b_start, b_end) in enumerate(beat_bounds):
            base_dur = b_end - b_start
            clip_dur = base_dur + (fade if idx < total_beats - 1 else 0.0)
            n_frames = max(2, int(round(clip_dur * fps)))
            # Smooth Ken Burns push-in (1.000 -> 1.032) on even beats, pull-out (1.032 -> 1.000) on odd beats.
            # Beat 0 starts at zoom=1.000 at frame 0 (t=0.0s) for instant Frame-1 visual proof.
            if idx % 2 == 0:
                zoom_expr = f"1+0.032*on/{max(1, n_frames - 1)}"
            else:
                zoom_expr = f"1.032-0.032*on/{max(1, n_frames - 1)}"
            filter_parts.append(
                f"[{idx}:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT},"
                f"zoompan=z='{zoom_expr}':d={n_frames}:fps={fps}:s={VIDEO_WIDTH}x{VIDEO_HEIGHT}"
                f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',"
                f"settb=AVTB,fps={fps},format=yuv420p[v{idx}]"
            )

        prev_label = "v0"
        for idx in range(1, total_beats):
            trans = QBV2_XFADE_TRANSITIONS[(idx - 1) % len(QBV2_XFADE_TRANSITIONS)]
            offset = max(0.05, beat_bounds[idx - 1][1])
            out_label = f"xf{idx}"
            filter_parts.append(
                f"[{prev_label}][v{idx}]xfade=transition={trans}:duration={fade:.3f}:offset={offset:.3f}[{out_label}]"
            )
            prev_label = out_label

        escaped_ass = _escape_ffmpeg_filter_path(ass_path)
        filter_parts.append(f"[{prev_label}]ass='{escaped_ass}',format=yuv420p[vout]")

        audio_idx = total_beats
        cmd.extend([
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vout]",
            "-map", f"{audio_idx}:a",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "19",
            "-pix_fmt", "yuv420p",
            "-r", str(fps),
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", str(sr),
            "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            output_mp4,
        ])
        subprocess.run(cmd, check=True)

    render_wall_sec = round(time.monotonic() - t0, 2)

    # 5. Automated QC Runner + Keyframe Extraction
    qc = run_automated_qc(
        spec=spec,
        mp4_path=output_mp4,
        boxes=all_boxes,
        ass_safe_ok=ass_ok,
        contact_sheet_png=contact_sheet_png,
        run_whisper=run_whisper,
    )

    keyframes: dict[str, str] = {}
    if keyframe_dir:
        os.makedirs(keyframe_dir, exist_ok=True)
        keyframes["frame1_0p3s"] = extract_keyframe(
            output_mp4, 0.3, os.path.join(keyframe_dir, f"{plan.short_code}_frame1_0p3s.png")
        )
        mid_t = min(12.0, max(1.0, float(qc.probe["duration"]) * 0.5))
        keyframes["mid_12s"] = extract_keyframe(
            output_mp4, mid_t, os.path.join(keyframe_dir, f"{plan.short_code}_mid_12s.png")
        )

    return {
        "short_code": plan.short_code,
        "slug": spec.slug,
        "output_mp4": output_mp4,
        "theme_key": plan.theme_key,
        "voice": f"{voice_mod.TTS_ENGINE} {voice} rate {rate}",
        "render_wall_sec": render_wall_sec,
        "caption_cue_count": len(cues),
        "beat_slots": list(beat_slots),
        "artifact_paths": {r.slot: r.path for r in resolutions},
        "keyframes": keyframes,
        "qbv2_report": qbv2_report,
        "qc": qc,
    }
