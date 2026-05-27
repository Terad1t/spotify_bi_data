"""Airflow DAG to load curated Spotify data into PostgreSQL."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from app.config.logging_config import configure_logging
from app.config.settings import get_settings
from app.database.loaders import bootstrap_database
from app.load.loader import DataWarehouseLoader


def _load_data_warehouse() -> None:
    configure_logging()
    settings = get_settings()
    bootstrap_database(settings)
    loader = DataWarehouseLoader(settings=settings)
    loader.load_from_processed()


with DAG(
    dag_id="load_data_warehouse",
    start_date=datetime(2025, 1, 1),
    schedule_interval="0 3 * * *",
    catchup=False,
    default_args={
        "owner": "data_engineering",
        "depends_on_past": False,
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["spotify", "load", "warehouse"],
) as dag:
    load_task = PythonOperator(
        task_id="load_data_warehouse",
        python_callable=_load_data_warehouse,
    )
