"""Command line entry point.

    python main.py scrape [--pages N]   download books into data/raw
    python main.py process [--no-db]    clean them and store them in MySQL
    python main.py all                  both steps
"""

import argparse

from marketlens import pipeline
from marketlens.config import load_settings
from marketlens.logger import setup_logging


def main() -> int:
    arguments = argparse.ArgumentParser(description="MarketLens AI")
    arguments.add_argument("command", choices=["scrape", "process", "all"])
    arguments.add_argument("--pages", type=int, help="limit listing pages")
    arguments.add_argument("--no-db", action="store_true", help="skip MySQL")
    options = arguments.parse_args()

    settings = load_settings()
    setup_logging(settings.log_level)

    ok = True
    if options.command in ("scrape", "all"):
        ok = pipeline.scrape(settings, options.pages)
    if ok and options.command in ("process", "all"):
        ok = pipeline.process(settings, not options.no_db)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
