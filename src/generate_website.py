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


def get_mtime(file_path: Path) -> float:
    return file_path.stat().st_mtime


def get_mtime_str(file_path: Path) -> str:
    return datetime.fromtimestamp(get_mtime(file_path), tz=UTC).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def get_page_title(file_name_sans_suffix: str, blog_page: bool = False) -> str:
    file_name = (
        file_name_sans_suffix[BLOG_NAME_PREFIX_LENGTH:]
        if blog_page is True
        else file_name_sans_suffix
    )
    return file_name.replace("-", " ").capitalize()


def write_html_page_from_markdown(
    file_path: Path, all: bool = False, blog_page: bool = False
) -> str:
    """
    If markdown file is newer than HTML file then read markdown content and
    generate HTML from it. Write HTML file. Return markdown string for use in
    site map or blog archive.
    """
    markdown_file_name = file_path.name
    file_name_sans_suffix = markdown_file_name[: -len(MARKDOWN_FILENAME_SUFFIX)]
    html_file_name = f"{file_name_sans_suffix}{HTML_FILENAME_SUFFIX}"
    page_title = get_page_title(
        file_name_sans_suffix=file_name_sans_suffix, blog_page=blog_page
    )
    if blog_page is True:
        html_file_path = BLOG_PATH / html_file_name
        html_url = BLOG_URL_PREFIX + html_file_name
    else:
        html_file_path = PAGES_PATH / html_file_name
        html_url = URL_PREFIX + html_file_name
    markdown_file_updated = get_mtime_str(file_path)

    if all is True or get_mtime(file_path) > get_mtime(html_file_path):
        with open(file_path) as md_pagefile:
            page_content = md_pagefile.read()

        context = {
            "page_title": page_title,
            "page_content": markdown_to_html(page_content),
            "page_updated": markdown_file_updated,
        }
        html = template.format(**context)
        with open(html_file_path, "w") as outfile:
            outfile.write(html)

    if blog_page is True:
        page_date = markdown_file_name[0 : BLOG_NAME_PREFIX_LENGTH - 1]
        return f"[{page_title}]({html_url}) | {page_date}"
    else:
        return f"[{page_title}]({html_url}) | {markdown_file_updated}"


def write_map(title: str, page_name: str, markdown: str) -> None:
    md_file_path = PAGES_PATH / f"{page_name}{MARKDOWN_FILENAME_SUFFIX}"
    with open(md_file_path, "w") as outfile:
        outfile.write(markdown)
    context = {
        "page_title": title,
        "page_content": markdown_to_html(markdown),
        "page_updated": get_mtime_str(md_file_path),
    }
    html = template.format(**context)
    html_file_path = PAGES_PATH / f"{page_name}{HTML_FILENAME_SUFFIX}"
    with open(html_file_path, "w") as outfile:
        outfile.write(html)


def main(all: bool = False) -> None:
    sitemap_rows = [
        write_html_page_from_markdown(file_path, all=all)
        for file_path in PAGES_PATH.iterdir()
        if file_path.suffix == MARKDOWN_FILENAME_SUFFIX
    ]
    sitemap_rows = [row for row in sitemap_rows if row != ""]
    sitemap_rows.sort()
    blog_archive_rows = [
        write_html_page_from_markdown(file_path, all=all, blog_page=True)
        for file_path in BLOG_PATH.iterdir()
        if file_path.suffix == MARKDOWN_FILENAME_SUFFIX
    ]
    blog_archive_rows = [row for row in blog_archive_rows if row != ""]
    blog_archive_rows.sort()

    markdown = "# Blog\n\nTitle | Published\n----|-----\n" + "\n".join(
        blog_archive_rows
    )
    write_map(title="Blog archive", page_name="blog_archive", markdown=markdown)
    markdown = "# Sitemap\n\nTitle | Updated\n----|-----\n" + "\n".join(sitemap_rows)
    write_map(title="Sitemap", page_name="sitemap", markdown=markdown)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", help="Regenerate all HTML files", action="store_true")
    args = parser.parse_args()
    main(all=args.all)
