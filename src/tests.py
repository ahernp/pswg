import time
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from common import get_template, markdown_to_html
from generate_html import get_mtime_metadata
from poll_feeds import FeedreaderEntry, poll_feed

XML_URL = "https://feed.com/rss"
FEED_WINDOW_DAYS = 7
FEED_TITLE = "Feed Title"
TEST_NOW = datetime.now() - timedelta(days=1)
FEED_PUBLISHED = TEST_NOW.strftime("%Y-%m-%d %H:%M:%S")
FEED_PUBLISHED_PARSED = time.struct_time(TEST_NOW.timetuple())
ENTRY_LINK = "https://feed.com/entries/1"
ENTRY_SUMMERY = "Entry summary"


class TestCommon(unittest.TestCase):
    def test_get_template(self):
        template = get_template()
        assert template.startswith('<!DOCTYPE html>\n<html lang="en">')
        assert template.endswith("</html>\n")

    def test_markdown_to_html(self):
        assert markdown_to_html("# Header") == '<h1 id="header">Header</h1>'


class TestGenerateHtml(unittest.TestCase):
    def test_get_mtime_metadata(self):
        mock_stat = MagicMock()
        mock_stat.st_mtime = time.mktime((2020, 4, 1, 12, 0, 0, 0, 0, 0))
        mock_file_path = MagicMock()
        mock_file_path.stat.return_value = mock_stat
        assert get_mtime_metadata(file_path=mock_file_path) == "2020-04-01 12:00:00"


class TestPollFeed(unittest.TestCase):
    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ):
        mock_feedparser_parse.return_value = {}

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        assert len(mock_logger.warning.call_args_list) == 1
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(f"Key feed missing for {XML_URL}")

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_entries(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ):
        mock_feed = {
            "feed": {},
        }
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(
            f"Key entries missing for {XML_URL}"
        )

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed_title(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ):
        mock_feed = {"feed": {}, "entries": []}
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(f"Feed title missing for {XML_URL}")

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_no_entries(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ):
        mock_feed = {"feed": {"title": FEED_TITLE}, "entries": []}
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_not_called()

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_with_entries(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ):
        mock_feed = {
            "feed": {"title": FEED_TITLE},
            "entries": [
                {
                    "published": FEED_PUBLISHED,
                    "published_parsed": FEED_PUBLISHED_PARSED,
                    "link": ENTRY_LINK,
                    "links": [{"href": ENTRY_LINK}],
                    "summary": ENTRY_SUMMERY,
                }
            ],
        }
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert len(feeds) == 1

        feed = feeds[0]

        assert isinstance(feed, FeedreaderEntry)
        assert feed.feed_title == FEED_TITLE
        assert feed.published == FEED_PUBLISHED
        assert feed.published_datetime == datetime.fromtimestamp(
            time.mktime(FEED_PUBLISHED_PARSED)
        )
        assert feed.link == ENTRY_LINK
        assert feed.summary == ENTRY_SUMMERY

        mock_logger.warning.assert_not_called()


if __name__ == "__main__":
    unittest.main()
