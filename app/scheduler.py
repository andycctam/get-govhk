# app/scheduler.py
"""Background scheduler that periodically runs the scraper and RSS generator.
It uses APScheduler's BackgroundScheduler so the FastAPI server can run in the
same process while the jobs execute in the background.
"""
import logging
import subprocess
import sys
from apscheduler.schedulers.background import BackgroundScheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Commands to run – use the same interpreter that launched the process
SCRAPER_CMD = f"{sys.executable} -m app.scraper.scraper"
GENERATOR_CMD = f"{sys.executable} -m app.rss.generator"


def _run_job(command: str) -> None:
    """Execute a module command via subprocess and log the outcome."""
    logger.info("Running job: %s", command)
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error("Job failed (%s)\n%s", command, result.stderr)
    else:
        logger.info("Job succeeded (%s)\n%s", command, result.stdout)


def start_scheduler() -> None:
    """Start a BackgroundScheduler that runs the scraper and generator every 10 min.
    The generator is scheduled to run shortly after the scraper finishes.
    """
    scheduler = BackgroundScheduler()
    # Scraper every 10 minutes
    scheduler.add_job(lambda: _run_job(SCRAPER_CMD), "interval", minutes=10, id="scrape")
    # Generator every 10 minutes – runs independently (it will just read the latest JSON)
    scheduler.add_job(lambda: _run_job(GENERATOR_CMD), "interval", minutes=10, id="generate", next_run_time=None)
    scheduler.start()
    logger.info("Scheduler started – scraper & generator will run every 10 minutes")


if __name__ == "__main__":
    start_scheduler()
    # Keep the main thread alive so the scheduler can continue running
    try:
        import time
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        pass
