import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse

feeds = [
    ("BBC News Japan", "https://feeds.bbci.co.uk/japanese/rss.xml"),
    ("内閣府", "https://www.cao.go.jp/rss/news.rdf"),
]
def field(item, tag):
    for child in item:
        if child.tag.rsplit("}", 1)[-1] == tag:
            return (child.text or "").strip()
    return ""
items = []
for source, url in feeds:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "DigitalLibrary RSS Reader/1.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            root = ET.fromstring(response.read(2_000_000))
        count = 0
        for item in root.iter():
            if item.tag.rsplit("}", 1)[-1] != "item":
                continue
            title, link = field(item, "title"), field(item, "link")
            if not title or urlparse(link).scheme != "https":
                continue
            items.append({"source": source, "title": title, "url": link})
            count += 1
            if count == 7:
                break
    except Exception as e:
        print(source, str(e))
if not items:
    raise SystemExit("All feeds unavailable; retaining last successful result")
Path("news-headlines.json").write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(), "items": items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
