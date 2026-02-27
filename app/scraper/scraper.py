# app/scraper/scraper.py
import httpx
from bs4 import BeautifulSoup
from pathlib import Path
import json
from datetime import datetime

BASE_URL = "https://egazette.gld.gov.hk"
LIST_URL = f"{BASE_URL}/zh/list"

# Simple data model for a gazette notice
class Notice:
    def __init__(self, title: str, url: str, date: str, category: str):
        self.title = title
        self.url = url
        self.date = date  # ISO format string
        self.category = category

    def to_dict(self):
        return {
            "title": self.title,
            "url": self.url,
            "date": self.date,
            "category": self.category,
        }

def fetch_page(url: str) -> str:
    """Fetch a page synchronously and return its HTML text."""
    resp = httpx.get(url, timeout=30)
    resp.raise_for_status()
    return resp.text

def parse_notices(html: str) -> list[Notice]:
    """Parse the list page and return Notice objects.
    The actual HTML structure of e‑gazette may change; this function uses
    generic selectors that work for the current layout (as observed in
    the fetched source). It looks for <a> tags inside elements that contain
    a date span.
    """
    soup = BeautifulSoup(html, "html.parser")
    notices: list[Notice] = []
    # The list items are usually inside a <ul> or <div> with class "list".
    # We'll search for all anchor tags that have an href and a sibling
    # element containing a date (e.g., <span class="date">).</span>
    for a in soup.find_all("a", href=True):
        # Skip navigation links that are not notices
        if not a.text.strip():
            continue
        # Try to find a date element close to this anchor
        parent = a.parent
        date_text = None
        # Look for a <span> or <div> with a date pattern inside the same parent
        if parent:
            date_el = parent.find(lambda tag: tag.name in ["span", "div"] and tag.text.strip())
            if date_el:
                date_text = date_el.text.strip()
        # If we could not find a date, skip – likely not a notice entry
        if not date_text:
            continue
        # Normalize date – assume format like "2026/02/27" or "27/02/2026"
        try:
            # Try ISO first
            dt = datetime.strptime(date_text, "%Y/%m/%d")
        except ValueError:
            try:
                dt = datetime.strptime(date_text, "%d/%m/%Y")
            except ValueError:
                # Give up on this entry
                continue
        # Determine category from surrounding headings if possible
        # Look up the closest previous heading (h2/h3) text
        category = "unknown"
        heading = a.find_previous(lambda tag: tag.name in ["h2", "h3", "h4"])
        if heading and heading.text.strip():
            category = heading.text.strip()
        notice = Notice(
            title=a.text.strip(),
            url=BASE_URL + a["href"] if a["href"].startswith("/") else a["href"],
            date=dt.isoformat(),
            category=category,
        )
        notices.append(notice)
    return notices

def load_existing(path: Path) -> dict:
    if path.is_file():
        try:
            return json.loads(path.read_text())
        except Exception:
            return {}
    return {}

def save_notices(notices: list[Notice], path: Path):
    # Save as list of dicts (JSON) for later RSS generation
    data = [n.to_dict() for n in notices]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

def run():
    html = fetch_page(LIST_URL)
    notices = parse_notices(html)
    data_dir = Path(__file__).parents[2] / "data" / "raw"
    data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "notices.json"
    save_notices(notices, out_path)
    print(f"Fetched {len(notices)} notices, saved to {out_path}")

if __name__ == "__main__":
    run()
