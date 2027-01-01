import json
from datetime import datetime
from pathlib import Path
from sqlmodel import Session, select
from crawler import engine
from sources import ask
from analyze import Signal
from config import COMPANY, DATA

PROMPT = """Write a founder's Monday brief from these signals and the interview only.
Do not add facts. Every item must list the signal ids it rests on. Use an empty list
for a section with nothing meaningful. Keep "text" to one or two sentences.
executive_summary has at most 5 items; aim for 3 opportunities if evidence allows.
Never state effects on the company's market share, revenue or demand unless a signal
says so. Write possible effects with "may". One development per item.
The "internal" section uses only signals whose category is internal.
Return JSON:
{"executive_summary":[{"text":str,"ids":[int]}], "customer":[same], "competitor":[same],
 "market":[same], "internal":[same],
 "opportunities":[{"text":str,"impact":str,"next_step":str,"priority":str,"ids":[int]}],
 "risks":[{"text":str,"impact":str,"urgency":str,"ids":[int]}],
 "actions":[{"text":str,"reason":str,"owner":str,"priority":str,"ids":[int]}],
 "watch":[same as executive_summary]}"""

SECTIONS = [("executive_summary", "Executive Summary"), ("customer", "Customer Signals"),
            ("competitor", "Competitor Intelligence"), ("market", "Market Intelligence"),
            ("internal", "Internal Business Intelligence"),
            ("opportunities", "Opportunities"), ("risks", "Risks and Threats"),
            ("actions", "Recommended Actions This Week"), ("watch", "What to Watch")]

interview = json.loads((DATA / "interview.json").read_text(encoding="utf-8"))
company = COMPANY

with Session(engine) as session:
    everything = session.exec(select(Signal).where(Signal.company == company)
                              .order_by(Signal.score.desc())).all()
    signals = ([s for s in everything if s.category != "internal"][:15]
               + [s for s in everything if s.category == "internal"][:5])

data = [{"id": s.id, "category": s.category, "kind": s.kind, "what": s.what,
         "why": s.why, "action": s.action, "status": s.status,
         "published": s.published, "score": s.score} for s in signals]
brief = ask(PROMPT, {"interview": [h["answer"][:150] for h in interview],
                     "signals": data}, 3500)

valid = {s.id for s in signals}
lines = [f"# Monday Brief: {company}", f"Generated {datetime.now():%d %b %Y %H:%M}"]
lines.append("Note: internal data in this demo is simulated.")
for key, heading in SECTIONS:
    lines.append(f"\n## {heading}")
    items = [i for i in brief.get(key, [])  if isinstance(i, dict) and set(i.get("ids", [])) & valid]
    if not items:
        lines.append("No meaningful development found.")
    for i in items:
        refs = " ".join(f"[S{n}]" for n in i.get("ids", []) if n in valid)
        extra = "; ".join(f"{k.replace('_', ' ')}: {v}" for k, v in i.items()
                          if k not in ("text", "ids"))
        lines.append(f"- {i.get('text', '')} {refs}" + (f" ({extra})" if extra else ""))

lines.append("\n## Source Appendix")
for s in signals:
    lines.append(f"- **S{s.id}** {s.url}\n  - Published: {s.published or 'unknown'}; "
                 f"discovered: {s.discovered:%d %b %Y}; {s.status}; "
                 f"reliability {s.reliability}/5; evidence {s.strength}/3; "
                 f"relevance {s.relevance}/5\n  - Evidence: “{s.evidence}”")

Path("briefs").mkdir(exist_ok=True)
out = Path("briefs") / f"{company}-{datetime.now():%Y%m%d-%H%M}.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("Saved", out)