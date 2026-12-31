import os, subprocess, sys
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Session
from crawler import engine
from config import COMPANY

class RunLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    company: str
    job: str
    status: str
    detail: str
    ran_at: datetime

STEPS = [["-c", "import monitor; monitor.monitor()"], ["analyze.py"], ["brief.py"]]

def run(job="weekly", steps=STEPS):
    SQLModel.metadata.create_all(engine)
    status, detail = "success", ""
    for step in steps:
        result = subprocess.run(
            [sys.executable, *step], capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        print(result.stdout)
        if result.returncode != 0:
            status, detail = "failed", f"{step[-1]}: {result.stderr[-500:]}"
            break
    with Session(engine) as session:
        session.add(RunLog(company=COMPANY, job=job, status=status, detail=detail,
                           ran_at=datetime.now(timezone.utc)))
        session.commit()
    print(job, status, detail)

if __name__ == "__main__":
    run()