"""Airflow DAG to transform Spotify raw data."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from app.config.logging_config import configure_logging
from app.config.settings import get_settings
from app.extract.spotify_extractor import SpotifyExtractor
from app.transform.pipeline import build_curated_payload


def _transform_spotify_data() -> str:
    configure_logging()
    settings = get_settings()
    extractor = SpotifyExtractor(settings=settings)
    raw_payload = extractor.load_latest_raw_payload()
    curated_payload = build_curated_payload(raw_payload)
    processed_path = extractor.save_processed_payload(curated_payload)
    return str(processed_path)


with DAG(
    dag_id="transform_spotify_data",
    start_date=datetime(2025, 1, 1),
    schedule_interval="30 2 * * *",
    catchup=False,
    default_args={
        "owner": "data_engineering",
        "depends_on_past": False,
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["spotify", "transform", "etl"],
) as dag:
    transform_task = PythonOperator(
        task_id="transform_spotify_data",
        python_callable=_transform_spotify_data,
    )
