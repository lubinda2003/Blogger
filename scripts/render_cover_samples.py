"""Render six cover samples locally without running the article or Blogger pipeline."""
from __future__ import annotations
import argparse
from pathlib import Path
from src.featured_image import FeaturedImageGenerator

SAMPLES = (
    ("What Happens Inside a Washing Machine During a Cycle", "How Everyday Things Work", "washing-machine"),
    ("How a Refrigerator Keeps Food Cold", "How Everyday Things Work", "refrigerator"),
    ("How an Elevator Knows Which Floor to Stop At", "How Everyday Things Work", "elevator"),
    ("How the Water Cycle Moves Water Around Earth", "Earth and Our World", "water-cycle"),
    ("What Causes the Phases of the Moon", "Space and the Universe", "moon-phases"),
    ("How Pollination Helps Plants Reproduce", "Nature Explained", "pollination"),
)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="output/cover-samples")
    args = parser.parse_args()
    output = Path(args.output_dir)
    generator = FeaturedImageGenerator(str(output.parent))
    generator.output_dir = output
    output.mkdir(parents=True, exist_ok=True)
    failures = 0
    for title, kicker, slug in SAMPLES:
        image = generator.generate(title, kicker, slug)
        if image.success:
            print(f"OK {image.file_path}")
        else:
            failures += 1
            print(f"FAILED {slug}: {image.error_message}")
    print(f"Rendered {len(SAMPLES) - failures}/{len(SAMPLES)} sample covers in {output}")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
