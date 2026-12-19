import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, call, mock_open, patch

from common import get_template, markdown_to_html
from generate_website import (
    write_html_page_from_markdown,
    get_mtime,
    get_mtime_str,
    get_page_title,
)
from poll_feeds import FeedreaderEntry, poll_feed

XML_URL = "https://feed.com/rss"
FEED_WINDOW_DAYS = 7
FEED_TITLE = "Feed Title"
TEST_NOW = datetime.now() - timedelta(days=1)
FEED_PUBLISHED = TEST_NOW.strftime("%Y-%m-%d %H:%M:%S")
FEED_PUBLISHED_PARSED = time.struct_time(TEST_NOW.timetuple())
ENTRY_LINK = "https://feed.com/entries/1"
ENTRY_SUMMERY = "Entry summary"
MOCK_MTIME = time.mktime((2020, 4, 1, 12, 0, 0, 0, 0, 0))
MOCK_HTML_FILE = '<!DOCTYPE html>\n<html lang="en">\n    <head>\n        <title>Markdown</title>\n        <meta charset="utf-8">\n        <link href="/static/favicon.ico" rel="shortcut icon" type="image/ico" />\n        <link href="/static/css/pure-min.css" rel="stylesheet" />\n        <link href="/static/css/jquery.fancybox.min-3.3.5.css" rel="stylesheet" />\n        <link href="/static/css/jquery.dataTables-1.10.18.min.css" rel="stylesheet">\n        <link href="/static/css/styles.css" rel="stylesheet">\n        <style>\n\n        </style>\n    </head>\n    <body>\n        <div id="navigator" role="navigation" class="noprint">\n            <a id="logo" href="/pages/ahernp-com.html">\n                <img alt="ahernp logo, links to Homepage" src="/static/ahernp.svg" title="Homepage" style="opacity: 0.5;" />\n            </a>\n             <p>Updated: 2020-04-01 12:00:00</p>\n        </div>\n        <div id="content" role="main">\n            <h1 id="header">Header</h1>\n        </div>\n        <script src="/static/js/jquery-3.3.1.min.js"></script>\n        <script src="/static/js/jquery.fancybox-3.3.5.min.js"></script>\n        <script src="/static/js/jquery.dataTables-1.10.18.min.js"></script>\n        <script src="/static/js/index.js"></script>\n    </body>\n</html>\n'


class TestCommon(unittest.TestCase):
    def test_get_template(self) -> None:
        template = get_template()
        assert template.startswith('<!DOCTYPE html>\n<html lang="en">')
        assert template.endswith("</html>\n")

    def test_markdown_to_html(self) -> None:
        assert markdown_to_html("# Header") == '<h1 id="header">Header</h1>'


class TestGenerateHtml(unittest.TestCase):
    def test_get_mtime(self) -> None:
        mock_stat = MagicMock()
        mock_stat.st_mtime = MOCK_MTIME
        mock_file_path = MagicMock()
        mock_file_path.stat.return_value = mock_stat
        assert get_mtime(file_path=mock_file_path) == MOCK_MTIME

    def test_get_mtime_str(self) -> None:
        mock_stat = MagicMock()
        mock_stat.st_mtime = MOCK_MTIME
        mock_file_path = MagicMock()
        mock_file_path.stat.return_value = mock_stat
        assert get_mtime_str(file_path=mock_file_path) == "2020-04-01 12:00:00"

    def test_get_page_title(self) -> None:
        assert get_page_title("ahernp-com") == "Ahernp com"

    def test_get_page_title_blog_page(self) -> None:
        assert get_page_title("2020-04-01-ahernp-com", blog_page=True) == "Ahernp com"

    @patch("generate_website.get_mtime")
    def test_write_html_page_from_markdown_page(
        self, mock_get_mtime: MagicMock
    ) -> None:
        mock_get_mtime.return_value = MOCK_MTIME

        assert (
            write_html_page_from_markdown(file_path=Path("markdown.md"))
            == "[Markdown](/pages/markdown.html) | 2020-04-01 12:00:00"
        )

    @patch("generate_website.get_mtime")
    def test_write_html_page_from_markdown_blog_page(
        self, mock_get_mtime: MagicMock
    ) -> None:
        mock_get_mtime.return_value = MOCK_MTIME

        assert (
            write_html_page_from_markdown(
                file_path=Path("2020-04-02-markdown.md"), blog_page=True
            )
            == "[Markdown](/pages/blog/2020-04-02-markdown.html) | 2020-04-02"
        )

    @patch("generate_website.get_mtime")
    def test_write_html_page_from_markdown_write(
        self, mock_get_mtime: MagicMock
    ) -> None:
        mock_get_mtime.side_effect = [MOCK_MTIME, MOCK_MTIME, MOCK_MTIME - 1]

        with patch(
            "generate_website.open", mock_open(read_data="# Header")
        ) as mock_file:
            write_html_page_from_markdown(file_path=Path("markdown.md"))

            mock_file.assert_has_calls(
                [
                    call(Path("../site/pages/markdown.html"), "w"),
                    call().write(MOCK_HTML_FILE),
                ],
                any_order=True,
            )

    @patch("generate_website.get_mtime")
    def test_write_html_page_from_markdown_blog_write(
        self, mock_get_mtime: MagicMock
    ) -> None:
        mock_get_mtime.side_effect = [MOCK_MTIME, MOCK_MTIME, MOCK_MTIME - 1]

        with patch(
            "generate_website.open", mock_open(read_data="# Header")
        ) as mock_file:
            write_html_page_from_markdown(
                file_path=Path("2020-04-01-markdown.md"), blog_page=True
            )

            mock_file.assert_has_calls(
                [
                    call(Path("../site/pages/blog/2020-04-01-markdown.html"), "w"),
                    call().write(MOCK_HTML_FILE),
                ],
                any_order=True,
            )


class TestPollFeed(unittest.TestCase):
    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ) -> None:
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
    ) -> None:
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
    ) -> None:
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
    ) -> None:
        mock_feed = {"feed": {"title": FEED_TITLE}, "entries": []}
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_not_called()

    @patch("poll_feeds.logger")
    @patch("poll_feeds.feedparser.parse")
    def test_feed_with_entries(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ) -> None:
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
