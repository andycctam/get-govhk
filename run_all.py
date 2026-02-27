# run_all.py
"""Convenient script to run scraper then RSS generator.
Usage:
    python run_all.py
"""
import subprocess
import sys

def run_module(module: str) -> None:
    """Execute a module as a script using the current Python interpreter."""
    result = subprocess.run([sys.executable, "-m", module], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[ERROR] Module {module} failed:\n{result.stderr}")
        sys.exit(result.returncode)
    else:
        print(f"[OK] {module}\n{result.stdout}")

if __name__ == "__main__":
    run_module("app.scraper.scraper")
    run_module("app.rss.generator")
