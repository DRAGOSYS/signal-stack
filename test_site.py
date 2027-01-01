from crawler import crawl

for url in ["https://www.boat-lifestyle.com", "https://zerodha.com",
            "https://www.freshworks.com", "https://www.zoho.com",
            "https://www.mamaearth.in"]:
    try:
        text, _ = crawl(url)
        print(url, len(text) if text else 0)
    except Exception as e:
        print(url, "error:", e)