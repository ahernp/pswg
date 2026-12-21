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


def generate_html_from_markdown(title: str, markdown: str, updated: str) -> str:
    context = {
        "page_title": title,
        "page_content": markdown_to_html(markdown),
        "page_updated": updated,
    }
    html = template.format(**context)
    return html


def write_file(file_path: Path, content: str) -> None:
    with open(file_path, "w") as outfile:
        outfile.write(content)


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

        html = generate_html_from_markdown(
            title=page_title, markdown=page_content, updated=markdown_file_updated
        )
        write_file(file_path=html_file_path, content=html)

    if blog_page is True:
        page_date = markdown_file_name[0 : BLOG_NAME_PREFIX_LENGTH - 1]
        return f"[{page_title}]({html_url}) | {page_date}"
    else:
        return f"[{page_title}]({html_url}) | {markdown_file_updated}"


def write_map(title: str, page_name: str, markdown: str) -> None:
    markdown_file_path = PAGES_PATH / f"{page_name}{MARKDOWN_FILENAME_SUFFIX}"
    write_file(file_path=markdown_file_path, content=markdown)
    html = generate_html_from_markdown(
        title=title, markdown=markdown, updated=get_mtime_str(markdown_file_path)
    )
    html_file_path = PAGES_PATH / f"{page_name}{HTML_FILENAME_SUFFIX}"
    write_file(file_path=html_file_path, content=html)


def generate_map_rows(root: Path, all: bool, blog: bool = False) -> list[str]:
    map_rows = [
        write_html_page_from_markdown(file_path, all=all, blog_page=blog)
        for file_path in root.iterdir()
        if file_path.suffix == MARKDOWN_FILENAME_SUFFIX
    ]
    map_rows = [row for row in map_rows if row != ""]
    map_rows.sort()
    return map_rows


def main(all: bool = False) -> None:
    blog_rows = generate_map_rows(root=BLOG_PATH, all=all, blog=True)
    markdown = "# Blog\n\nTitle | Published\n----|-----\n" + "\n".join(blog_rows)
    write_map(title="Blog archive", page_name="blog_archive", markdown=markdown)

    sitemap_rows = generate_map_rows(root=PAGES_PATH, all=all)
    markdown = "# Sitemap\n\nTitle | Updated\n----|-----\n" + "\n".join(sitemap_rows)
    write_map(title="Sitemap", page_name="sitemap", markdown=markdown)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", help="Regenerate all HTML files", action="store_true")
    args = parser.parse_args()
    main(all=args.all)
