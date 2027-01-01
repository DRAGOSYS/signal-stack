import time
from courlan import extract_links
from trafilatura import fetch_url
from crawler import allowed, crawl, save
from config import COMPANY, URL, DATA

BASE = URL
SKIP = ("login", "signup", "register", "cart", "privacy", "terms")

def get_links(base, limit=15):
    if not allowed(base):
        return []
    html = fetch_url(base)
    if not html:
        return [base]
    links = extract_links(html, url=base, external_bool=False)
    useful = [l for l in links if not any(word in l.lower() for word in SKIP)]
    return [base] + sorted(useful)[:limit - 1]

if __name__ == "__main__":
    links = get_links(BASE)
    print("Found", len(links), "links")

    for link in links:
        try:
            text, title = crawl(link)
            if text:
                save(url=link, title=title, text=text)
        except Exception as e:
            print("Failed:", link, e)
        time.sleep(2)