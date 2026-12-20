import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, call, mock_open, patch

from common import get_template, markdown_to_html
from generate_website import (
    generate_html_from_markdown,
    get_mtime,
    get_mtime_str,
    get_page_title,
    write_file,
    write_html_page_from_markdown,
    write_map,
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
MARKDOWN_FILE_NAME = "markdown.md"
MARKDOWN_PAGE_TITLE = "Markdown"


class TestCommon(unittest.TestCase):
    def test_get_template(self) -> None:
        template = get_template()
        assert template.startswith('<!DOCTYPE html>\n<html lang="en">')
        assert template.endswith("</html>\n")

    def test_markdown_to_html(self) -> None:
        assert markdown_to_html("# Header") == '<h1 id="header">Header</h1>'


class TestGenerateWebsite(unittest.TestCase):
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

    def test_generate_html_from_markdown(self) -> None:
        html = generate_html_from_markdown(
            title=MARKDOWN_PAGE_TITLE,
            markdown="# Header",
            updated="2020-04-01 12:00:00",
        )

        assert f"<title>{MARKDOWN_PAGE_TITLE}</title>" in html
        assert '<h1 id="header">Header</h1>' in html
        assert "<p>Updated: 2020-04-01 12:00:00</p>" in html

    def test_write_file(self) -> None:
        with patch(
            "generate_website.open", mock_open(read_data="# Header")
        ) as mock_file:
            write_file(file_path=Path("file-path"), content="file-content")

            mock_file.assert_has_calls(
                [
                    call(Path("file-path"), "w"),
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 1
            assert len(write_calls[0].args) == 1

            content = write_calls[0].args[0]

            assert content == "file-content"

    @patch("generate_website.get_mtime")
    def test_write_html_page_from_markdown_page(
        self, mock_get_mtime: MagicMock
    ) -> None:
        mock_get_mtime.return_value = MOCK_MTIME

        assert (
            write_html_page_from_markdown(file_path=Path(MARKDOWN_FILE_NAME))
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
            write_html_page_from_markdown(file_path=Path(MARKDOWN_FILE_NAME))

            mock_file.assert_has_calls(
                [
                    call(Path("../site/pages/markdown.html"), "w"),
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 1
            assert len(write_calls[0].args) == 1

            html = write_calls[0].args[0]

            assert f"<title>{MARKDOWN_PAGE_TITLE}</title>" in html
            assert '<h1 id="header">Header</h1>' in html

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
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 1
            assert len(write_calls[0].args) == 1

            html = write_calls[0].args[0]

            assert f"<title>{MARKDOWN_PAGE_TITLE}</title>" in html
            assert '<h1 id="header">Header</h1>' in html

    @patch("generate_website.write_file")
    @patch("generate_website.get_mtime_str")
    @patch("generate_website.generate_html_from_markdown")
    def test_write_map(
        self,
        mock_generate_html_from_markdown: MagicMock,
        mock_get_mtime_str: MagicMock,
        mock_write_file: MagicMock,
    ) -> None:
        mock_get_mtime_str.return_value = "updated-time"
        mock_generate_html_from_markdown.return_value = "<html></html>"

        write_map(title="Map", page_name="page-name", markdown="# Header")

        mock_get_mtime_str.assert_called_once_with(Path("../site/pages/page-name.md"))
        mock_generate_html_from_markdown.assert_called_once_with(
            title="Map", markdown="# Header", updated="updated-time"
        )
        mock_write_file.assert_has_calls(
            [
                call(file_path=Path("../site/pages/page-name.md"), content="# Header"),
                call(
                    file_path=Path("../site/pages/page-name.html"),
                    content="<html></html>",
                ),
            ]
        )


class TestPollFeeds(unittest.TestCase):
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
