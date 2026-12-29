"""新聞：Google 新聞台灣版焦點新聞前幾則（RSS，免金鑰）。"""
import email.utils
import xml.etree.ElementTree as ET
from datetime import timezone, timedelta
from .common import get

TW = timezone(timedelta(hours=8))


def fetch(config):
    cfg = config.get("news", {})
    count = int(cfg.get("count", 3))
    feed = cfg.get("feed")
    root = ET.fromstring(get(feed))
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        src_el = it.find("source")
        source = src_el.text.strip() if src_el is not None and src_el.text else None
        if source and title.endswith(" - " + source):
            title = title[: -len(" - " + source)].strip()
        published = None
        pd = it.findtext("pubDate")
        if pd:
            try:
                published = email.utils.parsedate_to_datetime(pd).astimezone(TW).isoformat(timespec="minutes")
            except Exception:
                published = pd
        items.append({
            "title": title,
            "source": source,
            "published": published,
            "link": (it.findtext("link") or "").strip(),
        })
        if len(items) >= count:
            break
    if not items:
        raise RuntimeError("新聞來源沒有回傳任何新聞")
    return {"source": "Google 新聞（台灣）", "items": items}
