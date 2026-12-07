"""Tests for subject-aware cover briefs and dedicated artwork."""
import unittest

from src.cover_visual_brief import build_visual_brief, render_subject_scene
from src.featured_image import build_html, _visual_concept

class TestCoverVisualBrief(unittest.TestCase):
    def test_known_everyday_topics_resolve_to_distinct_subjects(self):
        cases = (
            ("What Happens Inside a Washing Machine During a Cycle", "washing_machine"),
            ("How a Refrigerator Keeps Food Cold", "refrigerator"),
            ("How an Elevator Knows Which Floor to Stop At", "elevator"),
        )
        for title, expected in cases:
            with self.subTest(title=title):
                self.assertEqual(build_visual_brief(title)["visual_subject"], expected)
                self.assertEqual(_visual_concept(title, "everyday_things"), expected)

    def test_all_six_sample_subjects_have_dedicated_non_generic_artwork(self):
        subjects = ("washing_machine", "refrigerator", "elevator", "water_cycle", "moon_phases", "pollination")
        scenes = [render_subject_scene(subject, "#8fb6d9", "#e2b86b") for subject in subjects]
        self.assertTrue(all(scenes))
        self.assertEqual(len(set(scenes)), len(subjects))
        for scene in scenes:
            self.assertNotIn('r="190" fill="#24496a"', scene)

    def test_cover_html_uses_subject_artwork_instead_of_circle_fallback(self):
        titles = (
            "What Happens Inside a Washing Machine During a Cycle",
            "How a Refrigerator Keeps Food Cold",
            "How an Elevator Knows Which Floor to Stop At",
        )
        pages = [build_html(title, "How Everyday Things Work", title.lower().replace(" ", "-")) for title in titles]
        self.assertEqual(len(set(pages)), 3)
        self.assertIn('width="380" height="500"', pages[0])
        self.assertIn('width="380" height="505"', pages[1])
        self.assertIn('width="410" height="520"', pages[2])
        for page in pages:
            self.assertNotIn('r="190" fill="#24496a"', page)

    def test_caller_can_supply_a_visual_subject_and_description(self):
        brief = build_visual_brief("A different title", supplied={
            "visual_subject": "elevator",
            "visual_description": "A glass elevator rising through a tower",
        })
        self.assertEqual(brief["visual_subject"], "elevator")
        self.assertEqual(brief["visual_description"], "A glass elevator rising through a tower")
        self.assertIn("generic circular motifs", brief["avoid"])

if __name__ == "__main__":
    unittest.main()
