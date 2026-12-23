import argparse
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
    map_row: str

    def __init__(self, markdown_path: Path):
        markdown_file_name = markdown_path.name
        if not markdown_file_name.endswith(MARKDOWN_FILENAME_SUFFIX):
            raise PageException(
                "Markdown file name does not end '.md': %s", markdown_file_name
            )

        file_name_sans_suffix = markdown_file_name[: -len(MARKDOWN_FILENAME_SUFFIX)]
        html_file_name = f"{file_name_sans_suffix}{HTML_FILENAME_SUFFIX}"

        self.markdown_path = markdown_path
        self.markdown_file_updated = get_mtime_str(markdown_path)
        if markdown_path.parent == BLOG_PATH:
            self.html_path = BLOG_PATH / html_file_name
            self.html_url = BLOG_URL_PREFIX + html_file_name
            self.file_name = file_name_sans_suffix[BLOG_NAME_PREFIX_LENGTH:]
            page_date = markdown_file_name[0 : BLOG_NAME_PREFIX_LENGTH - 1]
            self.map_row = f"[{self.page_title}]({self.html_url}) | {page_date}"
        else:
            self.html_path = PAGES_PATH / html_file_name
            self.html_url = URL_PREFIX + html_file_name
            self.file_name = file_name_sans_suffix
            self.map_row = (
                f"[{self.page_title}]({self.html_url}) | {self.markdown_file_updated}"
            )

        # if not self.html_path.exists():
        #     raise pageexception("html file does not exist: %s", self.html_path)

    @property
    def page_title(self) -> str:
        return self.file_name.replace("_", " ").replace("-", " ").capitalize()

    @property
    def markdown_newer_than_html(self) -> bool:
        return get_mtime(self.markdown_path) > get_mtime(self.html_path)


def get_mtime(file_path: Path) -> float:
    return file_path.stat().st_mtime


def get_mtime_str(file_path: Path) -> str:
    return datetime.fromtimestamp(get_mtime(file_path), tz=UTC).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def generate_html_from_markdown(
    page_title: str, markdown: str, markdown_file_updated: str
) -> str:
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


def write_html(page: Page, all: bool = False) -> None:
    if all is True or page.markdown_newer_than_html is True:
        with open(page.markdown_path) as markdown_pagefile:
            page_content = markdown_pagefile.read()

        html = generate_html_from_markdown(
            page_title=page.page_title,
            markdown=page_content,
            markdown_file_updated=page.markdown_file_updated,
        )
        write_file(file_path=page.html_path, content=html)


def write_markdown(page_name: str, markdown: str) -> None:
    markdown_file_path = PAGES_PATH / f"{page_name}{MARKDOWN_FILENAME_SUFFIX}"
    write_file(file_path=markdown_file_path, content=markdown)


def main(all: bool = False) -> None:
    pages = []
    for path in BLOG_PATH.iterdir():
        if path.name.endswith(MARKDOWN_FILENAME_SUFFIX):
            pages.append(Page(markdown_path=path))
    blog_rows = [page.map_row for page in pages]
    blog_rows.sort()
    markdown = "# Blog\n\nTitle | Published\n----|-----\n" + "\n".join(blog_rows)
    write_markdown(page_name="blog_archive", markdown=markdown)

    for path in PAGES_PATH.iterdir():
        if path.name.endswith(MARKDOWN_FILENAME_SUFFIX):
            pages.append(Page(markdown_path=path))
    sitemap_rows = [page.map_row for page in pages]
    sitemap_rows.sort()
    markdown = "# Sitemap\n\nTitle | Updated\n----|-----\n" + "\n".join(sitemap_rows)
    write_markdown(page_name="sitemap", markdown=markdown)

    for page in pages:
        write_html(page=page, all=all)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", help="Regenerate all HTML files", action="store_true")
    args = parser.parse_args()
    main(all=args.all)
