from datetime import UTC, datetime
from pathlib import Path

from common import ROOT_PATH, markdown_to_html, template

MARKDOWN_FILENAME_SUFFIX = ".md"
HTML_FILENAME_SUFFIX = ".html"
PAGES_PATH = ROOT_PATH / "pages"
BLOG_PATH = PAGES_PATH / "blog"
URL_PREFIX = "/pages/"
BLOG_URL_PREFIX = URL_PREFIX + "blog/"
BLOG_NAME_PREFIX_LENGTH = len("yyyy-mm-dd-")


class PageException(Exception):
    pass


class Page:
    markdown_path: Path
    html_path: Path
    html_url: str
    file_name: str
    sitemap_row: str
    blog_archive_row: str = ""

    def __init__(self, markdown_path: Path):
        markdown_file_name = markdown_path.name
        if not markdown_file_name.endswith(MARKDOWN_FILENAME_SUFFIX):
            raise PageException(
                f"Markdown file name does not end '{MARKDOWN_FILENAME_SUFFIX}': %s",
                markdown_file_name,
            )

        file_name_sans_suffix = markdown_file_name[: -len(MARKDOWN_FILENAME_SUFFIX)]
        html_file_name = f"{file_name_sans_suffix}{HTML_FILENAME_SUFFIX}"

        self.markdown_path = markdown_path
        self.markdown_file_updated = get_updated(markdown_path)
        if markdown_path.parent == BLOG_PATH:
            self.html_path = BLOG_PATH / html_file_name
            self.html_url = BLOG_URL_PREFIX + html_file_name
            self.file_name = file_name_sans_suffix[BLOG_NAME_PREFIX_LENGTH:]
            page_date = markdown_file_name[0 : BLOG_NAME_PREFIX_LENGTH - 1]
            self.blog_archive_row = (
                f"[{self.page_title}]({self.html_url}) | {page_date}"
            )
        else:
            self.html_path = PAGES_PATH / html_file_name
            self.html_url = URL_PREFIX + html_file_name
            self.file_name = file_name_sans_suffix
        self.sitemap_row = (
            f"[{self.page_title}]({self.html_url}) | {self.markdown_file_updated}"
        )

    @property
    def page_title(self) -> str:
        return self.file_name.replace("_", " ").replace("-", " ").capitalize()


def get_updated(file_path: Path) -> str:
    return datetime.fromtimestamp(file_path.stat().st_mtime, tz=UTC).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def generate_html(page_title: str, markdown: str, markdown_file_updated: str) -> str:
    context = {
        "page_title": page_title,
        "page_content": markdown_to_html(markdown),
        "page_updated": markdown_file_updated,
    }
    html = template.format(**context)
    return html


def write_file(file_path: Path, content: str) -> None:
    with open(file_path, "w") as outfile:
        outfile.write(content)


def write_html(page: Page) -> None:
    with open(page.markdown_path) as markdown_pagefile:
        page_content = markdown_pagefile.read()

    html = generate_html(
        page_title=page.page_title,
        markdown=page_content,
        markdown_file_updated=page.markdown_file_updated,
    )
    write_file(file_path=page.html_path, content=html)


def write_markdown(page_name: str, markdown: str) -> None:
    markdown_file_path = PAGES_PATH / f"{page_name}{MARKDOWN_FILENAME_SUFFIX}"
    write_file(file_path=markdown_file_path, content=markdown)


def main() -> None:
    pages = []
    for path in BLOG_PATH.iterdir():
        if path.name.endswith(MARKDOWN_FILENAME_SUFFIX):
            pages.append(Page(markdown_path=path))
    blog_archive_rows = [page.blog_archive_row for page in pages]
    markdown = "# Blog\n\nTitle | Published\n----|-----\n" + "\n".join(
        sorted(blog_archive_rows)
    )
    write_markdown(page_name="blog_archive", markdown=markdown)

    for path in PAGES_PATH.iterdir():
        if path.name.endswith(MARKDOWN_FILENAME_SUFFIX):
            pages.append(Page(markdown_path=path))
    sitemap_rows = [page.sitemap_row for page in pages]
    markdown = "# Sitemap\n\nTitle | Updated\n----|-----\n" + "\n".join(
        sorted(sitemap_rows)
    )
    write_markdown(page_name="sitemap", markdown=markdown)

    for page in pages:
        write_html(page=page)


if __name__ == "__main__":
    main()
