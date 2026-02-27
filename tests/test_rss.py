# tests/test_rss.py
"""Simple integration tests for the Gazette RSS reader.
These tests verify that the scraper produces JSON data and that the RSS generator creates XML files.
"""
import json
import subprocess
import sys
from pathlib import Path

# Paths relative to repository root
RAW_JSON = Path(__file__).parents[1] / "data" / "raw" / "notices.json"
RSS_DIR = Path(__file__).parents[1] / "data" / "rss"


def test_scraper_generates_json():
    """Run the scraper and ensure a non‑empty JSON file is created."""
    subprocess.check_call([sys.executable, "-m", "app.scraper.scraper"])
    assert RAW_JSON.is_file(), "scraper should create notices.json"
    data = json.loads(RAW_JSON.read_text(encoding="utf-8"))
    assert isinstance(data, list) and len(data) > 0, "JSON should contain at least one notice"


def test_rss_generator_creates_files():
    """Run the RSS generator and ensure at least one .xml file appears."""
    subprocess.check_call([sys.executable, "-m", "app.rss.generator"])
    xml_files = list(RSS_DIR.glob("*.xml"))
    assert xml_files, "RSS generator should create at least one XML file"
