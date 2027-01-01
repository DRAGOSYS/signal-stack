from datetime import date
from pathlib import Path
import streamlit as st
from sqlmodel import SQLModel, Session, select
from crawler import engine
from sources import Source
from analyze import Signal
from monitor import CheckLog
from run_weekly import RunLog, run
from config import COMPANY
from extras import company_page, interview_page, action_tracker, settings_page

SQLModel.metadata.create_all(engine)
st.set_page_config(page_title="Signal Stack", layout="wide")

companies = sorted(p.name for p in Path("data").iterdir() if p.is_dir())
company = st.sidebar.selectbox("Company", companies, index=companies.index(COMPANY))
page = st.sidebar.radio("Page", ["Monday Brief", "Intelligence Feed",
                                 "Sources", "Run Logs", "Company", "Interview",
                                 "Settings", "Internal Upload"])
st.title(f"{page}: {company}")

with Session(engine) as session:
    sources = session.exec(select(Source).where(Source.company == company)).all()

    if page == "Monday Brief":
        if company == COMPANY and st.button("Run brief now"):
            with st.spinner("Running. This takes a few minutes."):
                run("manual")
        files = sorted(Path("briefs").glob(f"{company}-*.md"), reverse=True)
        if files:
            chosen = st.selectbox("History", files, format_func=lambda f: f.stem)
            text = chosen.read_text(encoding="utf-8")
            st.download_button("Download", text, file_name=chosen.name)
            st.markdown(text)
            action_tracker(company, text)
        else:
            st.info("No brief yet.")

    elif page == "Intelligence Feed":
        signals = session.exec(select(Signal).where(Signal.company == company)
                               .order_by(Signal.discovered.desc())).all()
        competitor = {s.url: s.competitor or "None" for s in sources}
        cats = st.multiselect("Category", sorted({s.category for s in signals}))
        comps = st.multiselect("Competitor",
                               sorted({competitor.get(s.url, "None") for s in signals}))
        stats = st.multiselect("Verification", sorted({s.status for s in signals}))
        min_rel = st.slider("Minimum relevance", 1, 5, 1)
        since = st.date_input("Discovered since", date(2026, 12, 1))
        for s in signals:
            if ((cats and s.category not in cats)
                    or (comps and competitor.get(s.url, "None") not in comps)
                    or (stats and s.status not in stats)
                    or s.relevance < min_rel or s.discovered.date() < since):
                continue
            with st.expander(f"{s.score:.0f} | {s.headline}"):
                st.write("**What happened:**", s.what)
                st.write("**Our interpretation:**", s.why)
                st.write("**Suggested action:**", s.action)
                st.write("**Evidence:**", s.evidence)
                st.write(f"{s.kind} | {s.area} | {s.status} | "
                         f"published: {s.published or 'unknown'}")
                st.link_button("Open source", s.url)

    elif page == "Sources":
        with st.form("add", clear_on_submit=True):
            url = st.text_input("URL")
            category = st.selectbox("Category", ["customers", "competitor", "market"])
            reason = st.text_input("Why monitor it?")
            if st.form_submit_button("Add") and url and reason:
                session.add(Source(company=company, category=category, url=url,
                                   title=url, reason=reason, approved=True))
                session.commit()
                st.rerun()
        for s in sources:
            last = session.exec(select(CheckLog).where(CheckLog.url == s.url)
                                .order_by(CheckLog.checked_at.desc())).first()
            left, mid, right = st.columns([6, 1, 1])
            left.write(f"**{s.category}** | {s.url}\n\n{s.reason} "
                       f"(last check: {last.status if last else 'never'})")
            if not s.approved and mid.button("Approve", key=f"a{s.id}"):
                s.approved = True
                session.add(s)
                session.commit()
                st.rerun()
            if right.button("Remove", key=f"r{s.id}"):
                session.delete(s)
                session.commit()
                st.rerun()
    elif page == "Internal Upload":
        file = st.file_uploader("File", type=["csv", "xlsx", "pdf", "txt"])
        if file and st.button("Analyse"):
            from internal import analyse
            count = analyse(company, file.name, file.getvalue())
            st.success(f"Added {count} signals")
    elif page == "Company":
        company_page(company)
    elif page == "Interview":
        interview_page(company)
    elif page == "Settings":
        settings_page(company)

    else:
        for log in session.exec(select(RunLog).where(RunLog.company == company)
                                .order_by(RunLog.ran_at.desc())).all():
            show = st.success if log.status == "success" else st.error
            show(f"{log.ran_at:%d %b %H:%M} UTC | {log.job} | {log.status} {log.detail}")