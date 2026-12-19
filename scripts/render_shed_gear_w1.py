#!/usr/bin/env python3
"""Render Week 1 Shed Gear AU (@ShedGearAU) Shorts locally at $0 external spend.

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
from kittentts import KittenTTS as KittenModel

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_LINK_PLACEHOLDER,
    CHANNEL_HANDLE,
    CHANNEL_NAME,
    CHANNEL_URL,
    compute_sha256,
    draft_hooks_with_ollama,
    format_compliance_table,
    probe_video,
    render_short_video,
    validate_short_package,
)
from niches.shed_gear_w1_catalog import WEEK1_SHORTS


def extract_keyframes(mp4_path: Path, out_dir: Path, slug: str) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for tag, ts in (("t005", "0.5"), ("t120", "12.0")):
        out_png = out_dir / f"{slug}_{tag}.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", ts, "-i", str(mp4_path),
                "-frames:v", "1", str(out_png),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        saved.append(str(out_png))
    return saved


def main() -> int:
    out_dir = ROOT_DIR / ".mp" / "w1"
    kf_dir = out_dir / "keyframes"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Loading KittenTTS model once...")
    tts_model = KittenModel("KittenML/kitten-tts-mini-0.8")

    print("Loading faster-whisper tiny.en model for STT verification...")
    whisper_model = WhisperModel("tiny.en", device="cpu", compute_type="int8")

    results: list[dict] = []
    bt = chr(96)
    fence = bt * 3

    for idx, spec in enumerate(WEEK1_SHORTS, start=1):
        print(f"\n=== Rendering Short {idx}/3: {spec.slug} ===")
        t0 = time.time()

        ollama_hooks = draft_hooks_with_ollama(
            spec.topic,
            [b.caption for b in spec.beats[:3]],
            model_name="llama3.1:8b",
        )
        t_llm = time.time() - t0
        print(f"  Ollama hook brainstorm ({t_llm:.1f}s) complete.")

        t_render_start = time.time()
        mp4_path = out_dir / f"{spec.slug}.mp4"
        render_info = render_short_video(
            spec=spec,
            output_mp4=str(mp4_path),
            voice="Jasper",
            tts_model=tts_model,
        )
        render_sec = time.time() - t_render_start

        probe = probe_video(str(mp4_path))
        sha = compute_sha256(str(mp4_path))
        report = validate_short_package(
            spec=spec,
            video_path=str(mp4_path),
            ffprobe_data=probe,
            leading_silence_sec=render_info["leading_silence_sec"],
            rendered_boxes=render_info["rendered_boxes"],
            sha256_override=sha,
        )
        keyframes = extract_keyframes(mp4_path, kf_dir, spec.slug)

        segments, _ = whisper_model.transcribe(str(mp4_path), beam_size=1)
        transcript = " ".join(seg.text.strip() for seg in segments).strip()

        print(
            f"  MP4: {mp4_path} | {probe['width']}x{probe['height']} "
            f"{probe['video_codec']}/{probe['audio_codec']} | {probe['duration']:.2f}s | "
            f"first_audio={render_info['leading_silence_sec']:.3f}s | render={render_sec:.2f}s"
        )
        print(f"  SHA-256: {sha}")
        print(f"  Compliance passed: {report.passed}")
        print(f"  Whisper transcript preview: {transcript[:120]}...")

        if not report.passed:
            print("  COMPLIANCE FAILURE:")
            print(format_compliance_table(report))
            return 1

        results.append(
            {
                "index": idx,
                "slug": spec.slug,
                "topic": spec.topic,
                "mp4_path": str(mp4_path),
                "sha256": sha,
                "ffprobe": probe,
                "leading_silence_sec": render_info["leading_silence_sec"],
                "render_wall_sec": round(render_sec, 2),
                "ollama_wall_sec": round(t_llm, 2),
                "ollama_hook_variants": ollama_hooks,
                "whisper_transcript": transcript,
                "keyframes": keyframes,
                "title": spec.title,
                "title_len": len(spec.title),
                "description": spec.description,
                "hashtags": list(spec.hashtags),
                "visibility": spec.visibility,
                "pinned_comment": spec.pinned_comment,
                "full_script": spec.full_script,
                "loop_bridge_note": spec.loop_bridge_note,
                "compliance_passed": report.passed,
                "compliance_table": format_compliance_table(report),
            }
        )

    manifest_path = out_dir / "w1_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    packet_lines = [
        f"# Week 1 Approval Packet — Shed Gear AU ({bt}@ShedGearAU{bt})",
        "",
        f"- **Bot:** MP2 ({bt}DrivenIdeaLab/MoneyPrinterV2{bt})",
        f"- **Channel:** {CHANNEL_NAME} ({CHANNEL_HANDLE} — {CHANNEL_URL})",
        f"- **Status:** APPROVE-FIRST LOCKED ({bt}visibility: private{bt} — ZERO public uploads performed)",
        "- **Outreach:** OFF (zero emails/outreach sent)",
        f"- **External Spend:** $0.00 AUD (100% local Ollama {bt}llama3.1:8b{bt} + KittenTTS + Pillow/FFmpeg + {bt}faster-whisper{bt})",
        f"- **Affiliate Placeholder:** {bt}{AFFILIATE_LINK_PLACEHOLDER}{bt} (pending Nathan's Amazon Associates AU tracking ID)",
        f"- **Mandatory Disclosure:** {bt}{AFFILIATE_DISCLOSURE}{bt}",
        "",
        "---",
        "",
    ]

    for item in results:
        p = item["ffprobe"]
        tags_str = " ".join(item["hashtags"])
        packet_lines.extend(
            [
                f"## Short {item['index']}: {item['title']}",
                "",
                f"- **File Path:** {bt}{item['mp4_path']}{bt}",
                f"- **SHA-256:** {bt}{item['sha256']}{bt}",
                f"- **ffprobe:** {bt}{p['width']}x{p['height']}{bt}, {bt}{p['video_codec']}{bt} / {bt}{p['audio_codec']}{bt} ({p['audio_sample_rate']} Hz, {p['audio_channels']}ch), duration {bt}{p['duration']:.2f}s{bt}, size {bt}{p['size_bytes']:,}{bt} bytes",
                f"- **Audio Start:** First non-silent sample at {bt}{item['leading_silence_sec']:.3f}s{bt} (zero dead silence at 0.0s)",
                f"- **Render Wall Time:** {bt}{item['render_wall_sec']}s{bt} (local FFmpeg/Pillow/KittenTTS)",
                f"- **Visibility:** {bt}{item['visibility']}{bt} (pending Nathan's explicit approve-first sign-off)",
                "",
                "### Exact Metadata",
                f"- **Title ({item['title_len']}/60 chars):** {bt}{item['title']}{bt}",
                f"- **Hashtags:** {bt}{tags_str}{bt}",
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
    packet_path.write_text("\n".join(packet_lines), encoding="utf-8")
    print(f"\nSaved manifest -> {manifest_path}")
    print(f"Saved approval packet -> {packet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
