from datetime import datetime, timedelta, timezone
from sqlmodel import Session, select
from crawler import engine
from sources import Source
from monitor import CheckLog
from analyze import Signal
from config import COMPANY, DATA

now = datetime.now(timezone.utc)
cutoff = now.replace(tzinfo=None) - timedelta(days=30)
lines = [f"# Source health: {COMPANY}, {now:%d %b %Y}"]

with Session(engine) as session:
    sources = session.exec(select(Source).where(Source.company == COMPANY)).all()
    seen = set()
    for s in sources:
        key = s.url.lower().split("#")[0].rstrip("/")
        logs = session.exec(select(CheckLog).where(CheckLog.url == s.url)
                            .order_by(CheckLog.checked_at.desc())).all()
        signal = session.exec(select(Signal).where(
            Signal.url == s.url, Signal.company == COMPANY)).first()
        if key in seen:
            advice = "REMOVE: duplicate"
        elif not s.approved:
            advice = "REVIEW: not approved"
        elif not logs:
            advice = "CHECK: never crawled"
        elif all(l.status == "failed" or l.status.startswith("error")
                 for l in logs[:3]):
            advice = "REPLACE: recent checks failed (blocked or dead)"
        elif not any(l.status == "new" and l.checked_at.replace(tzinfo=None) > cutoff for l in logs):
            advice = "REVIEW: no new content in 30 days"
        elif not signal:
            advice = "REVIEW: no useful signals yet"
        else:
            advice = "KEEP"
        seen.add(key)
        lines.append(f"- {advice} | {s.category} | {s.url}")

out = DATA / f"audit-{now:%Y%m%d}.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("Saved", out)