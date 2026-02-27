# app/rss/generator.py
"""RSS generator for the Hong Kong Gazette notices.
It reads the JSON file produced by the scraper (data/raw/notices.json) and
creates one RSS XML file per notice category under data/rss/.
"""
import json
from pathlib import Path
from typing import List, Dict
from feedgen.feed import FeedGenerator
from datetime import datetime

# Paths (relative to repository root)
RAW_JSON = Path(__file__).parents[2] / "data" / "raw" / "notices.json"
RSS_OUTPUT_DIR = Path(__file__).parents[2] / "data" / "rss"


def load_notices() -> List[Dict]:
    """Load the scraper JSON output.
    Returns an empty list if the file does not exist.
    """
    if not RAW_JSON.is_file():
        return []
    return json.loads(RAW_JSON.read_text(encoding="utf-8"))


def group_by_category(notices: List[Dict]) -> Dict[str, List[Dict]]:
    """Group notices by their ``category`` field.
    Unknown categories are grouped under ``"unknown"``.
    """
    groups: Dict[str, List[Dict]] = {}
    for n in notices:
        cat = n.get("category", "unknown")
        groups.setdefault(cat, []).append(n)
    return groups


def build_feed(category: str, items: List[Dict]) -> str:
    """Build an RSS 2.0 XML string for a given category.
    Items are sorted by ``date`` descending.
    """
    fg = FeedGenerator()
    fg.title(f"香港特別行政區政府憲報 – {category}")
    fg.link(href="https://egazette.gld.gov.hk/zh/", rel="alternate")
    fg.description(f"Latest gazette notices for category: {category}")
    fg.language("zh-HK")
    fg.lastBuildDate(datetime.utcnow())

    for it in sorted(items, key=lambda x: x["date"], reverse=True):
        fe = fg.add_entry()
        fe.id(it["url"])
        fe.title(it["title"])
        fe.link(href=it["url"])
        fe.pubDate(datetime.fromisoformat(it["date"]))
        fe.description(f"Category: {it.get('category', 'unknown')}")
    return fg.rss_str(pretty=True).decode("utf-8")


def generate_all() -> None:
    """Generate RSS XML files for every category present in the JSON data.
    The files are written to ``data/rss/<category>.xml`` (spaces are replaced
    with underscores to keep the filename safe).
    """
    notices = load_notices()
    if not notices:
        print("No notices found – skipping RSS generation.")
        return

    RSS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    groups = group_by_category(notices)

    for category, items in groups.items():
        xml = build_feed(category, items)
        safe_name = category.replace(" ", "_")
        out_path = RSS_OUTPUT_DIR / f"{safe_name}.xml"
        out_path.write_text(xml, encoding="utf-8")
        print(f"Generated RSS for [{category}] → {out_path}")


if __name__ == "__main__":
    generate_all()
