import os
import json
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# ---------- CONFIG ----------
START = "https://www.aparnaconstructions.com/"
DOMAIN = urlparse(START).netloc
OUT = "data/pages.json"
MAX_PAGES = 50   # set a limit so you don't scrape forever
DELAY = 0.5      # seconds between requests (be polite)
# ----------------------------

# ✅ Ensure folders exist
os.makedirs(os.path.dirname(OUT), exist_ok=True)

seen = set()
to_visit = [START]
pages = []

print(f"Starting crawl at {START}...\n")

while to_visit and len(pages) < MAX_PAGES:
    url = to_visit.pop(0)
    if url in seen:
        continue
    seen.add(url)

    try:
        print(f"Scraping: {url}")
        res = requests.get(url, timeout=15, headers={"User-Agent": "local-bot/1.0"})
        if res.status_code != 200:
            print(f"  Skipped (status {res.status_code})")
            continue

        soup = BeautifulSoup(res.text, "html.parser")

        # Remove scripts, styles, navigation, footer, etc.
        for s in soup(["script", "style", "nav", "footer", "header", "form"]):
            s.decompose()

        # Extract readable text
        texts = []
        for el in soup.find_all(["h1", "h2", "h3", "p", "li"]):
            t = el.get_text(separator=" ", strip=True)
            if t:
                texts.append(t)

        page_text = "\n".join(texts)
        if page_text.strip():
            pages.append({
                "url": url,
                "title": (soup.title.string if soup.title else ""),
                "text": page_text
            })

        # Collect internal links for further crawling
        for a in soup.find_all("a", href=True):
            href = a["href"]
            full = urljoin(url, href)
            p = urlparse(full)
            if p.netloc == DOMAIN and full.startswith("http"):
                if any(ext in p.path.lower() for ext in [".pdf", ".jpg", ".png", ".zip", ".gif"]):
                    continue
                if full not in seen and full not in to_visit:
                    to_visit.append(full)

    except Exception as e:
        print(f"  ⚠️ Error fetching {url}: {e}")

    time.sleep(DELAY)

# ✅ Save results
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(pages, f, ensure_ascii=False, indent=2)

print(f"\n✅ Done! Scraped {len(pages)} pages → saved to {OUT}")
