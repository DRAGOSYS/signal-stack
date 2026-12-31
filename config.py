import os
from pathlib import Path

COMPANY = os.environ["COMPANY"]
URL = os.environ["COMPANY_URL"]
DATA = Path("data") / COMPANY
DATA.mkdir(parents=True, exist_ok=True)