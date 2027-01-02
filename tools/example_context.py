"""Offline context for partial py examples. No production services or credentials."""
from textwrap import indent

MODEL = """
import os
from types import SimpleNamespace as Obj
from unittest.mock import patch, Mock
import anthropic
os.environ["ANTHROPIC_MODEL"] = "offline"
from anthropic.resources.messages import Messages
messages_api = Mock(spec=Messages)
patch.object(anthropic, "Anthropic", return_value=Obj(messages=messages_api)).start()
"""

REPORTS = """
import sqlite3
from types import SimpleNamespace
from celery import Celery
from datetime import date
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient
from pydantic import BaseModel

class ReportIn(BaseModel):
    day: date

class Connection(sqlite3.Connection):
    def execute(self, query, args=()):
        return super().execute(query.replace("%s", "?"), args)

def connect():
    return sqlite3.connect("reports.db", factory=Connection)

with connect() as db:
    db.executescript('''
CREATE TABLE reports (id INTEGER PRIMARY KEY, day TEXT, status TEXT DEFAULT 'pending', total INTEGER);
CREATE TABLE sales (day TEXT, amount INTEGER);
INSERT INTO sales VALUES ('2026-12-01',305), ('2026-12-02',80);
''')
"""


def prepare(name, code, prefix, items):
    if name == "agent_tools":
        return code, prefix
    if name == "llm_port":
        return code + """
messages_api.parse.return_value = Obj(stop_reason="end_turn",
    parsed_output=TicketSchema(intent="status", order_ref="A-17"))
assert classifier.classify("A-17") == Ticket(Intent.STATUS, "A-17")
messages_api.parse.return_value = Obj(stop_reason="max_tokens")
try:
    classifier.classify("A-17")
except BadModelOutput:
    pass
else:
    raise AssertionError("truncated output accepted")
""", prefix + MODEL
    if name == "agent_loop":
        return """
def scenario():
""" + indent(code, "    ") + """
call = Obj(type="tool_use", id="1", name="order_status", input={"ref": "A-17"})
ask = Obj(stop_reason="tool_use", content=[call])
done = Obj(stop_reason="end_turn", content=[Obj(type="text", text="ok")])
messages_api.create.side_effect = [ask, done]
scenario()
result = messages_api.create.call_args.kwargs["messages"][-1]["content"][0]
assert not result["is_error"] and result["content"] == order_status("A-17")
call.name = "unknown"
messages_api.create.side_effect = [ask, done]
scenario()
assert messages_api.create.call_args.kwargs["messages"][-1]["content"][0]["is_error"]
messages_api.create.side_effect = [ask] * 5
try:
    scenario()
except StepLimit:
    assert messages_api.create.call_count == 9
else:
    raise AssertionError("missing step limit")
""", prefix + MODEL
    if name == "cloud_failures":
        return code + """
from fastapi.testclient import TestClient
client = TestClient(app)
for endpoint in ("/live", "/ready"):
    assert client.get(endpoint).json() == {"status": "ok"}
""", """
from typing import Annotated
from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
app = FastAPI()
def get_session():
    with Session(create_engine("sqlite://")) as session:
        yield session
"""
    if name == "worker_failures":
        return code + """
assert app.conf.task_time_limit == 120
assert app.conf.broker_transport_options["visibility_timeout"] == 600
""", 'from celery import Celery\napp = Celery("test", broker="memory://")'
    if name == "data_layers":
        return code + """
app.conf.update(broker_url="memory://", task_always_eager=True, task_eager_propagates=True)
(lake / "mart/2026-12-01.jsonl").unlink()
refresh("2026-12-01")
assert revenue("2026-12-01") == before
""", prefix
    if name == "monolith_workers":
        reports, route, task = [s for kind, s in items if kind == "py"]
        task_setup = REPORTS + reports + """
reports = SimpleNamespace(request_report=request_report, build_report=build_report)
app = Celery("test", broker="memory://")
app.conf.update(task_always_eager=True, task_eager_propagates=True)
"""
        setup = task_setup + task + """
worker = SimpleNamespace(build_report=build_report)
app = FastAPI()
""" + route
        if code == reports:
            return reports + '\nassert request_report("2026-12-01") == 1', REPORTS
        if code == task:
            return task + '\nbuild_report(request_report("2026-12-01"))\n' + TOTAL, task_setup
        return """
response = TestClient(app).post("/reports", json={"day": "2026-12-01"})
assert response.status_code == 202 and response.headers["location"] == "/reports/1"
""" + TOTAL, setup
    return code, ""


TOTAL = """
with connect() as db:
    assert db.execute("SELECT status, total FROM reports").fetchone() == ("done", 305)
"""
