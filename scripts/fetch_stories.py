#!/usr/bin/env python3
"""Good Ripple auto-discovery: pull positive-news RSS, filter bait/doom, write data.json.
Runs locally and on a GitHub Actions schedule so the feed keeps evolving after the bounty."""
import json, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape

SOURCES = [
    ("Good News Network", "https://www.goodnewsnetwork.org/feed/"),
    ("Reasons to be Cheerful", "https://reasonstobecheerful.world/feed/"),
    ("Happy Eco News", "https://www.happyeconews.com/feed/"),
]
# Headlines that are engagement bait, doom-framed, or manufactured positivity get rejected in the open.
REJECT = re.compile(r"(you won'?t believe|shocking|miracle cure|secret trick|doctors hate|"
                    r"dead|killed|murder|war\b|attack|crisis|disaster|tragedy|scandal|"
                    r"lawsuit|arrested|horror|nightmare|devastat)", re.I)
CATEGORIES = [
    ("Planet", r"(forest|ocean|river|species|wildlife|climate|solar|wind|recycl|conservation|whale|turtle|tree|garden|reef|bee)"),
    ("Science", r"(scientist|research|discover|breakthrough|vaccine|space|telescope|fossil|genome|lab\b|study finds)"),
    ("Kindness", r"(kindness|stranger|donat|volunteer|rescue|helped|gift|community|neighbour|neighbor|fundrais)"),
    ("Health", r"(health|hospital|patient|therapy|cancer|mental|doctor|nurse|healing)"),
    ("Achievement", r"(record|first|youngest|oldest|wins|won|champion|marathon|graduate|award)"),
]

def clean(text):
    text = re.sub(r"<[^>]+>", " ", unescape(text or ""))
    return re.sub(r"\s+", " ", text).strip()

def fetch(name, url):
    req = urllib.request.Request(url, headers={"User-Agent": "GoodRipple/1.0 (+https://github.com/atahucu-ctrl/good-ripple)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for item in root.iter("item"):
        title = clean(item.findtext("title"))
        link = clean(item.findtext("link"))
        desc = clean(item.findtext("description"))[:280]
        raw_date = item.findtext("pubDate") or ""
        try:
            date = parsedate_to_datetime(raw_date).astimezone(timezone.utc).isoformat()
        except Exception:
            date = datetime.now(timezone.utc).isoformat()
        if not title or not link.startswith("http"):
            continue
        rejected = bool(REJECT.search(title))
        cat = next((c for c, pat in CATEGORIES if re.search(pat, title + " " + desc, re.I)), "Good Things")
        out.append({"title": title, "url": link, "source": name, "date": date,
                    "summary": desc, "category": cat, "rejected": rejected})
    return out

def main():
    stories, rejected, seen = [], [], set()
    for name, url in SOURCES:
        try:
            items = fetch(name, url)
        except Exception as e:
            print(f"WARN {name}: {e}", file=sys.stderr)
            continue
        for it in items:
            key = it["url"].split("?")[0]
            if key in seen:
                continue
            seen.add(key)
            (rejected if it.pop("rejected") else stories).append(it)
    stories.sort(key=lambda s: s["date"], reverse=True)
    data = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sources": [n for n, _ in SOURCES],
        "stories": stories[:60],
        "rejectedSample": [{"title": r["title"], "source": r["source"]} for r in rejected[:8]],
        "rejectedCount": len(rejected),
    }
    with open("data.json", "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print(f"kept {len(data['stories'])} stories, rejected {len(rejected)}")

if __name__ == "__main__":
    main()
