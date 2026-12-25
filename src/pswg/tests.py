import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, call, mock_open, patch

from .common import get_template, markdown_to_html
from .generate_website import (
    BLOG_PATH,
    PAGES_PATH,
    Page,
    generate_html,
    get_updated,
    write_file,
    write_html,
    write_markdown,
)
from .poll_feeds import FeedreaderEntry, main, poll_feed, write_entries, write_feeds

XML_URL = "https://feed.com/rss"
FEED_WINDOW_DAYS = 7
FEED_TITLE = "Feed Title"
TEST_NOW = datetime.now() - timedelta(days=1)
FEED_PUBLISHED = TEST_NOW.strftime("%Y-%m-%d %H:%M:%S")
FEED_PUBLISHED_PARSED = time.struct_time(TEST_NOW.timetuple())
ENTRY_LINK = "https://feed.com/entries/1"
ENTRY_SUMMERY = "Entry summary"
MOCK_MTIME = time.mktime((2020, 4, 1, 12, 0, 0, 0, 0, 0))
MOCK_UPDATED = "2020-04-01 12:00:00"
MARKDOWN_FILE_NAME = "markdown.md"
MARKDOWN_PAGE_TITLE = "Markdown"
MOCK_FEEDS_CSV = """Name|Type|Home URL|Feed URL
Feed name|History|https://feed.com|https://feed.com/rss/"""
MOCK_FEED_ENTRY = FeedreaderEntry(
    feed_title="Feed title",
    published_datetime=TEST_NOW,
    published=MOCK_UPDATED,
    link="https://feed.com/entry/1",
    summary="Mock feed entry",
)


class TestCommon(unittest.TestCase):
    def test_get_template(self) -> None:
        template = get_template()
        assert template.startswith('<!DOCTYPE html>\n<html lang="en">')
        assert template.endswith("</html>\n")

    def test_markdown_to_html(self) -> None:
        assert markdown_to_html("# Header") == '<h1 id="header">Header</h1>'


class TestGenerateWebsite(unittest.TestCase):
    @patch("pswg.generate_website.get_updated")
    def test_page(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        page = Page(markdown_path=PAGES_PATH / "page.md")
        assert page.markdown_path == PAGES_PATH / "page.md"
        assert page.html_path == PAGES_PATH / "page.html"
        assert page.html_url == "/pages/page.html"
        assert page.file_name == "page"
        assert page.sitemap_row == "[Page](/pages/page.html) | 2020-04-01 12:00:00"
        assert page.blog_archive_row == ""

    @patch("pswg.generate_website.get_updated")
    def test_blog_page(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        blog_page = Page(markdown_path=BLOG_PATH / "2020-04-01-page.md")
        assert blog_page.markdown_path == BLOG_PATH / "2020-04-01-page.md"
        assert blog_page.html_path == BLOG_PATH / "2020-04-01-page.html"
        assert blog_page.html_url == "/pages/blog/2020-04-01-page.html"
        assert blog_page.file_name == "page"
        assert (
            blog_page.sitemap_row
            == "[Page](/pages/blog/2020-04-01-page.html) | 2020-04-01 12:00:00"
        )
        assert (
            blog_page.blog_archive_row
            == "[Page](/pages/blog/2020-04-01-page.html) | 2020-04-01"
        )

    def test_get_updated(self) -> None:
        mock_stat = MagicMock()
        mock_stat.st_mtime = MOCK_MTIME
        mock_file_path = MagicMock()
        mock_file_path.stat.return_value = mock_stat
        assert get_updated(file_path=mock_file_path) == MOCK_UPDATED

    @patch("pswg.generate_website.get_updated")
    def test_get_page_title(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        page = Page(markdown_path=PAGES_PATH / "blog-archive.md")
        assert page.page_title == "Blog Archive"

    @patch("pswg.generate_website.get_updated")
    def test_get_page_title_homepage(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        page = Page(markdown_path=PAGES_PATH / "ahernp-com.md")
        assert page.page_title == "ahernp.com"

    @patch("pswg.generate_website.get_updated")
    def test_get_page_title_blog_page(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        blog_page = Page(markdown_path=BLOG_PATH / "2020-04-01-blog-page.md")
        assert blog_page.page_title == "Blog Page"

    def test_generate_html(self) -> None:
        html = generate_html(
            page_title=MARKDOWN_PAGE_TITLE,
            markdown="# Header",
            page_updated=MOCK_UPDATED,
        )

        assert f"<title>{MARKDOWN_PAGE_TITLE}</title>" in html
        assert '<h1 id="header">Header</h1>' in html
        assert f"<p>Updated: {MOCK_UPDATED}</p>" in html

    def test_write_file(self) -> None:
        with patch(
            "pswg.generate_website.open", mock_open(read_data="# Header")
        ) as mock_file:
            write_file(file_path=Path("file-path"), content="file-content")

            mock_file.assert_called_once_with(Path("file-path"), "w")

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 1
            assert len(write_calls[0].args) == 1

            content = write_calls[0].args[0]

            assert content == "file-content"

    @patch("pswg.generate_website.get_updated")
    def test_write_html(self, mock_get_updated: MagicMock) -> None:
        mock_get_updated.return_value = MOCK_UPDATED
        page = Page(markdown_path=Path(MARKDOWN_FILE_NAME))

        with patch(
            "pswg.generate_website.open", mock_open(read_data="# Header")
        ) as mock_file:
            write_html(page=page)

            mock_file.assert_has_calls(
                [
                    call(Path("site/pages/markdown.html"), "w"),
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

    @patch("pswg.generate_website.write_file")
    def test_write_map(self, mock_write_file: MagicMock) -> None:

        write_markdown(page_name="page-name", markdown="# Header")

        mock_write_file.assert_called_once_with(
            file_path=Path("site/pages/page-name.md"), content="# Header"
        )


class TestPollFeeds(unittest.TestCase):
    @patch("pswg.poll_feeds.logger")
    @patch("pswg.poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ) -> None:
        mock_feedparser_parse.return_value = {}

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        assert len(mock_logger.warning.call_args_list) == 1
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(f"Key feed missing for {XML_URL}")

    @patch("pswg.poll_feeds.logger")
    @patch("pswg.poll_feeds.feedparser.parse")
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

    @patch("pswg.poll_feeds.logger")
    @patch("pswg.poll_feeds.feedparser.parse")
    def test_feed_missing_attr_feed_title(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ) -> None:
        mock_feed = {"feed": {}, "entries": []}
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_called_once()
        mock_logger.warning.assert_called_once_with(f"Feed title missing for {XML_URL}")

    @patch("pswg.poll_feeds.logger")
    @patch("pswg.poll_feeds.feedparser.parse")
    def test_feed_no_entries(
        self, mock_feedparser_parse: MagicMock, mock_logger: MagicMock
    ) -> None:
        mock_feed = {"feed": {"title": FEED_TITLE}, "entries": []}
        mock_feedparser_parse.return_value = mock_feed

        feeds = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert feeds == []
        mock_logger.warning.assert_not_called()

    @patch("pswg.poll_feeds.logger")
    @patch("pswg.poll_feeds.feedparser.parse")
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

        entries = poll_feed(xml_url=XML_URL, days=FEED_WINDOW_DAYS)

        assert len(entries) == 1

        entry = entries[0]

        assert isinstance(entry, FeedreaderEntry)
        assert entry.feed_title == FEED_TITLE
        assert entry.published == FEED_PUBLISHED
        assert entry.published_datetime == datetime.fromtimestamp(
            time.mktime(FEED_PUBLISHED_PARSED)
        )
        assert entry.link == ENTRY_LINK
        assert entry.summary == ENTRY_SUMMERY

        mock_logger.warning.assert_not_called()

    def test_write_entries(self) -> None:
        with patch("pswg.poll_feeds.open", mock_open()) as mock_file:
            write_entries(markdown="# Header")

            mock_file.assert_has_calls(
                [
                    call(Path("site/feedreader/feedreader.html"), "w"),
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 2
            assert len(write_calls[0].args) == 1
            assert write_calls[0].args == ("# Header",)
            assert len(write_calls[1].args) == 1

            html = write_calls[1].args[0]

            assert "<title>Feedreader</title>" in html
            assert '<h1 id="header">Header</h1>' in html

    def test_write_feeds(self) -> None:
        with patch("pswg.poll_feeds.open", mock_open()) as mock_file:
            write_feeds(
                feeds=[
                    {
                        "Name": "Feed name",
                        "Home URL": "home-url",
                        "Type": "type",
                        "Feed URL": "feed-url",
                    }
                ]
            )

            mock_file.assert_has_calls(
                [
                    call(Path("site/feedreader/feeds.md"), "w"),
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 2
            assert len(write_calls[0].args) == 1

            markdown = write_calls[0].args[0]

            assert "[Feed name](home-url) | type | [feed-url](feed-url)" in markdown
            assert len(write_calls[1].args) == 1

            html = write_calls[1].args[0]

            assert "<title>Feedreader feeds</title>" in html
            assert '<a href="home-url">Feed name</a>' in html

    @patch("pswg.poll_feeds.poll_feed")
    @patch("pswg.poll_feeds.logger")
    def test_main(self, mock_logger: MagicMock, mock_poll_feed: MagicMock) -> None:
        mock_poll_feed.return_value = [MOCK_FEED_ENTRY]
        with patch(
            "pswg.poll_feeds.open", mock_open(read_data=MOCK_FEEDS_CSV)
        ) as mock_file:
            main(days=FEED_WINDOW_DAYS, feeds_html=False)

            mock_logger.info.assert_called_once()
            mock_logger.info.assert_called_once_with(
                "Polling (1/1) https://feed.com/rss/ (Feed name)"
            )
            mock_file.assert_has_calls(
                [
                    call(Path("src") / "feeds.csv", mode="r"),
                    call(Path("site/feedreader/feedreader.md"), "w"),
                    call(Path("site/feedreader/feedreader.html"), "w"),
                ],
                any_order=True,
            )

            write_calls = [
                mock_call
                for mock_call in mock_file.mock_calls
                if str(mock_call).startswith("call().write(")
            ]

            assert len(write_calls) == 2
            assert len(write_calls[0].args) == 1

            markdown = write_calls[0].args[0]

            assert (
                markdown
                == "# Feedreader\n\n**Feed title** (2020-04-01 12:00:00)\n[https://feed.com/entry/1](https://feed.com/entry/1)\nMock feed entry"
            )
            assert len(write_calls[1].args) == 1

            html = write_calls[1].args[0]

            assert "<title>Feedreader</title>" in html
            assert '<h1 id="feedreader">Feedreader</h1>' in html


if __name__ == "__main__":
    unittest.main()
