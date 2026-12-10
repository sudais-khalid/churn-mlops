"""Reference only: the same training pipeline written as an Apache Airflow DAG.

Airflow does not run natively on Windows, so this file is not executed in the
workshop. On Linux or in Docker, place it in Airflow's dags/ folder.
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/airflow/churn-mlops"

with DAG(
    dag_id="churn_training_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",        # every night at 02:00
    catchup=False,
    tags=["mlops", "churn"],
) as dag:
    validate = BashOperator(
        task_id="validate",
        bash_command=f"cd {PROJECT} && python -m src.validate data/raw/churn.csv")
    prepare = BashOperator(task_id="prepare",
                           bash_command=f"cd {PROJECT} && python -m src.prepare")
    train = BashOperator(task_id="train",
                         bash_command=f"cd {PROJECT} && python -m src.train")
    gate = BashOperator(task_id="quality_gate",
                        bash_command=f"cd {PROJECT} && python -m src.check_metrics")

    # The arrows define the DAG: the order the tasks run in
    validate >> prepare >> train >> gate
