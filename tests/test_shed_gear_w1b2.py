import unittest
import numpy as np

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    APPROVED_AFFILIATE_URL_PATTERN,
    MAX_TITLE_LENGTH,
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    validate_short_package,
)
from niches.shed_gear_captions import (
    build_ass_document,
    build_kinetic_word_cues,
    hex_to_ass_bgr,
    validate_ass_safe_zone,
)
from niches.shed_gear_pipeline import compute_transcript_similarity
from niches.shed_gear_themes import THEMES, render_v3_beat_scene
from niches.shed_gear_voice import WordTiming, generate_transition_sfx, normalize_for_speech
from niches.shed_gear_w1_catalog import WEEK1_SHORTS
from niches.shed_gear_w1b2_catalog import WEEK1_BATCH2_PLANS


VALID_PROBE = {
    "width": 1080,
    "height": 1920,
    "video_codec": "h264",
    "audio_codec": "aac",
    "audio_sample_rate": 48000,
    "audio_channels": 2,
    "duration": 31.0,
    "size_bytes": 1_800_000,
}
GOOD_LOUDNESS = {
    "mean_volume_db": -17.5,
    "max_volume_db": -3.8,
    "integrated_lufs": -14.1,
    "true_peak_dbfs": -3.8,
}
FAKE_SHA256 = "b" * 64


class ShedGearW1B2PipelineTests(unittest.TestCase):
    def test_hex_to_ass_bgr_conversion(self) -> None:
        self.assertEqual(hex_to_ass_bgr("#F59E0B"), "&H000B9EF5&")
        self.assertEqual(hex_to_ass_bgr("#38BDF8"), "&H00F8BD38&")

    def test_ass_kinetic_captions_respect_safe_zone(self) -> None:
        words = [
            WordTiming("M35", 0.0, 0.3),
            WordTiming("cobalt", 0.3, 0.6),
            WordTiming("resists", 0.6, 0.9),
            WordTiming("heat.", 0.9, 1.3),
            WordTiming("Slow", 1.4, 1.7),
            WordTiming("RPM", 1.7, 2.0),
        ]
        cues = build_kinetic_word_cues(words, beat_index=0, beat_start=0.0, beat_end=2.2)
        self.assertEqual(len(cues), 6)
        ass_text = build_ass_document(cues, accent_hex="#F59E0B")
        ok, issues = validate_ass_safe_zone(ass_text)
        self.assertTrue(ok, issues)
        self.assertIn("\\fscx110\\fscy110", ass_text)

    def test_ass_safe_zone_validator_rejects_out_of_bounds(self) -> None:
        bad_ass = (
            "PlayResX: 1080\nPlayResY: 1920\n"
            "Dialogue: 0,0:00:00.00,0:00:01.00,Kinetic,,0,0,0,,{\\an5\\pos(480,1600)}Too low\n"
        )
        ok, issues = validate_ass_safe_zone(bad_ass)
        self.assertFalse(ok)
        self.assertTrue(any("safe Y" in i for i in issues))

    def test_batch2_pronunciation_rules_and_sfx(self) -> None:
        spoken = normalize_for_speech("M35 HSS TiN CAT III HRC 12.6V 5° RPM")
        for expected in ("M-thirty-five", "H-S-S", "titanium nitride", "Cat three", "H-R-C", "12 point 6 volts", "5-degree", "R-P-M"):
            self.assertIn(expected, spoken)
        click = generate_transition_sfx(0.13, style="click")
        whoosh = generate_transition_sfx(0.16, style="whoosh")
        self.assertGreater(click.size, 1000)
        self.assertGreater(whoosh.size, 1000)
        self.assertLessEqual(float(np.max(np.abs(click))), 1.0)
        self.assertLessEqual(float(np.max(np.abs(whoosh))), 1.0)

    def test_transcript_similarity_scoring(self) -> None:
        self.assertGreater(
            compute_transcript_similarity(
                "A healthy resting battery reads around 12 point 6 volts",
                "A healthy resting battery reads around 12 point 6 volts.",
            ),
            0.95,
        )
        self.assertLess(
            compute_transcript_similarity("cobalt drill bits", "unrelated banana recipe"),
            0.2,
        )

    def test_all_batch2_themes_and_diagrams_render_inside_safe_zone(self) -> None:
        self.assertEqual(len(WEEK1_BATCH2_PLANS), 3)
        used_themes = set()
        for plan in WEEK1_BATCH2_PLANS:
            self.assertIn(plan.theme_key, THEMES)
            used_themes.add(plan.theme_key)
            all_boxes = []
            for idx, beat in enumerate(plan.spec.beats):
                img, boxes = render_v3_beat_scene(
                    beat, idx, len(plan.spec.beats), plan.theme_key, diagram_kind=plan.beat_diagrams[idx]
                )
                self.assertEqual(img.size, (1080, 1920))
                for b in boxes:
                    self.assertTrue(
                        b.is_within_safe_zone(),
                        f"{plan.spec.slug} beat {idx} box {b} out of safe zone "
                        f"[{SAFE_X_MIN},{SAFE_X_MAX}]x[{SAFE_Y_MIN},{SAFE_Y_MAX}]",
                    )
                all_boxes.extend(boxes)

            report = validate_short_package(
                spec=plan.spec,
                video_path="/tmp/mock_w1b2.mp4",
                ffprobe_data=VALID_PROBE,
                leading_silence_sec=0.03,
                rendered_boxes=all_boxes,
                sha256_override=FAKE_SHA256,
                loudness=GOOD_LOUDNESS,
            )
            self.assertTrue(report.passed, [(g.gate, g.notes) for g in report.gates if g.status != "PASS"])

        # Each Batch 2 Short has its own distinct visual theme
        self.assertEqual(len(used_themes), 3)

    def test_zero_topic_overlap_with_batch1_and_metadata_rules(self) -> None:
        b1_slugs = {s.slug for s in WEEK1_SHORTS}
        b1_topics = {s.topic.lower() for s in WEEK1_SHORTS}
        for plan in WEEK1_BATCH2_PLANS:
            spec = plan.spec
            self.assertNotIn(spec.slug, b1_slugs)
            self.assertNotIn(spec.topic.lower(), b1_topics)
            self.assertEqual(spec.visibility, "private")
            self.assertLessEqual(len(spec.title), MAX_TITLE_LENGTH)
            self.assertIn(AFFILIATE_DISCLOSURE, spec.description)
            self.assertIn(AFFILIATE_DISCLOSURE, spec.pinned_comment)
            self.assertFalse(spec.beats[-1].narration.strip().endswith(("...", "because", "on", "risk")))
            # Verify live mp2-shed-22 URL format
            urls = [w.strip("()") for w in spec.description.split() if w.startswith("https://")]
            self.assertTrue(urls, f"No https URL in {spec.slug} description")
            for u in urls:
                self.assertRegex(u, APPROVED_AFFILIATE_URL_PATTERN)

        # Short 6 specifically carries AU 240V licensed-electrician safety disclaimer
        s06 = WEEK1_BATCH2_PLANS[2].spec
        self.assertIn("licensed electrician", s06.description.lower())
        self.assertIn("240V", s06.description)


if __name__ == "__main__":
    unittest.main()
