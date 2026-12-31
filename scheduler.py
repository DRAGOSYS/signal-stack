import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from apscheduler.schedulers.blocking import BlockingScheduler
from run_weekly import run

TZ = ZoneInfo("Asia/Kolkata")
s = BlockingScheduler(timezone=TZ)
s.add_job(run, "cron", day_of_week="mon", hour=7, misfire_grace_time=3600)
s.add_job(run, "cron", day=1, hour=8, args=["audit", [["audit.py"]]],
          misfire_grace_time=3600)

if "--test" in sys.argv:
    s.add_job(run, "date", run_date=datetime.now(TZ) + timedelta(minutes=1))

print("Scheduler running")
s.start()