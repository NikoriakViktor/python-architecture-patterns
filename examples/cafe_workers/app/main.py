"""Вхідний адаптер: HTTP → сценарій."""
from datetime import date

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

from app import reports, worker

app = FastAPI()


class ReportIn(BaseModel):
    day: date


@app.post("/reports", status_code=202)
def create_report(data: ReportIn, response: Response):
    report_id = reports.request_report(data.day.isoformat())    # спершу рядок у базі, commit
    worker.build_report.delay(report_id)                        # потім повідомлення в чергу
    response.headers["Location"] = f"/reports/{report_id}"
    return {"id": report_id, "status": "pending"}


@app.get("/reports/{report_id}")
def read_report(report_id: int):
    report = reports.get_report(report_id)
    if report is None:
        raise HTTPException(404, "Немає такого звіту")
    return report
