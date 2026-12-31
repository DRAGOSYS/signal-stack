from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from trafilatura import fetch_url, extract,extract_metadata


from urllib.request import Request, urlopen
from urllib.error import HTTPError

AGENT = "SignalStackBot/0.1"

def allowed(url):
    parser = RobotFileParser()
    request = Request(urljoin(url, "/robots.txt"), headers={"User-Agent": AGENT})
    try:
        with urlopen(request, timeout=10) as reply:
            parser.parse(reply.read().decode("utf-8", "ignore").splitlines())
    except HTTPError as e:
        return e.code in (404, 410)   # no robots.txt means allowed
    except Exception:
        return False
    return parser.can_fetch(AGENT, url)
def crawl(url):
    if not allowed(url):
        print("Blocked by robots.txt:", url)
        return None,None

    downloaded = fetch_url(url)

    if downloaded is None:
        print("Download failed:", url)
        return None,None

    text = extract(downloaded)
    if text is None:
        print("No text found:", url)
    meta = extract_metadata(downloaded)
    title = meta.title if meta else None
    return text,title

import hashlib
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Session, create_engine, select

class Page(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title:str|None = None
    url: str
    text: str
    hash: str
    fetched_at: datetime

engine = create_engine("sqlite:///signals.db")
SQLModel.metadata.create_all(engine)

def save(url, title, text):
    digest = hashlib.sha256(text.encode()).hexdigest()
    with Session(engine) as session:
        query = select(Page).where(Page.url == url, Page.hash == digest)
        existing = session.exec(query).first()
        if existing:
            print("No changes detected for:", url)
            return False          # changed: was just "return"
        page = Page(
            url=url,
            title=title,
            text=text,
            hash=digest,
            fetched_at=datetime.now(timezone.utc),
        )
        session.add(page)
        session.commit()
        print("Saved:", url)
        return True               
if __name__ == "__main__":
    url = "https://www.meetuniversity.com"
    text, title = crawl(url)
    if text:
        save(url=url, title=title, text=text)