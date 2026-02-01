"""
Build and save schemes_metadata.json only (no sklearn).
Run: python -m model_training.build_metadata_only
Use this if full training segfaults; the Flask app will use metadata for fallback.
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model_training.load_dataset import load_all_schemes
from model_training.build_metadata import build_schemes_metadata

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model_output")
METADATA_PATH = os.path.join(OUTPUT_DIR, "schemes_metadata.json")


def main():
    max_schemes = os.environ.get("MAX_SCHEMES")
    max_schemes = int(max_schemes) if max_schemes else None
    print("Loading dataset...")
    schemes = load_all_schemes(max_schemes=max_schemes)
    print(f"Loaded {len(schemes)} schemes.")
    print("Building eligibility metadata...")
    schemes = build_schemes_metadata(schemes)
    for s in schemes:
        s["eligibility"]["state_slug"] = s["state_slug"]
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    meta_export = [{"id": s["id"], "state": s["state"], "state_slug": s["state_slug"], "name": s["name"], "text": s["text"], "eligibility": s["eligibility"], "link": s.get("link")} for s in schemes]
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(meta_export, f, ensure_ascii=False, indent=2)
    print(f"Saved {METADATA_PATH} with {len(meta_export)} schemes.")


if __name__ == "__main__":
    main()
