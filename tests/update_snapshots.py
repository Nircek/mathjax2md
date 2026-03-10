import sys
from pathlib import Path

# Add project root to sys.path so we can import mathjax2md directly
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from mathjax2md import html_to_markdown

tests_dir = Path(__file__).parent
for html_file in tests_dir.glob("*.html"):
    md_file = html_file.with_suffix(".md")
    html = html_file.read_text(encoding="utf-8")
    actual_md = html_to_markdown(html)
    print(f"Updating {md_file.name}")
    md_file.write_text(actual_md + "\n", encoding="utf-8")
