#!/usr/bin/env python3
"""Render Week 1 Batch 2 Shorts for Shed Gear AU (@ShedGearAU) using the v3 pipeline.

Outputs MP4s to /workspace/MoneyPrinterV2/.mp/w1b2/ and 3-frame QC contact sheets
to /workspace/MoneyPrinterV2/.mp/w1b2/qc/. Zero public uploads (approve-first locked).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niches.shed_gear_au import format_compliance_table
from niches.shed_gear_pipeline import render_v3_short
from niches.shed_gear_w1b2_catalog import WEEK1_BATCH2_PLANS


def main() -> int:
    out_dir = ROOT / ".mp" / "w1b2"
    qc_dir = out_dir / "qc"
    out_dir.mkdir(parents=True, exist_ok=True)
    qc_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    all_ok = True
    for plan in WEEK1_BATCH2_PLANS:
        slug = plan.spec.slug
        mp4_path = str(out_dir / f"{slug}.mp4")
        sheet_path = str(qc_dir / f"{slug}_contact.png")
        print(f"=== Rendering {slug} (theme={plan.theme_key}) ===", flush=True)
        res = render_v3_short(
            plan=plan,
            output_mp4=mp4_path,
            contact_sheet_png=sheet_path,
            run_whisper=True,
        )
        qc = res["qc"]
        all_ok = all_ok and qc.passed
        print(
            f"  Done in {res['render_wall_sec']}s | dur={qc.probe['duration']:.2f}s | "
            f"LUFS={qc.loudness['integrated_lufs']:.1f} | peak={qc.loudness['max_volume_db']:.1f}dB | "
            f"start={qc.audio_start_sec:.3f}s | whisper_sim={qc.whisper_similarity:.3f} | "
            f"QC={'PASS' if qc.passed else 'FAIL'}",
            flush=True,
        )
        print(f"  SHA-256: {qc.sha256}", flush=True)
        if qc.issues:
            print(f"  ISSUES: {qc.issues}", flush=True)
        print(format_compliance_table(qc.compliance), flush=True)

        summary.append({
            "slug": slug,
            "title": plan.spec.title,
            "theme_key": plan.theme_key,
            "output_mp4": mp4_path,
            "contact_sheet_png": qc.contact_sheet_path,
            "sha256": qc.sha256,
            "render_wall_sec": res["render_wall_sec"],
            "voice": res["voice"],
            "caption_cue_count": res["caption_cue_count"],
            "probe": qc.probe,
            "loudness": qc.loudness,
            "audio_start_sec": qc.audio_start_sec,
            "long_silences": qc.long_silences,
            "whisper_similarity": qc.whisper_similarity,
            "whisper_transcript": qc.whisper_transcript,
            "ass_safe_ok": qc.ass_safe_ok,
            "passed": qc.passed,
            "issues": qc.issues,
            "gates": [{"gate": g.gate, "status": g.status, "notes": g.notes} for g in qc.compliance.gates],
        })

    manifest_path = out_dir / "w1b2_manifest.json"
    manifest_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSaved manifest -> {manifest_path}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
