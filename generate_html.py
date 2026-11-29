import argparse
from datetime import datetime, UTC

from pathlib import Path

from common import markdown_to_html, template, ROOT_PATH


PAGES_PATH = ROOT_PATH / "pages"
BLOG_PATH = PAGES_PATH / "blog"
URL_PREFIX = "/pages/"
BLOG_URL_PREFIX = URL_PREFIX + "blog/"


def get_time_metadata(file_path: Path):
    return datetime.fromtimestamp(file_path.stat().st_mtime, tz=UTC).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def generate_html(file_path: Path, all: bool, blog_page: bool = False):
    if file_path.suffix == ".md":
        md_file_name = file_path.name
        page_name = md_file_name[:-3]
        html_file_name = f"{page_name}.html"
        if blog_page is True:
            page_title = page_name[11:].replace("-", " ").capitalize()
            html_file_path = BLOG_PATH / html_file_name
            html_url = BLOG_URL_PREFIX + html_file_name
        else:
            page_title = page_name.replace("-", " ").capitalize()
            html_file_path = PAGES_PATH / html_file_name
            html_url = URL_PREFIX + html_file_name
        md_file_updated = get_time_metadata(file_path)

        if datetime.fromtimestamp(
            file_path.stat().st_mtime, tz=UTC
        ) > datetime.fromtimestamp(html_file_path.stat().st_mtime, tz=UTC):
            with open(file_path) as md_pagefile:
                page_content = md_pagefile.read()

            context = {
                "page_title": page_title,
                "page_content": markdown_to_html(page_content),
                "page_updated": md_file_updated,
            }
            html = template.format(**context)
            with open(html_file_path, "w") as outfile:
                outfile.write(html)

        if blog_page is True:
            return f"[{page_title}]({html_url}) | {page_name[0:10]}"
        else:
            return f"[{page_title}]({html_url}) | {md_file_updated}"


def write_map(title: str, page_name: str, markdown: str):
    md_file_path = PAGES_PATH / f"{page_name}.md"
    with open(md_file_path, "w") as outfile:
        outfile.write(markdown)
    context = {
        "page_title": title,
        "page_content": markdown_to_html(markdown),
        "page_updated": get_time_metadata(md_file_path),
    }
    html = template.format(**context)
    html_file_path = PAGES_PATH / f"{page_name}.html"
    with open(html_file_path, "w") as outfile:
        outfile.write(html)


def main(all: bool):
    sitemap_rows = [
        generate_html(file_path, all=all) for file_path in PAGES_PATH.iterdir()
    ]
    sitemap_rows = [row for row in sitemap_rows if row is not None]
    blog_archive_rows = [
        generate_html(file_path, all=all, blog_page=True)
        for file_path in BLOG_PATH.iterdir()
    ]
    blog_archive_rows = [row for row in blog_archive_rows if row is not None]

    blog_archive_rows.sort()
    markdown = "# Blog\n\nTitle | Published\n----|-----\n" + "\n".join(
        blog_archive_rows
    )
    write_map(title="Blog_archive", page_name="blog_archive", markdown=markdown)
    sitemap_rows.sort()
    markdown = "# Sitemap\n\nTitle | Updated\n----|-----\n" + "\n".join(sitemap_rows)
    write_map(title="Sitemap", page_name="sitemap", markdown=markdown)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="PROG", formatter_class=argparse.MetavarTypeHelpFormatter
    )
    parser.add_argument(
        "--all", default=False, type=bool, help="Regenerate all HTML files"
    )
    args = parser.parse_args()
    main(all=args.all)
