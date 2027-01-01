import json, sys
from sqlmodel import Session, select
from crawler import engine
from sources import Source, ask
from config import COMPANY, DATA

PROMPT = """A company's business context changed. For each current source decide
keep or remove, and suggest new search queries for gaps. Return JSON:
{"decisions":[{"id":int,"decision":"keep|remove","reason":str}],
 "new_queries":[str], "summary": str}"""

change = sys.argv[1]
with Session(engine) as session:
    sources = session.exec(select(Source).where(
        Source.company == COMPANY, Source.approved == True)).all()
    result = ask(PROMPT, {"change": change, "sources": [
        {"id": s.id, "url": s.url, "reason": s.reason[:80]} for s in sources]}, 3500)

    lines = [f"# Context change: {COMPANY}", change, "", result["summary"]]
    by_id = {s.id: s for s in sources}
    for d in result["decisions"]:
        s = by_id.get(d["id"])
        if not s:
            continue
        lines.append(f"- {d['decision'].upper()}: {s.url} ({d['reason']})")
        if d["decision"] == "remove":
            s.approved = False
            session.add(s)
    session.commit()

lines.append("\n## Suggested searches for new sources")
lines += [f"- {q}" for q in result["new_queries"]]
(DATA / "context_change.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))