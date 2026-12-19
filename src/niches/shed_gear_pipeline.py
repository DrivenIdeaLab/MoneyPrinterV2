"""Modular v3 Shorts compositor and Automated QC Runner for Shed Gear AU.

Open-source R&D citations (all audited, MIT-licensed):
- office233/MoneyPrinterPro (MIT): publish-guard numeric QC thresholds & visual theme consistency.
- harry0703/MoneyPrinterTurbo (MIT): smooth beat transitions, subtle SFX/BGM mix, local int8 faster-whisper QC.
- tkarabela/pysubs2 (MIT): ASS/libass coordinate & kinetic override-tag subtitle architecture.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from typing import Any, Optional, Sequence

import numpy as np
from PIL import Image

from niches import shed_gear_voice as voice_mod
from niches.shed_gear_au import (
    BoundingBox,
    ComplianceReport,
    ShortSpec,
    VIDEO_FPS,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
    compute_sha256,
    probe_video,
    validate_short_package,
)
from niches.shed_gear_captions import (
    build_ass_document,
    build_kinetic_word_cues,
    validate_ass_safe_zone,
)
from niches.shed_gear_themes import get_theme, render_v3_beat_scene

# Publish-guard automated QC thresholds (adapted from office233/MoneyPrinterPro pattern)
QC_MIN_LUFS = -16.0
QC_MAX_LUFS = -12.0
QC_MAX_PEAK_DB = -1.0
QC_MAX_AUDIO_START_SEC = 0.12
QC_MIN_WHISPER_SIMILARITY = 0.78

XFADE_TRANSITIONS = ("smoothleft", "fade", "wipeup", "smoothright", "circleopen")
XFADE_DURATION_SEC = 0.16


@dataclass(frozen=True)
class V3ShortPlan:
    spec: ShortSpec
    theme_key: str
    beat_diagrams: tuple[str, ...]
    voice: str = voice_mod.TTS_VOICE
    rate: str = "+7%"
    sfx_gain: float = 0.06  # ~ -24 dB under voiceover


@dataclass
class AutomatedQCResult:
    passed: bool
    sha256: str
    probe: dict[str, Any]
    loudness: dict[str, float]
    audio_start_sec: float
    long_silences: list[tuple[float, float]]
    whisper_transcript: str
    whisper_similarity: float
    ass_safe_ok: bool
    contact_sheet_path: Optional[str]
    compliance: ComplianceReport
    issues: list[str] = field(default_factory=list)


def _normalize_tokens(text: str) -> list[str]:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return [t for t in cleaned.split() if t]


def compute_transcript_similarity(expected_text: str, heard_text: str) -> float:
    """Compute token recall / overlap between expected narration and Whisper transcript."""
    exp_tokens = _normalize_tokens(expected_text)
    heard_tokens = _normalize_tokens(heard_text)
    if not exp_tokens or not heard_tokens:
        return 0.0
    exp_set = set(exp_tokens)
    heard_set = set(heard_tokens)
    overlap = len(exp_set & heard_set)
    # Weighted harmonic-style blend favouring recall of expected technical terms
    recall = overlap / len(exp_set)
    precision = overlap / len(heard_set)
    if recall + precision == 0:
        return 0.0
    return round(2.0 * recall * precision / (recall + precision), 4)


def verify_audio_with_whisper(media_path: str, expected_script: str, model_size: str = "tiny.en") -> tuple[str, float]:
    """Run local faster-whisper (CPU int8, $0 spend) to verify intelligibility & transcript accuracy."""
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(media_path, beam_size=2, language="en", vad_filter=False, condition_on_previous_text=False)
    heard = " ".join(seg.text.strip() for seg in segments if seg.text.strip()).strip()
    spoken_expected = voice_mod.normalize_for_speech(expected_script)
    sim = compute_transcript_similarity(spoken_expected, heard)
    return heard, sim


def generate_contact_sheet(mp4_path: str, out_png: str, duration_sec: float) -> str:
    """Extract 3 keyframes (0.5s, 50%, 90%) and stitch a horizontal QC contact sheet."""
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    stamps = [
        min(0.5, max(0.05, duration_sec * 0.05)),
        max(0.5, duration_sec * 0.50),
        max(1.0, duration_sec * 0.88),
    ]
    thumbs: list[Image.Image] = []
    with tempfile.TemporaryDirectory(prefix="mp2_qc_frames_") as tmp:
        for idx, ts in enumerate(stamps):
            frame_png = os.path.join(tmp, f"frame_{idx}.png")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.3f}", "-i", mp4_path,
                    "-frames:v", "1", frame_png,
                ],
                check=True,
            )
            im = Image.open(frame_png).convert("RGB")
            im.thumbnail((540, 960), Image.Resampling.LANCZOS)
            thumbs.append(im)

    w = sum(im.width for im in thumbs) + 24 * (len(thumbs) + 1)
    h = max(im.height for im in thumbs) + 48
    sheet = Image.new("RGB", (w, h), (15, 18, 24))
    x = 24
    for im in thumbs:
        sheet.paste(im, (x, 24))
        x += im.width + 24
    sheet.save(out_png, format="PNG")
    return out_png


def _escape_ffmpeg_filter_path(path: str) -> str:
    return path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def render_v3_short(
    plan: V3ShortPlan,
    output_mp4: str,
    fps: int = VIDEO_FPS,
    contact_sheet_png: Optional[str] = None,
    run_whisper: bool = True,
) -> dict[str, Any]:
    """Render a v3 Short with per-beat supersampled schematics, zoompan, xfade, libass captions, and SFX."""
    import soundfile as sf

    t0 = time.monotonic()
    spec = plan.spec
    theme = get_theme(plan.theme_key)
    sr = voice_mod.TTS_SAMPLE_RATE
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)

    all_boxes: list[BoundingBox] = []
    beat_bounds: list[tuple[float, float]] = []
    cues = []

    with tempfile.TemporaryDirectory(prefix=f"mp2_v3_{spec.slug}_") as tmpdir:
        # 1. Synthesize AU neural voiceover per beat & stitch with clean transitions
        pieces: list[np.ndarray] = []
        cursor = 0.0
        gap = np.zeros(int(sr * voice_mod.INTER_BEAT_GAP_SEC), dtype=np.float32)
        pending_words: list[tuple[int, list[voice_mod.WordTiming], float]] = []

        for idx, beat in enumerate(spec.beats):
            audio = voice_mod.synthesize_beat(beat.narration, tmpdir, f"beat_{idx:02d}", plan.voice, plan.rate)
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
        if plan.sfx_gain > 0.0:
            click_sfx = voice_mod.generate_transition_sfx(0.13, sr, style="click") * plan.sfx_gain
            whoosh_sfx = voice_mod.generate_transition_sfx(0.16, sr, style="whoosh") * (plan.sfx_gain * 0.85)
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
        total_dur = cursor

        # 2. Build ASS kinetic karaoke captions from word-boundary timings
        for idx, shifted, beat_start in pending_words:
            cues.extend(build_kinetic_word_cues(shifted, idx, beat_start, beat_bounds[idx][1]))
        ass_text = build_ass_document(cues, accent_hex=theme.accent)
        ass_ok, ass_issues = validate_ass_safe_zone(ass_text)
        if not ass_ok:
            raise ValueError(f"ASS caption safe-zone violation: {ass_issues}")
        ass_path = os.path.join(tmpdir, "captions.ass")
        with open(ass_path, "w", encoding="utf-8") as f:
            f.write(ass_text)

        # 3. Render 1 high-res 2x-supersampled scene PNG per beat (5-6 PNGs total!)
        beat_pngs: list[str] = []
        total_beats = len(spec.beats)
        for idx, beat in enumerate(spec.beats):
            diagram = plan.beat_diagrams[idx] if idx < len(plan.beat_diagrams) else "spec_cards"
            img, boxes = render_v3_beat_scene(beat, idx, total_beats, plan.theme_key, diagram_kind=diagram)
            all_boxes.extend(boxes)
            png_path = os.path.join(tmpdir, f"scene_{idx:02d}.png")
            img.save(png_path, format="PNG")
            beat_pngs.append(png_path)

        # 4. Compose via native FFmpeg filtergraph: zoompan + xfade + libass captions
        cmd: list[str] = ["ffmpeg", "-y", "-v", "error"]
        for png in beat_pngs:
            cmd.extend(["-i", png])
        cmd.extend(["-i", norm_wav])

        filter_parts: list[str] = []
        fade = XFADE_DURATION_SEC
        for idx, (b_start, b_end) in enumerate(beat_bounds):
            base_dur = b_end - b_start
            # Add xfade overlap padding on all beats except the last so total duration == total_dur
            clip_dur = base_dur + (fade if idx < total_beats - 1 else 0.0)
            n_frames = max(2, int(round(clip_dur * fps)))
            # Smooth gentle Ken Burns push-in (1.000 -> 1.028) centered on safe-zone center (480, 912)
            zoom_expr = f"1+0.028*on/{max(1, n_frames - 1)}"
            if idx % 2 == 1:
                # Alternate subtle pull-out (1.028 -> 1.000) for visual variety
                zoom_expr = f"1.028-0.028*on/{max(1, n_frames - 1)}"
            filter_parts.append(
                f"[{idx}:v]scale=1080:1920,"
                f"zoompan=z='{zoom_expr}':d={n_frames}:fps={fps}:s={VIDEO_WIDTH}x{VIDEO_HEIGHT}"
                f":x='iw*0.4444-(iw*0.4444/zoom)':y='ih*0.475-(ih*0.475/zoom)',"
                f"settb=AVTB,fps={fps},format=yuv420p[v{idx}]"
            )

        # Chain xfade transitions between consecutive beats
        prev_label = "v0"
        for idx in range(1, total_beats):
            trans = XFADE_TRANSITIONS[(idx - 1) % len(XFADE_TRANSITIONS)]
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

    # 5. Automated QC Runner
    qc = run_automated_qc(
        spec=spec,
        mp4_path=output_mp4,
        boxes=all_boxes,
        ass_safe_ok=ass_ok,
        contact_sheet_png=contact_sheet_png,
        run_whisper=run_whisper,
    )

    return {
        "slug": spec.slug,
        "output_mp4": output_mp4,
        "theme_key": plan.theme_key,
        "voice": f"{voice_mod.TTS_ENGINE} {plan.voice} rate {plan.rate}",
        "render_wall_sec": render_wall_sec,
        "caption_cue_count": len(cues),
        "qc": qc,
    }


def run_automated_qc(
    spec: ShortSpec,
    mp4_path: str,
    boxes: Sequence[BoundingBox],
    ass_safe_ok: bool = True,
    contact_sheet_png: Optional[str] = None,
    run_whisper: bool = True,
) -> AutomatedQCResult:
    """Publish-guard automated QC runner with hard numeric thresholds."""
    sha = compute_sha256(mp4_path)
    probe = probe_video(mp4_path)
    loudness = voice_mod.measure_loudness(mp4_path)
    audio_start = voice_mod.detect_audio_start_sec(mp4_path)
    long_silences = voice_mod.find_long_silences(mp4_path, min_gap_sec=0.75)

    issues: list[str] = []
    if not ass_safe_ok:
        issues.append("ASS caption coordinates failed safe-zone validation.")

    lufs = loudness.get("integrated_lufs", -99.0)
    if not (QC_MIN_LUFS <= lufs <= QC_MAX_LUFS):
        issues.append(f"Integrated loudness {lufs:.2f} LUFS outside [{QC_MIN_LUFS}, {QC_MAX_LUFS}].")
    if loudness.get("max_volume_db", 0.0) > QC_MAX_PEAK_DB:
        issues.append(f"Max peak {loudness['max_volume_db']:.2f} dB exceeds {QC_MAX_PEAK_DB} dB.")
    if audio_start > QC_MAX_AUDIO_START_SEC:
        issues.append(f"Audio start {audio_start:.3f}s exceeds {QC_MAX_AUDIO_START_SEC}s.")
    if long_silences:
        issues.append(f"Detected {len(long_silences)} dead-air silence gap(s) >= 0.75s.")

    whisper_text = ""
    whisper_sim = 1.0
    if run_whisper:
        whisper_text, whisper_sim = verify_audio_with_whisper(mp4_path, spec.full_script)
        if whisper_sim < QC_MIN_WHISPER_SIMILARITY:
            issues.append(
                f"Whisper transcript similarity {whisper_sim:.3f} below threshold {QC_MIN_WHISPER_SIMILARITY:.2f}."
            )

    sheet_out: Optional[str] = None
    if contact_sheet_png:
        sheet_out = generate_contact_sheet(mp4_path, contact_sheet_png, float(probe["duration"]))

    compliance = validate_short_package(
        spec=spec,
        video_path=mp4_path,
        ffprobe_data=probe,
        leading_silence_sec=audio_start,
        rendered_boxes=boxes,
        sha256_override=sha,
        loudness=loudness,
    )
    if not compliance.passed:
        for g in compliance.gates:
            if g.status != "PASS":
                issues.append(f"Compliance gate {g.gate} FAILED: {g.notes}")

    return AutomatedQCResult(
        passed=(len(issues) == 0 and compliance.passed),
        sha256=sha,
        probe=probe,
        loudness=loudness,
        audio_start_sec=audio_start,
        long_silences=long_silences,
        whisper_transcript=whisper_text,
        whisper_similarity=whisper_sim,
        ass_safe_ok=ass_safe_ok,
        contact_sheet_path=sheet_out,
        compliance=compliance,
        issues=issues,
    )
