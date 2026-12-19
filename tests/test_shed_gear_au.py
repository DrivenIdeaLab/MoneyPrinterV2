import unittest
import numpy as np

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_LINK_PLACEHOLDER,
    AFFILIATE_TRACKING_ID,
    AFFILIATE_URLS,
    APPROVED_AFFILIATE_URL_PATTERN,
    MAX_TITLE_LENGTH,
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    BoundingBox,
    SafeZoneCanvas,
    ShortSpec,
    build_caption_cues,
    build_metadata_prompt,
    build_script_prompt,
    format_compliance_table,
    render_beat_frame,
    trim_silence,
    validate_short_package,
)
from niches.shed_gear_voice import (
    TTS_ENGINE,
    TTS_RATE,
    TTS_VOICE,
    WordTiming,
    normalize_for_speech,
    trim_dead_air,
)
from niches.shed_gear_w1_catalog import WEEK1_SHORTS


VALID_PROBE = {
    "width": 1080,
    "height": 1920,
    "video_codec": "h264",
    "audio_codec": "aac",
    "audio_sample_rate": 48000,
    "audio_channels": 2,
    "duration": 29.5,
    "size_bytes": 1_500_000,
}
GOOD_LOUDNESS = {"mean_volume_db": -17.7, "max_volume_db": -4.2, "integrated_lufs": -14.3, "true_peak_dbfs": -4.2}
FAKE_SHA256 = "a" * 64


def _boxes(spec):
    boxes = []
    for idx, beat in enumerate(spec.beats):
        words = tuple(beat.narration.split()[:5])
        _, beat_boxes = render_beat_frame(
            beat, idx, len(spec.beats), 0.5,
            caption_words=words, active_word_index=1, reveal_count=1, entrance=0.4,
        )
        boxes.extend(beat_boxes)
    return boxes


class ShedGearAuTests(unittest.TestCase):
    def test_prompts_enforce_au_niche_disclosure_and_tracking_tag(self) -> None:
        script_prompt = build_script_prompt("6-point sockets", ["Grips flat flanks"])
        self.assertIn("Shed Gear AU", script_prompt)
        self.assertIn("Australian", script_prompt)
        self.assertIn("Hey guys", script_prompt)
        meta_prompt = build_metadata_prompt("6-point sockets", "Script body")
        self.assertIn(AFFILIATE_DISCLOSURE, meta_prompt)
        self.assertIn(AFFILIATE_TRACKING_ID, meta_prompt)
        self.assertNotIn(AFFILIATE_LINK_PLACEHOLDER, meta_prompt)
        self.assertIn(str(MAX_TITLE_LENGTH), meta_prompt)

    def test_voice_config_is_australian_neural(self) -> None:
        self.assertEqual(TTS_ENGINE, "edge-tts")
        self.assertEqual(TTS_VOICE, "en-AU-WilliamNeural")
        rate = int(TTS_RATE.strip("%+"))
        self.assertTrue(6 <= rate <= 10, TTS_RATE)

    def test_pronunciation_normalisation(self) -> None:
        spoken = normalize_for_speech('1/4-inch, 3/8-inch, 1/2-inch, ISO 6789, 18V, 10mm and Nm')
        for expected in ("quarter-inch", "three-eighths-inch", "half-inch",
                         "ISO sixty-seven eighty-nine", "18-volt", "10-millimetre", "Newton-metres"):
            self.assertIn(expected, spoken)

    def test_trim_dead_air_keeps_pad_and_shifts_words(self) -> None:
        sr = 48000
        lead = np.zeros(int(sr * 0.2), dtype=np.float32)
        tone = np.full(sr, 0.4, dtype=np.float32)
        tail = np.zeros(int(sr * 0.3), dtype=np.float32)
        out = trim_dead_air(np.concatenate([lead, tone, tail]), [WordTiming("Hi", 0.2, 0.5)], sample_rate=sr)
        start_sec = 0.2 - 0.03
        self.assertAlmostEqual(len(out.samples) / sr, 1.0 + 0.03 + 0.08, delta=0.01)
        self.assertAlmostEqual(out.words[0].start, 0.2 - start_sec, delta=0.01)
        self.assertGreater(float(np.max(np.abs(out.samples[: int(sr * 0.05)]))), 0.1)

    def test_caption_cues_cover_words_in_order(self) -> None:
        words = [WordTiming(w, i * 0.4, i * 0.4 + 0.35) for i, w in enumerate(
            "Six-point sockets grip the thick flat sides of a hex head".split())]
        cues = build_caption_cues(words, 0, 0.0, 5.0)
        flat = [w for c in cues for w in c.words]
        self.assertEqual(flat, [w.text for w in words])
        self.assertTrue(all(len(c.words) <= 6 for c in cues))
        self.assertEqual(cues[0].start, 0.0)
        self.assertAlmostEqual(cues[-1].end, 5.0)
        for a, b in zip(cues, cues[1:]):
            self.assertLessEqual(a.end, b.start + 1e-6)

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
        for spec in WEEK1_SHORTS:
            self.assertLessEqual(len(spec.title), MAX_TITLE_LENGTH)
            self.assertEqual(spec.visibility, "private")
            boxes = _boxes(spec)
            self.assertGreater(len(boxes), 0)
            for box in boxes:
                self.assertTrue(
                    box.is_within_safe_zone(),
                    f"{spec.slug} box {box} outside x=[{SAFE_X_MIN},{SAFE_X_MAX}] y=[{SAFE_Y_MIN},{SAFE_Y_MAX}]",
                )

    def test_catalog_uses_live_mp2_shed_22_links(self) -> None:
        expected = {
            "shed_gear_au_w1_s01_sockets": "https://www.amazon.com.au/s?k=6+point+metric+socket+set&tag=mp2-shed-22",
            "shed_gear_au_w1_s02_torque_wrenches": "https://www.amazon.com.au/s?k=metric+torque+wrench+set&tag=mp2-shed-22",
            "shed_gear_au_w1_s03_impact_vs_drill": "https://www.amazon.com.au/s?k=18v+impact+driver+drill+combo&tag=mp2-shed-22",
        }
        self.assertEqual(AFFILIATE_TRACKING_ID, "mp2-shed-22")
        for spec in WEEK1_SHORTS:
            url = expected[spec.slug]
            self.assertEqual(AFFILIATE_URLS[spec.slug], url)
            self.assertEqual(spec.affiliate_url, url)
            self.assertTrue(APPROVED_AFFILIATE_URL_PATTERN.match(url))
            self.assertIn(url, spec.description)
            self.assertIn(url, spec.pinned_comment)
            self.assertNotIn(AFFILIATE_LINK_PLACEHOLDER, spec.description + spec.pinned_comment)
            self.assertIn(AFFILIATE_DISCLOSURE, spec.description)
            self.assertIn(AFFILIATE_DISCLOSURE, spec.pinned_comment)
            self.assertIn(spec.safety_disclaimer, spec.description)
            self.assertFalse(spec.beats[-1].narration.rstrip().endswith("because"))

    def test_week1_catalog_passes_all_compliance_gates(self) -> None:
        for spec in WEEK1_SHORTS:
            report = validate_short_package(
                spec=spec,
                video_path=f"/tmp/{spec.slug}.mp4",
                ffprobe_data=VALID_PROBE,
                leading_silence_sec=0.024,
                rendered_boxes=_boxes(spec),
                sha256_override=FAKE_SHA256,
                loudness=GOOD_LOUDNESS,
            )
            self.assertTrue(report.passed, format_compliance_table(report))
            self.assertIn("GO (READY FOR NATHAN APPROVE-FIRST REVIEW)", format_compliance_table(report))

    def test_compliance_fails_on_wrong_tag_placeholder_or_missing_disclosure(self) -> None:
        base = WEEK1_SHORTS[0]
        for bad_desc in (
            "Great sockets https://www.amazon.com.au/s?k=sockets&tag=someoneelse-22",
            f"Great sockets {AFFILIATE_LINK_PLACEHOLDER}",
            "Great sockets https://amzn.to/fake123 for $49.99",
        ):
            bad = ShortSpec(
                slug=base.slug, topic=base.topic, title=base.title,
                description=bad_desc, hashtags=base.hashtags, pinned_comment="Check link",
                beats=base.beats, visibility="private", affiliate_url=base.affiliate_url,
            )
            report = validate_short_package(
                spec=bad, video_path="/tmp/test.mp4", ffprobe_data=VALID_PROBE, sha256_override=FAKE_SHA256,
            )
            disc = next(g for g in report.gates if g.gate == "Disclosures")
            self.assertEqual(disc.status, "FAIL", bad_desc)
            self.assertFalse(report.passed)

    def test_compliance_fails_on_title_too_long_or_public_visibility(self) -> None:
        base = WEEK1_SHORTS[0]
        bad = ShortSpec(
            slug=base.slug, topic=base.topic, title="X" * 61,
            description=base.description, hashtags=base.hashtags, pinned_comment=base.pinned_comment,
            beats=base.beats, visibility="public", affiliate_url=base.affiliate_url,
        )
        report = validate_short_package(
            spec=bad, video_path="/tmp/test.mp4", ffprobe_data=VALID_PROBE, sha256_override=FAKE_SHA256,
        )
        meta = next(g for g in report.gates if g.gate == "Metadata")
        self.assertEqual(meta.status, "FAIL")
        self.assertIn("Title length", meta.notes)
        self.assertIn("private", meta.notes)

    def test_compliance_fails_on_technical_codec_safe_zone_or_clipping(self) -> None:
        base = WEEK1_SHORTS[0]
        bad_probe = dict(VALID_PROBE, audio_codec="mp3", width=720)
        report = validate_short_package(
            spec=base, video_path="/tmp/test.mp4", ffprobe_data=bad_probe,
            leading_silence_sec=0.5, rendered_boxes=[BoundingBox("overflow", 100, 100, 500, 300)],
            sha256_override=FAKE_SHA256,
            loudness=dict(GOOD_LOUDNESS, max_volume_db=0.0),
        )
        tech = next(g for g in report.gates if g.gate == "Technical")
        self.assertEqual(tech.status, "FAIL")
        self.assertIn("aac", tech.notes)
        self.assertIn("Safe-zone", tech.notes)
        self.assertIn("clipping", tech.notes)

    def test_trim_silence_removes_leading_dead_air(self) -> None:
        sr = 24000
        silence = np.zeros(sr, dtype=np.float32)
        tone = np.full(sr // 2, 0.5, dtype=np.float32)
        trimmed = trim_silence(np.concatenate([silence, tone]), sample_rate=sr, lead_pad_ms=10)
        self.assertLess(len(trimmed), len(tone) + int(sr * 0.1))
        self.assertGreater(float(np.max(np.abs(trimmed[: int(sr * 0.05)]))), 0.1)


if __name__ == "__main__":
    unittest.main()
