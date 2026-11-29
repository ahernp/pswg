# Python Static Website Generator for ahernp.com

Personal Website of Paul Ahern.

Static website with some Javascript widgets. Visit [here](http://ahernp.com/pages/ahernp-com/).

*Maximum functionality for minimum developer effort.*

Tested on Debian 13.

## Setup

1. `git clone https://github.com/ahernp/pswg.git`
1. `python3 -m venv venv`
1. `source venv/bin/activate`
1. `pip install Markdown==3.6 feedparser==6.0.14`
1. `cd site;python -m http.server 8011`

## Usage

1. Update Feedreader feeds with `python poll_feeds.py`
1. Edit markdown files then
1. Update HTML with `python generate_html.py`
