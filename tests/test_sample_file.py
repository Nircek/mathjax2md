import pytest
from pathlib import Path

from mathjax2md import html_to_markdown


def _html_md_pairs():
    tests_dir = Path(__file__).parent
    for html_file in tests_dir.glob("*.html"):
        md_file = html_file.with_suffix(".md")
        if md_file.exists():
            yield html_file, md_file


@pytest.mark.parametrize("html_file, md_file", list(_html_md_pairs()))
def test_all_html_files_match_markdown_snapshots(html_file, md_file):
    """
    For every .html file in this directory that has a matching .md file,
    ensure the converter output matches the expected Markdown exactly.
    """
    html = html_file.read_text(encoding="utf-8")
    expected_md = md_file.read_text(encoding="utf-8").rstrip("\n")
    actual_md = html_to_markdown(html)
    assert (
        actual_md == expected_md
    ), f"Markdown for {html_file.name} did not match {md_file.name}"

