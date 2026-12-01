"""Pull the latest Substack posts into assets/essays.json (stdlib only)."""
import json, re, html, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://themodernyin.substack.com/feed"
req = urllib.request.Request(FEED, headers={"User-Agent": "themodernyin.com essay sync"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())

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
