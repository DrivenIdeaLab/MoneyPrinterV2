#!/usr/bin/env python3
"""Render Week 1 Shed Gear AU (@ShedGearAU) Shorts locally at $0 external spend.

Voice: edge-tts en-AU-WilliamNeural (+8%), loudnorm -14 LUFS / -1.5 dBTP.
APPROVE-FIRST GATE: Does NOT upload anything to YouTube.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

from faster_whisper import WhisperModel

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_TRACKING_ID,
    CHANNEL_HANDLE,
    CHANNEL_NAME,
    CHANNEL_URL,
    compute_sha256,
    format_compliance_table,
    probe_video,
    render_short_video,
    validate_short_package,
)
from niches.shed_gear_voice import TTS_ENGINE, TTS_RATE, TTS_VOICE
from niches.shed_gear_w1_catalog import WEEK1_SHORTS


def extract_keyframes(mp4_path: Path, out_dir: Path, slug: str, duration: float) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for tag, ts in (("t005", 0.05), ("t30", duration * 0.3), ("t60", duration * 0.6), ("tend", duration - 0.8)):
        out_png = out_dir / f"{slug}_{tag}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(mp4_path), "-frames:v", "1", str(out_png)],
            check=True,
        )
        saved.append(str(out_png))
    return saved


def main() -> int:
    out_dir = ROOT_DIR / ".mp" / "w1"
    kf_dir = out_dir / "keyframes_v2"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Loading faster-whisper base model for transcript verification...")
    whisper_model = WhisperModel("base", device="cpu", compute_type="int8")

    results: list[dict] = []
    bt = chr(96)
    fence = bt * 3

    for idx, spec in enumerate(WEEK1_SHORTS, start=1):
        print(f"\n=== Rendering Short {idx}/3: {spec.slug} ===")
        t_render_start = time.time()
        mp4_path = out_dir / f"{spec.slug}.mp4"
        info = render_short_video(spec=spec, output_mp4=str(mp4_path))
        render_sec = time.time() - t_render_start

        probe = probe_video(str(mp4_path))
        sha = compute_sha256(str(mp4_path))
        report = validate_short_package(
            spec=spec,
            video_path=str(mp4_path),
            ffprobe_data=probe,
            leading_silence_sec=info["leading_silence_sec"],
            rendered_boxes=info["rendered_boxes"],
            sha256_override=sha,
            loudness=info["loudness"],
        )
        keyframes = extract_keyframes(mp4_path, kf_dir, spec.slug, probe["duration"])

        segments, _ = whisper_model.transcribe(str(mp4_path), beam_size=5)
        transcript = " ".join(seg.text.strip() for seg in segments).strip()
        loud = info["loudness"]

        print(
            f"  MP4: {mp4_path} | {probe['width']}x{probe['height']} "
            f"{probe['video_codec']}/{probe['audio_codec']} {probe['audio_sample_rate']}Hz | "
            f"{probe['duration']:.2f}s | audio_start={info['leading_silence_sec']:.3f}s | render={render_sec:.1f}s"
        )
        print(
            f"  Voice: {info['voice_engine']} {info['voice']} {info['rate']} | "
            f"mean {loud['mean_volume_db']} dB | max {loud['max_volume_db']} dB | "
            f"{loud['integrated_lufs']} LUFS | TP {loud['true_peak_dbfs']} dBFS | long silences: {info['long_silences']}"
        )
        print(f"  SHA-256: {sha}")
        print(f"  Caption cues: {info['caption_cues']} | Compliance passed: {report.passed}")
        print(f"  Whisper transcript: {transcript}")

        if not report.passed:
            print("  COMPLIANCE FAILURE:")
            print(format_compliance_table(report))
            return 1

        results.append(
            {
                "index": idx,
                "slug": spec.slug,
                "mp4_path": str(mp4_path),
                "sha256": sha,
                "ffprobe": probe,
                "leading_silence_sec": info["leading_silence_sec"],
                "loudness": loud,
                "long_silences": info["long_silences"],
                "voice": f"{info['voice_engine']} {info['voice']} rate {info['rate']}",
                "caption_cues": info["caption_cues"],
                "render_wall_sec": round(render_sec, 2),
                "whisper_transcript": transcript,
                "keyframes": keyframes,
                "title": spec.title,
                "title_len": len(spec.title),
                "description": spec.description,
                "hashtags": list(spec.hashtags),
                "visibility": spec.visibility,
                "pinned_comment": spec.pinned_comment,
                "affiliate_url": spec.affiliate_url,
                "full_script": spec.full_script,
                "loop_bridge_note": spec.loop_bridge_note,
                "compliance_passed": report.passed,
                "compliance_table": format_compliance_table(report),
            }
        )

    manifest_path = out_dir / "w1_manifest_v2.json"
    manifest_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    packet = [
        f"# Week 1 Approval Packet (v2 re-render) — Shed Gear AU ({bt}@ShedGearAU{bt})",
        "",
        f"- **Bot:** MP2 ({bt}DrivenIdeaLab/MoneyPrinterV2{bt})",
        f"- **Channel:** {CHANNEL_NAME} ({CHANNEL_HANDLE} — {CHANNEL_URL})",
        f"- **Status:** APPROVE-FIRST LOCKED ({bt}visibility: private{bt} — ZERO public uploads). v1 hashes superseded after Nathan's 5/10 hold (voice feedback).",
        "- **Outreach:** OFF (zero emails/outreach sent)",
        f"- **External Spend:** $0.00 AUD (free {bt}{TTS_ENGINE}{bt} neural TTS + Pillow/FFmpeg + {bt}faster-whisper{bt})",
        f"- **Voice:** {bt}{TTS_ENGINE}{bt} — {bt}{TTS_VOICE}{bt} (Australian neural), rate {bt}{TTS_RATE}{bt}; two-pass {bt}loudnorm{bt} target -14 LUFS / -1.5 dBTP",
        f"- **Amazon Associates AU tracking ID:** {bt}{AFFILIATE_TRACKING_ID}{bt} (live tagged Amazon AU search links)",
        f"- **Mandatory Disclosure:** {bt}{AFFILIATE_DISCLOSURE}{bt}",
        "",
        "---",
        "",
    ]
    for item in results:
        p = item["ffprobe"]
        loud = item["loudness"]
        packet.extend(
            [
                f"## Short {item['index']}: {item['title']}",
                "",
                f"- **File Path:** {bt}{item['mp4_path']}{bt}",
                f"- **SHA-256:** {bt}{item['sha256']}{bt}",
                f"- **ffprobe:** {bt}{p['width']}x{p['height']}{bt}, {bt}{p['video_codec']}{bt} / {bt}{p['audio_codec']}{bt} ({p['audio_sample_rate']} Hz, {p['audio_channels']}ch), duration {bt}{p['duration']:.2f}s{bt}, size {bt}{p['size_bytes']:,}{bt} bytes",
                f"- **Voice:** {item['voice']}",
                f"- **Loudness:** mean {bt}{loud['mean_volume_db']} dB{bt}, max {bt}{loud['max_volume_db']} dB{bt}, integrated {bt}{loud['integrated_lufs']} LUFS{bt}, true peak {bt}{loud['true_peak_dbfs']} dBFS{bt}",
                f"- **Audio Start:** first audible sound at {bt}{item['leading_silence_sec']:.3f}s{bt}; silences >= 0.7s: {bt}{len(item['long_silences'])}{bt}",
                f"- **Captions:** {item['caption_cues']} word-synced phrase cues (edge-tts WordBoundary), active word highlighted",
                f"- **Render Wall Time:** {bt}{item['render_wall_sec']}s{bt}",
                f"- **Visibility:** {bt}{item['visibility']}{bt} (pending Nathan's explicit approve-first sign-off)",
                f"- **Affiliate link:** {item['affiliate_url']}",
                "",
                "### Exact Metadata",
                f"- **Title ({item['title_len']}/60 chars):** {bt}{item['title']}{bt}",
                f"- **Hashtags:** {bt}{' '.join(item['hashtags'])}{bt}",
                "- **Description:**",
                f"{fence}text",
                item["description"],
                fence,
                "- **Pinned Comment:**",
                f"{fence}text",
                item["pinned_comment"],
                fence,
                "- **Spoken Script & Loop Bridge:**",
                f"{fence}text",
                item["full_script"],
                fence,
                f"  - *Loop bridge:* {item['loop_bridge_note']}",
                f"- **Whisper (base) transcript check:** {item['whisper_transcript']}",
                "",
                "### Pre-Upload Compliance & Approval Gate",
                "",
                item["compliance_table"],
                "",
                "---",
                "",
            ]
        )

    packet_path = ROOT_DIR / "battle" / "W1_APPROVAL_PACKET.md"
    packet_path.write_text("\n".join(packet), encoding="utf-8")
    print(f"\nSaved manifest -> {manifest_path}")
    print(f"Saved approval packet -> {packet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
