import time
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Session, select
from crawler import crawl, save, engine
from sources import Source
from config import COMPANY, URL, DATA

class CheckLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    url: str
    status: str
    checked_at: datetime

def review():
    with Session(engine) as session:
        for s in session.exec(select(Source).where(Source.approved == False,Source.company == COMPANY)).all():
            print(f"\n{s.category} | {s.url}\n{s.reason}")
            if input("Approve? (y/n): ").strip().lower() == "y":
                s.approved = True
                session.add(s)
                session.commit()

def monitor():
    with Session(engine) as session:
        sources = session.exec(select(Source).where(Source.approved == True,Source.company == COMPANY)).all()
        for s in sources:
            try:
                text, title = crawl(s.url)
                if text:
                    new = save(url=s.url, title=title, text=text)
                    status = "new" if new else "unchanged"
                else:
                    status = "failed"
            except Exception as e:
                status = f"error: {e}"[:200]
            print(status, s.url)
            session.add(CheckLog(url=s.url, status=status,
                                 checked_at=datetime.now(timezone.utc)))
            session.commit()
            time.sleep(2)

if __name__ == "__main__":
    SQLModel.metadata.create_all(engine)
    review()
    monitor()