import unittest
import numpy as np

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_LINK_PLACEHOLDER,
    MAX_TITLE_LENGTH,
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    BoundingBox,
    SafeZoneCanvas,
    ShortSpec,
    build_metadata_prompt,
    build_script_prompt,
    format_compliance_table,
    render_beat_frame,
    trim_silence,
    validate_short_package,
)
from niches.shed_gear_w1_catalog import WEEK1_SHORTS


VALID_PROBE = {
    "width": 1080,
    "height": 1920,
    "video_codec": "h264",
    "audio_codec": "aac",
    "audio_sample_rate": 44100,
    "audio_channels": 2,
    "duration": 29.5,
    "size_bytes": 1_500_000,
}

FAKE_SHA256 = "a" * 64


class ShedGearAuTests(unittest.TestCase):
    def test_prompts_enforce_au_niche_disclosure_and_no_filler(self) -> None:
        script_prompt = build_script_prompt("6-point sockets", ["Grips flat flanks"])
        self.assertIn("Shed Gear AU", script_prompt)
        self.assertIn("Australian", script_prompt)
        self.assertIn("Hey guys", script_prompt)

        meta_prompt = build_metadata_prompt("6-point sockets", "Script body")
        self.assertIn(AFFILIATE_DISCLOSURE, meta_prompt)
        self.assertIn(AFFILIATE_LINK_PLACEHOLDER, meta_prompt)
        self.assertIn(str(MAX_TITLE_LENGTH), meta_prompt)

    def test_safe_zone_canvas_rejects_out_of_bounds_overlay(self) -> None:
        canvas = SafeZoneCanvas()
        with self.assertRaises(ValueError):
            canvas.rounded_rect("bad_top", 100, 200, 400, 300, radius=8, fill=(255, 255, 255))
        with self.assertRaises(ValueError):
            canvas.rounded_rect("bad_bottom", 100, 1400, 400, 1500, radius=8, fill=(255, 255, 255))
        with self.assertRaises(ValueError):
            canvas.rounded_rect("bad_right", 800, 500, 960, 600, radius=8, fill=(255, 255, 255))

    def test_all_week1_shorts_render_strictly_inside_safe_zone(self) -> None:
        self.assertEqual(len(WEEK1_SHORTS), 3)
        slugs = set()
        for spec in WEEK1_SHORTS:
            slugs.add(spec.slug)
            self.assertLessEqual(len(spec.title), MAX_TITLE_LENGTH)
            self.assertEqual(spec.visibility, "private")
            for idx, beat in enumerate(spec.beats):
                img, boxes = render_beat_frame(beat, idx, len(spec.beats), 0.5)
                self.assertEqual(img.size, (1080, 1920))
                self.assertGreater(len(boxes), 0)
                for box in boxes:
                    self.assertTrue(
                        box.is_within_safe_zone(),
                        f"{spec.slug} beat {beat.beat_id} box {box} outside safe zone "
                        f"x=[{SAFE_X_MIN},{SAFE_X_MAX}] y=[{SAFE_Y_MIN},{SAFE_Y_MAX}]",
                    )
        self.assertEqual(len(slugs), 3)

    def test_week1_catalog_passes_all_compliance_gates(self) -> None:
        for spec in WEEK1_SHORTS:
            boxes = []
            for idx, beat in enumerate(spec.beats):
                _, beat_boxes = render_beat_frame(beat, idx, len(spec.beats), 0.5)
                boxes.extend(beat_boxes)
            report = validate_short_package(
                spec=spec,
                video_path=f"/tmp/{spec.slug}.mp4",
                ffprobe_data=VALID_PROBE,
                leading_silence_sec=0.015,
                rendered_boxes=boxes,
                sha256_override=FAKE_SHA256,
            )
            self.assertTrue(report.passed, format_compliance_table(report))
            table = format_compliance_table(report)
            self.assertIn("GO (READY FOR NATHAN APPROVE-FIRST REVIEW)", table)

    def test_compliance_fails_on_title_too_long_or_public_visibility(self) -> None:
        base = WEEK1_SHORTS[0]
        bad = ShortSpec(
            slug=base.slug,
            topic=base.topic,
            title="X" * 61,
            description=base.description,
            hashtags=base.hashtags,
            pinned_comment=base.pinned_comment,
            beats=base.beats,
            visibility="public",
        )
        report = validate_short_package(
            spec=bad,
            video_path="/tmp/test.mp4",
            ffprobe_data=VALID_PROBE,
            sha256_override=FAKE_SHA256,
        )
        self.assertFalse(report.passed)
        meta_gate = next(g for g in report.gates if g.gate == "Metadata")
        self.assertEqual(meta_gate.status, "FAIL")
        self.assertIn("Title length", meta_gate.notes)
        self.assertIn("private", meta_gate.notes)

    def test_compliance_fails_on_missing_disclosure_or_fake_affiliate_url(self) -> None:
        base = WEEK1_SHORTS[0]
        bad = ShortSpec(
            slug=base.slug,
            topic=base.topic,
            title=base.title,
            description="Great sockets https://amzn.to/fake123 for $49.99",
            hashtags=base.hashtags,
            pinned_comment="Check link",
            beats=base.beats,
            visibility="private",
        )
        report = validate_short_package(
            spec=bad,
            video_path="/tmp/test.mp4",
            ffprobe_data=VALID_PROBE,
            sha256_override=FAKE_SHA256,
        )
        self.assertFalse(report.passed)
        disc_gate = next(g for g in report.gates if g.gate == "Disclosures")
        self.assertEqual(disc_gate.status, "FAIL")
        self.assertIn("Amazon Associates", disc_gate.notes)
        self.assertIn("fabricated", disc_gate.notes)
        self.assertIn("price claim", disc_gate.notes)

    def test_compliance_fails_on_technical_codec_or_safe_zone_violation(self) -> None:
        base = WEEK1_SHORTS[0]
        bad_probe = dict(VALID_PROBE, audio_codec="mp3", width=720)
        bad_box = BoundingBox("overflow", 100, 100, 500, 300)
        report = validate_short_package(
            spec=base,
            video_path="/tmp/test.mp4",
            ffprobe_data=bad_probe,
            leading_silence_sec=0.5,
            rendered_boxes=[bad_box],
            sha256_override=FAKE_SHA256,
        )
        self.assertFalse(report.passed)
        tech_gate = next(g for g in report.gates if g.gate == "Technical")
        self.assertEqual(tech_gate.status, "FAIL")
        self.assertIn("aac", tech_gate.notes)
        self.assertIn("Safe-zone", tech_gate.notes)

    def test_trim_silence_removes_leading_dead_air(self) -> None:
        sr = 24000
        silence = np.zeros(sr, dtype=np.float32)
        tone = np.full(sr // 2, 0.5, dtype=np.float32)
        trimmed = trim_silence(np.concatenate([silence, tone]), sample_rate=sr, lead_pad_ms=10)
        self.assertLess(len(trimmed), len(tone) + int(sr * 0.1))
        self.assertGreater(float(np.max(np.abs(trimmed[: int(sr * 0.05)]))), 0.1)


if __name__ == "__main__":
    unittest.main()
