"""Вхідний адаптер: повідомлення з черги → сценарій."""
import os

from celery import Celery

from app import reports

app = Celery("cafe", broker=os.environ["REDIS_URL"])
app.conf.update(
    task_ignore_result=True,                    # стан звіту живе в PostgreSQL
    task_acks_late=True,                        # підтвердити після роботи, а не до неї
    task_retry_on_worker_lost=True,             # процес убито: повторити, але не безкінечно
    worker_prefetch_multiplier=1,               # не набирати задач наперед
    task_soft_time_limit=100,
    task_time_limit=120,
    broker_transport_options={"visibility_timeout": 600},
    worker_soft_shutdown_timeout=20,
)


@app.task(default_retry_delay=10)              # пауза між спробами; типова 180 с
def build_report(report_id: int) -> None:
    reports.build_report(report_id)
