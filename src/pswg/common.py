from pathlib import Path

import markdown

BASE_TEMPLATE = Path("src") / "template.html"
MARKDOWN_EXTENSIONS = ["extra", "tables", "toc"]
ROOT_PATH = Path("..") / ".." / "site"


def get_template() -> str:
    with open(BASE_TEMPLATE) as templatefile:
        return templatefile.read()


template = get_template()


def markdown_to_html(content: str) -> str:
    return markdown.markdown(content, extensions=MARKDOWN_EXTENSIONS, safe_mode=False)
