"""Regression tests for Behind the Ordinary's approved editorial taxonomy."""

import csv
import json
import unittest
from pathlib import Path

from src.autonomous_topic_discovery import EDITORIAL_SEARCHES


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CATEGORIES = [
    "How Everyday Things Work",
    "Everyday Science",
    "Nature Explained",
    "Earth and Our World",
    "Space and the Universe",
    "Technology Explained",
]


class TestEditorialTaxonomy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.taxonomy = json.loads(
            (ROOT / "config" / "editorial_taxonomy.json").read_text(encoding="utf-8")
        )
        cls.categories = [item["name"] for item in cls.taxonomy["categories"]]

    def test_exactly_six_approved_categories_are_defined(self):
        self.assertEqual(self.taxonomy["publication"], "Behind the Ordinary")
        self.assertEqual(self.taxonomy["tagline"], "There's more to the ordinary than meets the eye.")
        self.assertEqual(self.categories, EXPECTED_CATEGORIES)

    def test_each_category_has_topic_clusters_and_accuracy_guidance(self):
        guidance = self.taxonomy["category_accuracy_rules"]
        self.assertEqual(set(guidance), set(self.categories))
        for category in self.taxonomy["categories"]:
            self.assertGreaterEqual(len(category["clusters"]), 5, category["name"])
            self.assertTrue(guidance[category["name"]], category["name"])

    def test_topic_queue_has_thirty_unique_topics_evenly_covering_six_categories(self):
        with (ROOT / "data" / "topics.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 30)
        self.assertEqual({row["category"] for row in rows}, set(self.categories))
        self.assertTrue(all(row["requires_screenshot"].lower() == "false" for row in rows))
        topic_ids = [row["id"] for row in rows]
        self.assertEqual(len(topic_ids), len(set(topic_ids)), "Topic IDs must be unique.")
        for category in self.categories:
            expected_counts = [6, 6, 5, 5, 4, 4]\n        for category, expected in zip(self.categories, expected_counts):\n            self.assertEqual(sum(row["category"] == category for row in rows), expected)

    def test_autonomous_discovery_searches_all_six_categories(self):
        discovered_categories = [item[0] for item in EDITORIAL_SEARCHES]
        self.assertEqual(discovered_categories, self.categories)
        self.assertEqual(len(discovered_categories), 6)

    def test_content_type_library_matches_article_first_explainers(self):
        content_types = {item["name"] for item in self.taxonomy["content_types"]}
        self.assertIn("Everyday explainer", content_types)
        self.assertIn("How-it-works explainer", content_types)
        self.assertIn("Natural phenomenon explainer", content_types)
        self.assertIn("Illustrated guide", content_types)
        self.assertIn("Comparison", content_types)


if __name__ == "__main__":
    unittest.main()
