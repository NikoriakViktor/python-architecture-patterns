"""Задачі для дослідів: ті самі налаштування, що в app.worker, плюс зміни зі змінної LAB."""
import json
import os
import signal
import socket
import time

from fastapi import BackgroundTasks, FastAPI

from app.reports import connect
from app.worker import app

app.conf.update(worker_redirect_stdouts=False, **json.loads(os.environ.get("LAB", "{}")))
SCHEMA = """
CREATE TABLE IF NOT EXISTS bonus_naive (order_ref text NOT NULL, amount integer NOT NULL);
CREATE TABLE IF NOT EXISTS bonus_once (order_ref text PRIMARY KEY, amount integer NOT NULL);
"""


def log(text):
    print(time.strftime("%H:%M:%S"), socket.gethostname(), text, flush=True)


def add_bonus(order_ref, seconds, sql):
    log(f"start {order_ref}")
    time.sleep(seconds)
    with connect() as db:
        added = db.execute(sql, (order_ref,)).rowcount
    log(f"done  {order_ref}, rows added: {added}")


@app.task(default_retry_delay=2)
def naive(order_ref, seconds):
    add_bonus(order_ref, seconds, "INSERT INTO bonus_naive VALUES (%s, 50)")


@app.task(default_retry_delay=2)
def once(order_ref, seconds):
    add_bonus(order_ref, seconds, "INSERT INTO bonus_once VALUES (%s, 50) ON CONFLICT DO NOTHING")


@app.task(default_retry_delay=2)
def poison():
    log("start poison")
    os.kill(os.getpid(), signal.SIGKILL)        # так само діє нестача пам'яті


api = FastAPI()


@api.post("/bonus/{order_ref}", status_code=202)
def bonus(order_ref: str, tasks: BackgroundTasks):
    tasks.add_task(naive.run, order_ref, 15)
