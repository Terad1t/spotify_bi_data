"""Command line entrypoint for the Spotify data pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

from app.config.logging_config import configure_logging
from app.config.settings import Settings, get_settings
from app.database.loaders import bootstrap_database
from app.extract.spotify_extractor import SpotifyExtractor
from app.load.loader import DataWarehouseLoader
from app.transform.pipeline import build_curated_payload


def build_parser() -> argparse.ArgumentParser:
    """Build the command line parser."""
    parser = argparse.ArgumentParser(description="Spotify data engineering pipeline")
    parser.add_argument(
        "command",
        choices=("extract", "transform", "load", "run-all"),
        nargs="?",
        default="run-all",
        help="Pipeline stage to execute.",
    )
    return parser


def run_extract(settings: Settings) -> Path:
    """Extract Spotify data and persist raw files."""
    extractor = SpotifyExtractor(settings=settings)
    return extractor.extract_to_raw()


def run_transform(settings: Settings) -> Path:
    """Transform raw files into curated datasets."""
    extractor = SpotifyExtractor(settings=settings)
    raw_payload = extractor.load_latest_raw_payload()
    curated_payload = build_curated_payload(raw_payload)
    return extractor.save_processed_payload(curated_payload)


def run_load(settings: Settings) -> None:
    """Load transformed data into PostgreSQL."""
    bootstrap_database(settings)
    loader = DataWarehouseLoader(settings=settings)
    loader.load_from_processed()


def main() -> None:
    """Execute the selected pipeline stage."""
    configure_logging()
    settings = get_settings()
    args = build_parser().parse_args()

    if args.command == "extract":
        run_extract(settings)
    elif args.command == "transform":
        run_transform(settings)
    elif args.command == "load":
        run_load(settings)
    else:
        run_extract(settings)
        run_transform(settings)
        run_load(settings)


if __name__ == "__main__":
    main()
