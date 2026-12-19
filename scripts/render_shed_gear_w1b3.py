#!/usr/bin/env python3
"""Render Week 1 Batch 3 (Quality Bar v2) Shorts (#7-#10) for Shed Gear AU (@ShedGearAU).

Consumes NanoBanana3 PNGs strictly from /workspace/MoneyPrinter-Lab/artifacts/mp2/w1b3/
(strict_artifacts=True). Outputs MP4s to /workspace/MoneyPrinterV2/.mp/w1b3/ and QC
contact sheets + keyframes to /workspace/MoneyPrinterV2/.mp/w1b3/qc/.

Zero public uploads (approve-first locked; visibility: private). $0.00 AUD external spend.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niches.shed_gear_au import format_compliance_table
from niches.shed_gear_qbv2_render import render_qbv2_short
from niches.shed_gear_w1b3_catalog import W1B3_PLANS


def main() -> int:
    out_dir = ROOT / ".mp" / "w1b3"
    qc_dir = out_dir / "qc"
    out_dir.mkdir(parents=True, exist_ok=True)
    qc_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    all_ok = True
    for plan in W1B3_PLANS:
        slug = plan.spec.slug
        mp4_path = str(out_dir / f"{slug}.mp4")
        sheet_path = str(qc_dir / f"{plan.short_code}_contact.png")
        print(f"=== Rendering {plan.short_code}: {slug} (theme={plan.theme_key}) ===", flush=True)
        res = render_qbv2_short(
            plan=plan,
            output_mp4=mp4_path,
            lab_dir="/workspace/MoneyPrinter-Lab",
            strict_artifacts=True,
            allow_local_fallback=False,
            contact_sheet_png=sheet_path,
            keyframe_dir=str(qc_dir),
            run_whisper=True,
        )
        qc = res["qc"]
        qbv2 = res["qbv2_report"]
        passed = bool(qc.passed and qbv2.passed)
        all_ok = all_ok and passed
        print(
            f"  Done in {res['render_wall_sec']}s | dur={qc.probe['duration']:.2f}s | "
            f"res={qc.probe['width']}x{qc.probe['height']} | "
            f"LUFS={qc.loudness['integrated_lufs']:.2f} | peak={qc.loudness['max_volume_db']:.2f}dB | "
            f"start={qc.audio_start_sec:.3f}s | whisper_sim={qc.whisper_similarity:.3f} | "
            f"QBv2={'PASS' if qbv2.passed else 'FAIL'} | QC={'PASS' if qc.passed else 'FAIL'}",
            flush=True,
        )
        print(f"  SHA-256: {qc.sha256}", flush=True)
        product_url = f"https://www.amazon.com.au/dp/{plan.asin}?tag=mp2-shed-22"
        print(f"  Link:    {product_url}", flush=True)
        if qc.issues:
            print(f"  QC ISSUES: {qc.issues}", flush=True)
        if qbv2.all_issues:
            print(f"  QBV2 ISSUES: {qbv2.all_issues}", flush=True)
        print(format_compliance_table(qc.compliance), flush=True)

        summary.append({
            "short_code": plan.short_code,
            "slug": slug,
            "title": plan.spec.title,
            "title_len": len(plan.spec.title),
            "theme_key": plan.theme_key,
            "product_asin": plan.asin,
            "product_url": product_url,
            "product_title": plan.product_title,
            "output_mp4": mp4_path,
            "contact_sheet_png": qc.contact_sheet_path,
            "keyframes": res["keyframes"],
            "artifact_paths": res["artifact_paths"],
            "beat_slots": res["beat_slots"],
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
            "qbv2_passed": qbv2.passed,
            "qbv2_issues": list(qbv2.all_issues),
            "passed": passed,
            "issues": qc.issues,
            "gates": [{"gate": g.gate, "status": g.status, "notes": g.notes} for g in qc.compliance.gates],
        })

    manifest_path = out_dir / "w1b3_manifest.json"
    manifest_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSaved manifest -> {manifest_path} | ALL_OK={all_ok}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
