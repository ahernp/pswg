import time
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from poll_feeds import FeedreaderEntry, poll_feed

XML_URL = "https://feed.com/rss"
FEED_WINDOW_DAYS = 7
FEED_TITLE = "Feed Title"
TEST_NOW = datetime.now() - timedelta(days=1)
FEED_PUBLISHED = TEST_NOW.strftime("%Y-%m-%d %H:%M:%S")
FEED_PUBLISHED_PARSED = time.struct_time(TEST_NOW.timetuple())
ENTRY_LINK = "https://feed.com/entries/1"
ENTRY_SUMMERY = "Entry summary"


class TestPollFeed(unittest.TestCase):
    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed(self, mock_feedparser_parse, mock_logger):
        mock_feedparser_parse.return_value = "feed_from_xml"
        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        assert len(mock_logger.warning.call_args_list) == 1
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(
            f"Attribute feed missing for {XML_URL}"
        )

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_entries(self, mock_feedparser_parse, mock_logger):
        class MockFeed:
            feed = None

        mock_feedparser_parse.return_value = MockFeed
        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(
            f"Attribute entries missing for {XML_URL}"
        )

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed_title(self, mock_feedparser_parse, mock_logger):
        class MockFeed:
            feed = None
            entries = None

        mock_feedparser_parse.return_value = MockFeed
        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(f"Feed title missing for {XML_URL}")

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_no_entries(self, mock_feedparser_parse, mock_logger):
        class MockTitledFeed:
            title = "title"

        class MockFeed:
            feed = MockTitledFeed
            entries = None

            def __init__(self):
                self.entries = []

        mock_feedparser_parse.return_value = MockFeed()
        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_not_called()

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_with_entries(self, mock_feedparser_parse, mock_logger):
        class MockTitledFeed:
            title = FEED_TITLE

        class MockFeed:
            feed = MockTitledFeed
            entries = None

            def __init__(self):
                self.entries = [
                    {
                        "published": FEED_PUBLISHED,
                        "published_parsed": FEED_PUBLISHED_PARSED,
                        "link": ENTRY_LINK,
                        "links": [{"href": ENTRY_LINK}],
                        "summary": ENTRY_SUMMERY,
                    }
                ]

        mock_feedparser_parse.return_value = MockFeed()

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
