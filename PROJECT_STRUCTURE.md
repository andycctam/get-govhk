# Directory structure
# get-govhk/
# ├─ app/
# │   ├─ __init__.py
# │   ├─ main.py          # FastAPI entry point
# │   ├─ api.py           # API routers
# │   ├─ scraper/
# │   │   ├─ __init__.py
# │   │   └─ scraper.py   # Scrape gazette notices
# │   ├─ rss/
# │   │   └─ generator.py # Generate RSS feeds
# │   └─ scheduler.py     # Periodic job runner
# ├─ data/
# │   └─ rss/             # Generated RSS XML files
# ├─ requirements.txt
# ├─ Dockerfile
# └─ README.md
