# Signal Stack: Company Intelligence and Monday Brief

## Setup (Windows Command Prompt)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Create `.env` containing `GROQ_API_KEY=your_key`, then:
```
set "COMPANY=Meet University"
set "COMPANY_URL=https://www.meetuniversity.com"
streamlit run app.py
```

## Commands
- `python scheduler.py`: daily checks, weekly brief, monthly audit
- `python run_weekly.py`: manual brief
- `python audit.py`: source health report
- `python reassess.py "new context"`: reassess sources

## Pipeline
Crawl, profile, interview, source discovery, approval, monitoring,
analysis, brief.

## Sample outputs
Reports are in `briefs/` (Meet University, Zerodha, BIT Mesra; use the latest).
MeetUniversity competitor, audit and context reports are in `data/Meet University/`.

## Notes and limitations
- Founder answers and enquiry data are simulated.
- Uses Groq's free tier and open-source libraries; no paid services.
- Blocked sites are logged, not bypassed.
- The scheduler runs only while this machine is on. No live deployment.
