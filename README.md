# mathjax2md

A simple and portable utility to convert rendered MathJax HTML into cleanly formatted Markdown.

It is particularly useful for scraping or copying math-heavy pages (such as physics/math notes) and easily migrating them into Markdown editors while preserving the inline (`$...$`) and block (`$$...$$`) math formulas correctly.

## Features

- **MathJax to Markdown**: Restores `<script type="math/tex">` formulas into clean Markdown math equations (`$x=y$` or `$$x=y$$`).
- **Basic HTML formatting support**: Converts standard `<b>`, `<strong>`, `<i>`, `<em>`, and `<h1>` elements into their Markdown equivalents.
- **HTML Comment Passthrough**: Preserves `<!-- comments -->` natively within the Markdown output.

## Installation

You can install this directly for usage, or use [uv](https://github.com/astral-sh/uv) to manage the workspace. 

## Usage (Python API)

```python
from mathjax2md import html_to_markdown

html_input = '<b>Bold text!</b> and some math <script type="math/tex">\\gamma</script>'
markdown_output = html_to_markdown(html_input)

print(markdown_output)
# Output: **Bold text!** and some math $\gamma$
```

## Clipboard Monitor

`mathjax2md` includes a CLI clipboard monitor! 

You can run this program in the background. Whenever you copy an HTML snippet containing MathJax to your clipboard, `mathjax2md` will automatically detect it, convert it to Markdown, and replace your clipboard content with the parsed Markdown! 

### Running the Clipboard Monitor

Ensure that the optional clipboard dependencies are installed, then run:

```bash
uv run mathjax2md-clipboard
```

*Note: On Windows, it uses an event-driven hook via `clipboard-monitor`. On macOS and Linux, it uses a lightweight polling fallback provided by `pyperclip`.*

## Development

- **Install dependencies**:
```bash
uv sync --all-extras
```

- **Run tests**:
```bash
uv run pytest
```

- **Update test snapshots**:
When modifying the parser rules, be sure to update the visual snapshots:
```bash
uv run python tests/update_snapshots.py
uv run pytest
```
