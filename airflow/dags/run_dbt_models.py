"""Airflow DAG to run dbt models and tests."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.sensors.external_task import ExternalTaskSensor

DBT_PROJECT_DIR = "/opt/dbt"
DBT_PROFILES_DIR = "/opt/dbt"


with DAG(
    dag_id="run_dbt_models",
    start_date=datetime(2025, 1, 1),
    schedule_interval="30 3 * * *",
    catchup=False,
    default_args={
        "owner": "analytics_engineering",
        "depends_on_past": False,
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["spotify", "dbt", "analytics"],
) as dag:
    wait_for_load = ExternalTaskSensor(
        task_id="wait_for_load_data_warehouse",
        external_dag_id="load_data_warehouse",
        external_task_id="load_data_warehouse",
        execution_delta=timedelta(minutes=30),
        mode="reschedule",
        poke_interval=60,
        timeout=60 * 60,
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt run --profiles-dir {DBT_PROFILES_DIR}",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt test --profiles-dir {DBT_PROFILES_DIR}",
    )

    dbt_docs = BashOperator(
        task_id="dbt_docs_generate",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt docs generate --profiles-dir {DBT_PROFILES_DIR}",
    )

    wait_for_load >> dbt_run >> dbt_test >> dbt_docs
