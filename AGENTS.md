# AGENTS.md

## 1. Project Overview
This repository implements a **Hong Kong Gazette RSS Reader** using FastAPI, a web‑scraper, and an RSS generator.  The code lives under the `app/` package and a small helper script `run_all.py`.

---

## 2. Build / Lint / Test Commands

| Task | Command | Description |
|------|---------|-------------|
| **Run the API (development)** | `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` | Starts FastAPI with hot‑reload. |
| **Run the scheduler locally** | `python -m app.scheduler` | Starts the background APScheduler that periodically runs the scraper and RSS generator. |
| **One‑off scrape + generate** | `python run_all.py` | Executes the scraper then the RSS generator in sequence. |
| **Run a single test** | `pytest -q tests/test_rss.py::test_scraper_generates_json` | Runs the specific test that checks the scraper output. |
| **Run the whole test suite** | `pytest -q` | Executes all tests under `tests/`. |
| **Lint / Format** | `black . && ruff .` | Formats code with **black** and lints with **ruff** (or `flake8` if you prefer). |
| **Static type checking** | `mypy app/` | Enforces type hints throughout the code base. |

> **Note** – The CI pipeline (if added later) should run the lint, type‑check, and test commands above.

---

## 3. Code‑Style Guidelines

### 3.1 General Python Standards
* Target **Python 3.12** (or newer).  All files must contain the UTF‑8 header if non‑ASCII characters appear.
* Use **PEP 8** for indentation (4 spaces), line length **≤ 100** characters, and trailing whitespace removal.
* Prefer **single‑quoted strings** for literals unless the string contains a single quote.
* End every file with a newline.
* Keep imports grouped and sorted using **isort** order:
  1. Standard library imports
  2. Third‑party imports
  3. Local application imports
  Separate each group with a blank line.
* Do **not** use wildcard imports (`from module import *`).

### 3.2 Imports Example
```python
# stdlib
import json
import subprocess
from pathlib import Path
from typing import List, Dict

# third‑party
import httpx
from bs4 import BeautifulSoup
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.responses import FileResponse
from feedgen.feed import FeedGenerator

# local
from .scraper import scraper  # noqa: F401 – re‑export if needed
```

### 3.3 Naming Conventions
| Element | Convention |
|---------|------------|
| **Modules / packages** | `snake_case` (e.g., `app.rss`) |
| **Classes** | `PascalCase` (e.g., `Notice`) |
| **Functions / methods** | `snake_case` (e.g., `fetch_page`) |
| **Constants** | `UPPER_SNAKE_CASE` (e.g., `BASE_URL`) |
| **Variables** | `snake_case` (e.g., `rss_path`) |
| **Async functions** | suffix with `_async` only when the async nature is not obvious from the name. |

### 3.4 Type Hints
* All public functions, methods, and class `__init__` signatures **must** be fully typed.
* Use concrete types (`list[str]`, `dict[str, Any]`) instead of the bare `list`/`dict`.
* When returning `None`, annotate as `-> None`.
* For functions that may raise an exception, do **not** add `Union[Result, None]`; let the exception propagate.
* Example:
```python
def parse_notices(html: str) -> List[Notice]:
    ...
```

### 3.5 Error Handling
* Raise **HTTPException** with an appropriate status code in FastAPI routes.
* For internal utility functions, raise **ValueError**, **RuntimeError**, or custom exceptions as needed.
* Do **not** swallow exceptions silently – log them (using `logging`) and re‑raise when appropriate.
* Example:
```python
def fetch_page(url: str) -> str:
    try:
        resp = httpx.get(url, timeout=30)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        logger.error("Failed to fetch %s: %s", url, exc)
        raise RuntimeError(f"Unable to retrieve {url}") from exc
    return resp.text
```

### 3.6 Logging
* Use the standard library **logging** module.
* Configure a module‑level logger:
```python
import logging
logger = logging.getLogger(__name__)
```
* Emit logs at appropriate levels (`debug`, `info`, `warning`, `error`).

### 3.7 Documentation
* Every public module, class, and function **must** have a docstring.
* Follow the **Google style** for docstrings (or NumPy style – be consistent).
* Example:
```python
def fetch_page(url: str) -> str:
    """Fetch a page synchronously.

    Args:
        url: The absolute URL to request.

    Returns:
        The raw HTML text.

    Raises:
        RuntimeError: If the request fails.
    """
    ...
```

### 3.8 Test Guidelines
* Tests live under the `tests/` directory and use **pytest**.
* Name test files `test_*.py` and test functions `test_*`.
* Keep tests **isolated** – do not depend on external network unless explicitly marked with `@pytest.mark.integration`.
* Use fixtures for temporary directories (`tmp_path`) when writing files.
* Aim for **> 90 %** coverage on core modules (`scraper`, `generator`).

---

## 4. CI / Automation (Future)
* Add a GitHub Actions workflow that runs:
  1. `black --check .`
  2. `ruff .`
  3. `mypy app/`
  4. `pytest -q`
* Fail the build if any step returns a non‑zero exit code.

---

## 5. Cursor / Copilot Rules (none present)
* No `.cursor` or `.github/copilot‑instructions.md` files exist in this repository, so there are no custom rules to enforce.

---

## 6. Updating AGENTS.md
* When adding new modules, update the import‑style section accordingly.
* If a new testing framework or linting tool is introduced, extend the **Build / Lint / Test Commands** table.
* Keep the file under version control – any change should be reviewed like code.
