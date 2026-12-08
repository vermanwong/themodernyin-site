"""Pull the latest Substack posts into assets/essays.json (stdlib only).

Substack often refuses requests from GitHub's servers (HTTP 403), so if the
direct feed fails we read it through rss2json.com instead. If both fail,
keep the existing essays.json and exit cleanly so the workflow doesn't fail.
"""
import json, re, html, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

FEED = "https://themodernyin.substack.com/feed"
RELAY = "https://api.rss2json.com/v1/api.json?rss_url=" + urllib.parse.quote(FEED + "?t=" + str(int(time.time() // 3600)), safe="")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml, application/json;q=0.9, */*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def get(url, tries=2):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            return urllib.request.urlopen(req, timeout=30).read()
        except Exception as e:
            print(f"{url[:45]}… attempt {attempt + 1} failed: {e}")
            if attempt + 1 < tries:
                time.sleep(5)
    return None


def clean(text):
    text = re.sub(r"<[^>]+>", "", html.unescape(text or "")).strip()
    return text[:180] + ("…" if len(text) > 180 else "")


def from_rss(data):
    root = ET.fromstring(data)
    out = []
    for it in list(root.iter("item"))[:6]:
        out.append({
            "title": (it.findtext("title") or "").strip(),
            "link": (it.findtext("link") or "").strip(),
            "date": parsedate_to_datetime(it.findtext("pubDate")).strftime("%-d %B %Y"),
            "summary": clean(it.findtext("description")),
        })
    return out


def from_relay(data):
    payload = json.loads(data)
    if payload.get("status") != "ok":
        raise ValueError(payload.get("message", "relay error"))
    out = []
    for it in payload.get("items", [])[:6]:
        out.append({
            "title": (it.get("title") or "").strip(),
            "link": (it.get("link") or "").strip(),
            "date": datetime.strptime(it["pubDate"], "%Y-%m-%d %H:%M:%S").strftime("%-d %B %Y"),
            "summary": clean(it.get("description")),
        })
    return out


items = None
data = get(FEED)
if data:
    try:
        items = from_rss(data) or None
        print("Read feed directly")
    except Exception as e:
        print(f"Direct feed unreadable: {e}")

if items is None:
    data = get(RELAY)
    if data:
        try:
            items = from_relay(data) or None
            print("Read feed via rss2json")
        except Exception as e:
            print(f"Relay unreadable: {e}")

if items is None:
    print("Feed unavailable; keeping current essays.json")
    raise SystemExit(0)

with open("assets/essays.json", "w", encoding="utf-8") as f:
    json.dump(items, f, ensure_ascii=False, indent=2)
print(f"{len(items)} essays written")
