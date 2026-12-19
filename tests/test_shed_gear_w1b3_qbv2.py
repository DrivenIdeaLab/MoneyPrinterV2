"""Unit tests for Quality Bar v2 QC, Direct Amazon AU ASIN validator,
MoneyPrinter-Lab artifact loader, and Week 1 Batch 3 Shorts #7-#10."""

from __future__ import annotations

import dataclasses
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from niches.shed_gear_au import ShortBeat, ShortSpec, validate_short_package
from niches.shed_gear_qbv2 import (
    HomelabArtifactLoader,
    MissingHomelabArtifactError,
    copy_consistency_check,
    validate_direct_amazon_au_link,
    validate_quality_bar_v2,
)
from niches.shed_gear_w1b2_catalog import SHORT_04_DRILL_BITS, SHORT_05_SPANNERS, SHORT_06_MULTIMETER
from niches.shed_gear_w1b3_catalog import (
    AUTO_12V_ELECTRICAL_DISCLAIMER,
    MECHANICAL_WORKSHOP_DISCLAIMER,
    SHORT_07_SCREW_EXTRACTORS,
    SHORT_08_DIGITAL_CALIPER,
    SHORT_09_WIRE_STRIPPER_CRIMPER,
    SHORT_10_MAGNETIC_PARTS_TRAY,
    W1B3_PLANS,
)


class TestQualityBarV2QC(unittest.TestCase):
    def test_all_four_batch3_shorts_pass_quality_bar_v2_and_compliance(self) -> None:
        self.assertEqual(len(W1B3_PLANS), 4)
        for plan in W1B3_PLANS:
            report = validate_quality_bar_v2(plan)
            self.assertTrue(
                report.passed,
                f"{plan.spec.slug} failed Quality Bar v2: {report.all_issues}",
            )
            # Also verify compatibility with core 5-gate compliance checker (simulated ffprobe)
            core_report = validate_short_package(
                plan.spec,
                video_path=f"/tmp/{plan.spec.slug}.mp4",
                ffprobe_data={
                    "width": 1080,
                    "height": 1920,
                    "video_codec": "h264",
                    "audio_codec": "aac",
                    "duration": 31.5,
                },
                leading_silence_sec=0.02,
                sha256_override="0" * 64,
                loudness={"mean_volume_db": -16.0, "max_volume_db": -1.5, "integrated_lufs": -14.0},
            )
            self.assertTrue(
                core_report.passed,
                f"{plan.spec.slug} failed core compliance: "
                f"{[(g.gate, g.notes) for g in core_report.gates if g.status != 'PASS']}",
            )

    def test_zero_topic_or_asin_overlap_with_previous_batches(self) -> None:
        b2_slugs = {p.spec.slug for p in (SHORT_04_DRILL_BITS, SHORT_05_SPANNERS, SHORT_06_MULTIMETER)}
        b3_slugs = {p.spec.slug for p in W1B3_PLANS}
        self.assertTrue(b2_slugs.isdisjoint(b3_slugs))
        asins = [p.asin for p in W1B3_PLANS]
        self.assertEqual(len(set(asins)), 4)

    def test_rejects_generic_amazon_search_link(self) -> None:
        bad_url = "https://www.amazon.com.au/s?k=screw+extractor&tag=mp2-shed-22"
        spec = dataclasses.replace(
            SHORT_07_SCREW_EXTRACTORS.spec,
            affiliate_url=bad_url,
            description=SHORT_07_SCREW_EXTRACTORS.spec.description.replace(
                SHORT_07_SCREW_EXTRACTORS.spec.affiliate_url, bad_url
            ),
            pinned_comment=SHORT_07_SCREW_EXTRACTORS.spec.pinned_comment.replace(
                SHORT_07_SCREW_EXTRACTORS.spec.affiliate_url, bad_url
            ),
        )
        issues = validate_direct_amazon_au_link(spec)
        self.assertTrue(any("DIRECT_LINK_REQUIRED" in i for i in issues), issues)

    def test_rejects_frame1_text_card_opener(self) -> None:
        for bad_mode in ("text_card", "chapter_title", "quote_card"):
            issues = copy_consistency_check(SHORT_07_SCREW_EXTRACTORS.spec, frame1_mode=bad_mode)
            self.assertTrue(
                any("FRAME1_VISUAL_PROOF_REQUIRED" in i for i in issues),
                f"Expected frame1 rejection for {bad_mode}, got {issues}",
            )

    def test_catches_mismatched_card_label_noise_vs_wear(self) -> None:
        bad_beat = dataclasses.replace(
            SHORT_08_DIGITAL_CALIPER.spec.beats[2],
            stats=(("Noise", "Wear Resistant", "Stops rust and abrasion in dusty sheds"),),
        )
        bad_beats = list(SHORT_08_DIGITAL_CALIPER.spec.beats)
        bad_beats[2] = bad_beat
        bad_spec = dataclasses.replace(SHORT_08_DIGITAL_CALIPER.spec, beats=tuple(bad_beats))
        issues = copy_consistency_check(bad_spec, frame1_mode="visual_proof")
        self.assertTrue(any("CARD_LABEL_MISMATCH" in i for i in issues), issues)

    def test_catches_irrelevant_torque_disclaimer_on_non_torque_video(self) -> None:
        bad_disclaimer = "Always calibrate your torque wrench to manufacturer torque specs."
        bad_spec = dataclasses.replace(
            SHORT_10_MAGNETIC_PARTS_TRAY.spec,
            safety_disclaimer=bad_disclaimer,
            description=SHORT_10_MAGNETIC_PARTS_TRAY.spec.description.replace(
                MECHANICAL_WORKSHOP_DISCLAIMER, bad_disclaimer
            ),
        )
        issues = copy_consistency_check(bad_spec, frame1_mode="visual_proof")
        self.assertTrue(any("IRRELEVANT_TORQUE_DISCLAIMER" in i for i in issues), issues)

    def test_catches_irrelevant_240v_disclaimer_on_mechanical_tool_and_requires_on_electrical(self) -> None:
        # 1. Pasting 240V disclaimer onto magnetic tray (mechanical) must fail
        bad_mech = dataclasses.replace(
            SHORT_10_MAGNETIC_PARTS_TRAY.spec,
            safety_disclaimer=AUTO_12V_ELECTRICAL_DISCLAIMER,
            description=SHORT_10_MAGNETIC_PARTS_TRAY.spec.description.replace(
                MECHANICAL_WORKSHOP_DISCLAIMER, AUTO_12V_ELECTRICAL_DISCLAIMER
            ),
        )
        mech_issues = copy_consistency_check(bad_mech, frame1_mode="visual_proof")
        self.assertTrue(any("IRRELEVANT_ELECTRICAL_DISCLAIMER" in i for i in mech_issues), mech_issues)

        # 2. Removing 240V electrician disclaimer from Short #9 (12V wiring) must fail
        bad_elec = dataclasses.replace(
            SHORT_09_WIRE_STRIPPER_CRIMPER.spec,
            safety_disclaimer=MECHANICAL_WORKSHOP_DISCLAIMER,
            description=SHORT_09_WIRE_STRIPPER_CRIMPER.spec.description.replace(
                AUTO_12V_ELECTRICAL_DISCLAIMER, MECHANICAL_WORKSHOP_DISCLAIMER
            ),
        )
        elec_issues = copy_consistency_check(bad_elec, frame1_mode="visual_proof")
        self.assertTrue(any("MISSING_ELECTRICAL_DISCLAIMER" in i for i in elec_issues), elec_issues)

    def test_catches_script_overlay_number_and_lexical_drift(self) -> None:
        drifted_beat = ShortBeat(
            beat_id=3,
            layout="stat_grid",
            badge="DRIFT",
            headline="HYDRAULIC JACK CAPACITY",
            caption="Rated to 3500kg workshop lift",
            stats=(("Load", "3500kg", "Heavy garage floor lift"),),
            narration="A 150mm stainless steel caliper measures metric bolts down to 0.01mm.",
        )
        bad_beats = list(SHORT_08_DIGITAL_CALIPER.spec.beats)
        bad_beats[2] = drifted_beat
        bad_spec = dataclasses.replace(SHORT_08_DIGITAL_CALIPER.spec, beats=tuple(bad_beats))
        issues = copy_consistency_check(bad_spec, frame1_mode="visual_proof")
        self.assertTrue(any("SCRIPT_OVERLAY_NUMBER_DRIFT" in i for i in issues), issues)
        self.assertTrue(any("SCRIPT_OVERLAY_LEXICAL_DRIFT" in i for i in issues), issues)


class TestHomelabArtifactLoader(unittest.TestCase):
    def test_strict_mode_blocks_missing_artifacts_and_fallback_allows_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            loader = HomelabArtifactLoader(lab_dir=tmp)
            with self.assertRaises(MissingHomelabArtifactError):
                loader.resolve_plan_artifacts(SHORT_07_SCREW_EXTRACTORS, strict_artifacts=True)

            resolutions = loader.resolve_plan_artifacts(
                SHORT_07_SCREW_EXTRACTORS,
                strict_artifacts=False,
                allow_local_fallback=True,
            )
            self.assertEqual(len(resolutions), 3)
            self.assertTrue(all(r.source == "local_fallback" and r.path is None for r in resolutions))
            canvas = loader.load_image_canvas(resolutions[0])
            self.assertEqual(canvas.size, (1080, 1920))

    def test_loads_real_homelab_artifact_png_when_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            loader = HomelabArtifactLoader(lab_dir=tmp)
            out_dir = Path(tmp) / "artifacts" / "mp2" / "w1b3"
            out_dir.mkdir(parents=True, exist_ok=True)
            for slot in SHORT_07_SCREW_EXTRACTORS.artifact_slots:
                img_path = out_dir / f"mp2-s07-{slot}.png"
                Image.new("RGB", (1080, 1920), (20, 30, 40)).save(img_path)

            resolutions = loader.resolve_plan_artifacts(SHORT_07_SCREW_EXTRACTORS, strict_artifacts=True)
            self.assertEqual(len(resolutions), 3)
            self.assertTrue(all(r.source == "homelab_artifact" and r.path is not None for r in resolutions))
            loaded = loader.load_image_canvas(resolutions[0])
            self.assertEqual(loaded.size, (1080, 1920))



class TestQualityBarV2Renderer(unittest.TestCase):
    def test_resolve_beat_slots_locks_frame1_and_covers_all_w1b3_plans(self) -> None:
        from niches.shed_gear_qbv2_render import resolve_beat_slots

        for plan in W1B3_PLANS:
            slots = resolve_beat_slots(plan)
            self.assertEqual(len(slots), len(plan.spec.beats))
            self.assertEqual(slots[0], "frame1")
            for s in slots:
                self.assertIn(s, plan.artifact_slots)

        with self.assertRaises(ValueError):
            resolve_beat_slots(
                SHORT_07_SCREW_EXTRACTORS,
                beat_slot_map=("scene2", "frame1", "scene2", "scene3", "scene3"),
            )

    def test_render_qbv2_scene_frame_frame1_clean_and_beats_in_safe_zone(self) -> None:
        from niches.shed_gear_au import SAFE_X_MAX, SAFE_X_MIN, SAFE_Y_MAX, SAFE_Y_MIN
        from niches.shed_gear_qbv2_render import render_qbv2_scene_frame

        photo = Image.new("RGB", (1080, 1920), (42, 48, 56))
        spec = SHORT_07_SCREW_EXTRACTORS.spec

        # Beat 0 (Frame 1): zero text-card overlay boxes
        f0, boxes0 = render_qbv2_scene_frame(photo, spec.beats[0], 0, len(spec.beats), SHORT_07_SCREW_EXTRACTORS.theme_key)
        self.assertEqual(f0.size, (1080, 1920))
        self.assertEqual(boxes0, [])

        # Beats 1..N-1: sleek translucent pill strictly inside safe zone
        for idx in range(1, len(spec.beats)):
            img, boxes = render_qbv2_scene_frame(photo, spec.beats[idx], idx, len(spec.beats), SHORT_07_SCREW_EXTRACTORS.theme_key)
            self.assertEqual(img.size, (1080, 1920))
            self.assertEqual(len(boxes), 1)
            b = boxes[0]
            self.assertGreaterEqual(b.x1, SAFE_X_MIN)
            self.assertLessEqual(b.x2, SAFE_X_MAX)
            self.assertGreaterEqual(b.y1, SAFE_Y_MIN)
            self.assertLessEqual(b.y2, SAFE_Y_MAX)


if __name__ == "__main__":
    unittest.main()
