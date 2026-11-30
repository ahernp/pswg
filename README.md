# Python Static Website Generator for ahernp.com

Personal Website of Paul Ahern.

Static website with some Javascript widgets. Visit [here](http://ahernp.com).

*Maximum functionality for minimum developer effort.*

Tested on Debian 13.

## Setup

1. `git clone https://github.com/ahernp/pswg.git`
1. `uv sync`
1. `pip install Markdown==3.6 feedparser==6.0.14`
1. `cd site;uv run -m http.server 8011`

## Usage

1. Update Feedreader feeds with `uv run poll_feeds.py`
1. Edit markdown files then update HTML with `uv run generate_html.py`
