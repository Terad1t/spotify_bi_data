FROM apache/airflow:2.9.3-python3.12

COPY airflow/requirements.txt /tmp/airflow-requirements.txt

RUN pip install --no-cache-dir -r /tmp/airflow-requirements.txt

USER airflow
