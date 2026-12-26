"""Add new Medium stories to the Write-ups section of index.html.

Only adds links, never removes them: Medium's RSS feed holds just the latest
stories, so older ones must stay on the page after they leave the feed.
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

PROFILE = "https://medium.com/@wahyunugroho.sec"
FEED = "https://medium.com/feed/@wahyunugroho.sec"
PAGE = Path(__file__).resolve().parent.parent / "index.html"

# (text to look for in the title, value of data-group in index.html)
GROUPS = [("proving grounds", "pg"), ("hack the box", "htb"), ("mobile hacking lab", "mhl")]
OTHER_ROW = '  <div><dt>Other</dt><dd data-group="other"></dd></div>\n'
END = "</dl><!-- writeups:end -->"


def parse_feed(xml_bytes):
    """Return (title, url, story id) for each story, oldest first."""
    stories = []
    for item in ET.fromstring(xml_bytes).iter("item"):
        title = " ".join((item.findtext("title") or "").split())
        url = (item.findtext("link") or "").split("?")[0].strip()
        match = re.fullmatch(re.escape(PROFILE) + r"/[\w%.-]*?([0-9a-f]{10,12})", url)
        if title and match:
            stories.append((title, url, match.group(1)))
    return stories[::-1]


def classify(title):
    """Return (group, short label) for a story title."""
    lowered = title.lower()
    for text, group in GROUPS:
        if text in lowered:
            # "Jacko — Walkthrough (OffSec Proving Grounds)" -> "Jacko"
            return group, re.split(r"\s*[—–]\s*|\s+-\s+", title)[0].strip() or title
    return "other", title


def add_stories(page, stories):
    """Return (new page, labels added). Newest stories come first in a group."""
    added = []
    for title, url, story_id in stories:
        if story_id in page:
            continue
        group, label = classify(title)
        marker = f'<dd data-group="{group}">'
        if marker not in page and group == "other":
            page = page.replace(END, OTHER_ROW + END, 1)
        if marker not in page:
            raise ValueError(f"{marker} not found in index.html")
        link = f'<a href="{html.escape(url)}">{html.escape(label)}</a>'
        page = page.replace(marker, marker + link, 1)
        added.append(label)
    return page, added


def main():
    request = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (RSS reader)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        stories = parse_feed(response.read())
    if not stories:
        sys.exit("The feed has no stories. Nothing was changed.")
    page, added = add_stories(PAGE.read_text(encoding="utf-8"), stories)
    if added:
        PAGE.write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(stories)} stories in the feed, {len(added)} added: {', '.join(added) or 'none'}")


if __name__ == "__main__":
    main()
