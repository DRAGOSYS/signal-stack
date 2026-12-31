import time
from ddgs import DDGS
from sqlmodel import Session, select
from crawler import engine, allowed
from sources import Source

with Session(engine) as session:
    rows = session.exec(select(Source).where(Source.competitor != None)).all()
    for name, company in {(s.competitor, s.company) for s in rows}:
        try:
            for r in DDGS().news(f"{name} news", max_results=4):
                url = r["url"]
                if session.exec(select(Source).where(Source.url == url)).first():
                    continue
                if not allowed(url):
                    continue
                print(f"\n{name}: {r['title']}\n{url}")
                if input("Add? (y/n): ").strip().lower() == "y":
                    session.add(Source(company=company, category="competitor", url=url,
                                       title=r["title"], competitor=name, approved=True,
                                       reason=f"News on competitor {name}"))
                    session.commit()
        except Exception as e:
            print("Search failed:", name, e)
        time.sleep(2)