"""Tests for subject-aware offline editorial visual rendering."""
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from src.editorial_visuals import render_editorial_visual


class TestEditorialVisuals(unittest.TestCase):
    def render(self, prompt, heading):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = render_editorial_visual(
            {"prompt": prompt, "section_heading": heading, "alt_text": prompt,
             "caption": "A simplified explanatory view"},
            Path(tmp.name) / "visual.svg",
        )
        svg = path.read_text(encoding="utf-8")
        ET.fromstring(svg)
        self.assertIn("BEHIND THE ORDINARY", svg)
        self.assertIn('viewBox="0 0 1200 675"', svg)
        self.assertNotIn("https://", svg)
        return svg

    def test_refrigerator_brief_gets_labelled_refrigeration_cycle(self):
        svg = self.render(
            "Cutaway diagram of refrigerator showing compressor, condenser and evaporator",
            "How the refrigeration cycle works",
        )
        for label in ("EVAPORATOR", "COMPRESSOR", "CONDENSER", "EXPANSION"):
            self.assertIn(label, svg)

    def test_water_cycle_brief_gets_water_cycle_stages(self):
        svg = self.render("Water cycle with evaporation condensation precipitation", "The water cycle")
        for label in ("Evaporation", "Condensation", "Precipitation"):
            self.assertIn(label, svg)

    def test_moon_phase_brief_gets_eight_phase_sequence(self):
        svg = self.render("Diagram showing the phases of the Moon", "Why the Moon changes shape")
        for label in ("New", "First quarter", "Full", "Last quarter"):
            self.assertIn(label, svg)

    def test_pollination_brief_gets_transfer_visual(self):
        svg = self.render("Illustration of pollination and pollen moving between flowers", "How pollination works")
        self.assertIn("Pollen is transferred", svg)
        self.assertIn("Pollen source", svg)

    def test_unknown_subject_uses_honest_generic_visual_not_fake_specific_labels(self):
        svg = self.render("An unfamiliar subject with no recognised recipe", "A closer look")
        self.assertIn("START", svg)
        self.assertIn("RESULT", svg)
        self.assertNotIn("COMPRESSOR", svg)


if __name__ == "__main__":
    unittest.main()
