import argparse
import csv
import logging
import signal
from datetime import datetime, timedelta
from pathlib import Path
from time import mktime

import feedparser

from .common import markdown_to_html, template

FEEDREADER_PATH = Path("site") / "feedreader"
FEEDS_CSV = Path("src") / "feeds.csv"
FEED_WINDOW_DAYS = 7
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
POLLING_TIMEOUT_SECONDS = 5

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename=Path("src") / "polling.log",
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
    level=logging.INFO,
)
logger.addHandler(logging.StreamHandler())


class FeedreaderEntry:
    feed_title: str
    published_datetime: datetime
    published: str
    link: str
    summary: str

    def __init__(
        self,
        feed_title: str,
        published_datetime: datetime,
        published: str,
        link: str,
        summary: str,
    ):
        self.feed_title = feed_title
        self.published_datetime = published_datetime
        self.published = published
        self.link = link
        self.summary = summary


class PollingException(Exception):
    pass


def polling_timeout_handler(signum, frame):
    raise PollingException()


def poll_feed(xml_url: str, days: int) -> list[FeedreaderEntry]:
    feed_from_xml = feedparser.parse(xml_url)
    for key in ["feed", "entries"]:
        if key not in feed_from_xml:
            logger.warning(f"Key {key} missing for {xml_url}")
            return []
    if "title" not in feed_from_xml["feed"]:
        logger.warning(f"Feed title missing for {xml_url}")
        return []
    feed_title = feed_from_xml["feed"]["title"]
    entries = feed_from_xml["entries"]
    feedreader_entries: list[FeedreaderEntry] = []
    feed_window_start = datetime.now() - timedelta(days=days)

    for entry in entries:
        if (
            "published_parsed" not in entry
            or datetime.fromtimestamp(mktime(entry["published_parsed"]))
            < feed_window_start
        ):
            continue

        if "link" in entry:
            link = entry["link"]
        elif "links" in entry and len(entry["links"]) > 0:
            link = entry["links"][0]["href"]
        else:
            continue

        feedreader_entries.append(
            FeedreaderEntry(
                feed_title=feed_title,
                published_datetime=datetime.fromtimestamp(
                    mktime(entry["published_parsed"])
                ),
                published=entry["published"],
                link=link,
                summary=entry["summary"],
            )
        )

    return feedreader_entries


def write_entries(markdown: str) -> None:
    md_file_name = "feedreader.md"
    md_file_path = FEEDREADER_PATH / md_file_name
    with open(md_file_path, "w") as outfile:
        outfile.write(markdown)

    html_file_name = "feedreader.html"
    page_title = "Feedreader"
    html_file_path = FEEDREADER_PATH / html_file_name
    context = {
        "page_title": page_title,
        "page_content": markdown_to_html(markdown),
        "page_updated": NOW,
    }
    html = template.format(**context)
    with open(html_file_path, "w") as outfile:
        outfile.write(html)


def write_feeds(feeds: list[dict]) -> None:
    markdown = "# Feeds\n\n"
    markdown += "Home | Group | Feed\n"
    markdown += "---------|-------|--------\n"
    for feed in feeds:
        markdown += f"[{feed['Name']}]({feed['Home URL']}) | "
        markdown += f"{feed['Type']} | "
        markdown += f"[{feed['Feed URL']}]({feed['Feed URL']})\n"

    md_file_path = FEEDREADER_PATH / "feeds.md"
    with open(md_file_path, "w") as outfile:
        outfile.write(markdown)

    context = {
        "page_title": "Feedreader feeds",
        "page_content": markdown_to_html(markdown),
        "page_updated": NOW,
    }
    html = template.format(**context)
    html_file_path = FEEDREADER_PATH / "feeds.html"
    with open(html_file_path, "w") as outfile:
        outfile.write(html)


def main(days: int = FEED_WINDOW_DAYS, feeds_html: bool = False) -> None:
    with open(FEEDS_CSV, mode="r") as csv_file:
        feeds_reader = csv.DictReader(csv_file, delimiter="|")
        feeds = [row for row in feeds_reader]
    markdown = "# Feedreader\n\n"
    number_of_feeds = len(feeds)
    feedreader_entries: list[FeedreaderEntry] = []
    signal.signal(signal.SIGALRM, polling_timeout_handler)
    for count, feed in enumerate(feeds, start=1):
        feed_url = feed["Feed URL"]
        name = feed["Name"]
        logger.info(f"Polling ({count}/{number_of_feeds}) {feed_url} ({name})")
        signal.alarm(POLLING_TIMEOUT_SECONDS)
        try:
            feedreader_entries += poll_feed(feed_url, days=days)
        except PollingException:
            logger.warning(
                f"Timed out polling after {POLLING_TIMEOUT_SECONDS} seconds for {feed_url}"
            )
        signal.alarm(0)
    feedreader_entries.sort(
        key=lambda feedreader_entry: feedreader_entry.published_datetime, reverse=True
    )
    markdown += "\n\n---\n\n".join(
        [
            f"**{feedreader_entry.feed_title}** ({feedreader_entry.published})\n"
            f"[{feedreader_entry.link}]({feedreader_entry.link})\n"
            f"{feedreader_entry.summary}"
            for feedreader_entry in feedreader_entries
        ]
    )
    write_entries(markdown)
    if feeds_html is True:
        write_feeds(feeds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--days",
        default=FEED_WINDOW_DAYS,
        type=int,
        help="Number of days window for feed entries",
    )
    parser.add_argument(
        "--feeds", help="Regenerate feeds HTML file", action="store_true"
    )
    args = parser.parse_args()
    main(days=args.days, feeds_html=args.feeds)
