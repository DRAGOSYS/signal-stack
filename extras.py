import json, os, subprocess, sys
from pathlib import Path
import streamlit as st

def load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

def store(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def script(name, company, url):
    env = {**os.environ, "COMPANY": company, "COMPANY_URL": url,
           "PYTHONIOENCODING": "utf-8"}
    with st.spinner(f"Running {name}"):
        r = subprocess.run([sys.executable, name], env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
    st.code(r.stdout[-3000:] + r.stderr[-1500:])
    return r.returncode == 0

def company_page(company):
    folder = Path("data") / company
    name = st.text_input("Company name", company)
    url = st.text_input("Website", load(folder / "company.json", {}).get("url", ""))
    target = Path("data") / name
    if st.button("Research company") and name and url:
        target.mkdir(parents=True, exist_ok=True)
        store(target / "company.json", {"url": url})
        prof = "company_profile.py" if Path("company_profile.py").exists() else "profile.py"
        if script("link.py", name, url):
            script(prof, name, url)
    if st.button("Discover sources (after interview)") and url:
        script("sources.py", name, url)
    if st.button("Run brief now") and url:
        script("run_weekly.py", name, url)
    path = folder / "profile.json"
    if path.exists():
        text = st.text_area("Profile (editable JSON)",
                            path.read_text(encoding="utf-8"), height=400)
        if st.button("Save profile"):
            try:
                store(path, json.loads(text))
                st.success("Saved")
            except json.JSONDecodeError as e:
                st.error(f"Invalid JSON: {e}")

def interview_page(company):
    from interview import next_question
    folder = Path("data") / company
    profile = load(folder / "profile.json", None)
    if not profile:
        st.info("Research the company first.")
        return
    history = load(folder / "interview.json", [])
    for i, h in enumerate(history):
        h["answer"] = st.text_area(f"Q{i+1}. {h['question']}", h["answer"],
                                   key=f"{company}{i}")
    if history and st.button("Save edits"):
        store(folder / "interview.json", history)
        st.success("Saved")
    if len(history) >= 10:
        return
    key = f"q_{company}_{len(history)}"
    if key not in st.session_state:
        st.session_state[key] = next_question(profile, history)["question"]
    question = st.session_state[key]
    st.subheader(question)
    answer = st.text_area("Your answer", key=f"a_{key}")
    send, skip = st.button("Submit"), st.button("Skip")
    if skip or (send and answer.strip()):
        history.append({"question": question,
                        "answer": "SKIPPED" if skip else answer.strip()})
        store(folder / "interview.json", history)
        st.rerun()

def action_tracker(company, brief_text):
    path = Path("data") / company / "actions.json"
    done = load(path, {})
    section = brief_text.split("## Recommended Actions This Week")[-1].split("\n## ")[0]
    st.subheader("Action tracking")
    options = ["To do", "In progress", "Done"]
    for i, line in enumerate(l for l in section.splitlines() if l.startswith("- ")):
        status = st.selectbox(line[2:], options,
                              index=options.index(done.get(line, "To do")), key=f"act{i}")
        if status != done.get(line, "To do"):
            done[line] = status
            store(path, done)

def settings_page(company):
    path = Path("data") / company / "settings.json"
    s = load(path, {"day": "mon", "hour": 7, "timezone": "Asia/Kolkata",
                    "monitor_hour": 6, "audit_day": 1})
    days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    s["day"] = st.selectbox("Briefing day", days, index=days.index(s["day"]))
    s["hour"] = st.number_input("Briefing hour", 0, 23, s["hour"])
    s["timezone"] = st.text_input("Time zone", s["timezone"])
    s["monitor_hour"] = st.number_input("Daily source check hour", 0, 23, s["monitor_hour"])
    s["audit_day"] = st.number_input("Monthly audit day", 1, 28, s["audit_day"])
    if st.button("Save settings"):
        store(path, s)
        st.success("Saved. Restart the scheduler to apply.")