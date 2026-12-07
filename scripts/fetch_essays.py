"""Pull the latest Substack posts into assets/essays.json (stdlib only).

If Substack refuses or the feed can't be read, keep the existing essays.json
and exit cleanly so the workflow doesn't fail.
"""
import json, re, html, time, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://themodernyin.substack.com/feed"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch():
    for attempt in range(3):
        try:
            req = urllib.request.Request(FEED, headers=HEADERS)
            return urllib.request.urlopen(req, timeout=30).read()
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(10 * (attempt + 1))
    return None


data = fetch()
if data is None:
    print("Feed unavailable; keeping current essays.json")
    raise SystemExit(0)

try:
    root = ET.fromstring(data)
except ET.ParseError as e:
    print(f"Feed not valid XML ({e}); keeping current essays.json")
    raise SystemExit(0)

items = []
for it in list(root.iter("item"))[:6]:
    desc = re.sub(r"<[^>]+>", "", html.unescape(it.findtext("description") or "")).strip()
    items.append({
        "title": (it.findtext("title") or "").strip(),
        "link": (it.findtext("link") or "").strip(),
        "date": parsedate_to_datetime(it.findtext("pubDate")).strftime("%-d %B %Y"),
        "summary": desc[:180] + ("…" if len(desc) > 180 else ""),
    })

with open("assets/essays.json", "w", encoding="utf-8") as f:
    json.dump(items, f, ensure_ascii=False, indent=2)
print(f"{len(items)} essays written")
