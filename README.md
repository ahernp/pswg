# Python Static Website Generator for ahernp.com

Personal Website of Paul Ahern.

Static website with some Javascript widgets. Visit [here](http://ahernp.com).

*Maximum functionality for minimum developer effort.*

Tested on Debian 13.

## Setup

1. `curl -LsSf https://astral.sh/uv/install.sh | sh` Install `uv`.
1. `git clone https://github.com/ahernp/pswg.git`
1. `cd pswg;uv run --directory site -m http.server 8011`

## Usage

In project root directory (`pswg`):

1. Update Feedreader feeds with `uv run poll`
1. Edit markdown files then update HTML with `uv run generate`
