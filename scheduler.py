import json
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from apscheduler.schedulers.blocking import BlockingScheduler
from run_weekly import run
from config import DATA

path = DATA / "settings.json"
cfg = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
TZ = ZoneInfo(cfg.get("timezone", "Asia/Kolkata"))

s = BlockingScheduler(timezone=TZ)

# weekly brief
s.add_job(run, "cron", day_of_week=cfg.get("day", "mon"),
          hour=cfg.get("hour", 7), misfire_grace_time=3600)

# daily source check
s.add_job(run, "cron", hour=cfg.get("monitor_hour", 6), misfire_grace_time=3600,
          args=["monitor", [["-c", "import monitor; monitor.monitor()"]]])

# monthly audit
s.add_job(run, "cron", day=cfg.get("audit_day", 1), hour=8,
          args=["audit", [["audit.py"]]], misfire_grace_time=3600)

if "--test" in sys.argv:
    s.add_job(run, "date", run_date=datetime.now(TZ) + timedelta(minutes=1))

print("Scheduler running")
s.start()