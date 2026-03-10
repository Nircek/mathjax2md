from __future__ import annotations

import html as _html
from html.parser import HTMLParser
from typing import List


class _MathJaxHTMLToMarkdownParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: List[str] = []
        self._current_paragraph: List[str] = []
        self._in_bold = 0
        self._in_italic = 0
        self._in_heading_level: int | None = None
        self._in_math_script = False
        # Depth counter and stack for regions that contain MathJax-rendered
        # visual HTML that we want to ignore, keeping only the LaTeX from
        # <script> tags.
        self._skip_text_depth = 0
        self._skip_text_stack: List[bool] = []
        # Track tags whose start/end markup should be suppressed while still
        # processing their contents (e.g. outer filter containers).
        self._suppress_tag_stack: List[bool] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[override]
        attrs_dict = dict(attrs)

        if tag in {"b", "strong"}:
            self._in_bold += 1
        elif tag in {"i", "em"}:
            self._in_italic += 1
        elif tag in {"h1"}:
            self._flush_paragraph()
            self._in_heading_level = 1
        elif tag == "p":
            self._flush_paragraph()
        elif tag == "script":
            if attrs_dict.get("type") == "math/tex":
                self._in_math_script = True

        # Many MathJax renderers wrap the visual math and assistive markup in
        # elements whose classes start with "MathJax"/"MJX" or are exactly
        # "math". Text and raw HTML tags inside those containers is usually a
        # textual representation of the same formula that will also appear in
        # the <script type="math/tex"> block, so we skip it to avoid
        # duplicates. Containers like "nolink" around MathJax are also
        # ignored. The outer "filter_mathjaxloader_equation" wrapper, on the
        # other hand, should have its tag suppressed but its content kept.
        class_attr = (attrs_dict.get("class") or "").strip()
        class_tokens = class_attr.split() if class_attr else []
        skip_here = any(
            token == "math"
            or token == "nolink"
            or token == "MJX_Assistive_MathML"
            or token.startswith("MathJax")
            or token.startswith("MJX")
            for token in class_tokens
        )
        self._skip_text_stack.append(skip_here)
        if skip_here:
            self._skip_text_depth += 1

        # Suppress the outer MathJax loader container tags but keep their
        # contents (which include normal text and inner MathJax markup).
        suppress_here = "filter_mathjaxloader_equation" in class_tokens
        self._suppress_tag_stack.append(suppress_here)

        handled_tags = {"b", "strong", "i", "em", "h1", "p", "script"}
        # For all tags we don't specially convert (anything other than the
        # handled structural/formatting tags and MathJax-related elements),
        # keep their HTML markup so they pass through to the Markdown, unless
        # this particular tag has been marked as suppressed.
        suppress_here = (
            self._suppress_tag_stack[-1] if self._suppress_tag_stack else False
        )
        if (
            tag not in handled_tags
            and not self._in_math_script
            and self._skip_text_depth == 0
            and not suppress_here
        ):
            attr_str = "".join(
                f' {name}="{_html.escape(value, quote=True)}"'
                if value is not None
                else f" {name}"
                for name, value in attrs
            )
            self._current_paragraph.append(f"<{tag}{attr_str}>")

    def handle_endtag(self, tag: str) -> None:  # type: ignore[override]
        if tag in {"b", "strong"} and self._in_bold:
            self._in_bold -= 1
        elif tag in {"i", "em"} and self._in_italic:
            self._in_italic -= 1
        elif tag == "h1":
            if self._in_heading_level == 1:
                self._flush_paragraph()
            self._in_heading_level = None
        elif tag == "p":
            self._flush_paragraph()
        elif tag == "script" and self._in_math_script:
            self._in_math_script = False
        handled_tags = {"b", "strong", "i", "em", "h1", "p", "script"}
        # Close passthrough tags with their HTML markup if we didn't handle
        # them specially above.
        suppress_here = (
            self._suppress_tag_stack.pop() if self._suppress_tag_stack else False
        )
        if (
            tag not in handled_tags
            and not self._in_math_script
            and self._skip_text_depth == 0
            and not suppress_here
        ):
            self._current_paragraph.append(f"</{tag}>")
        # Balance the skip-text depth for MathJax containers using the stack.
        if self._skip_text_stack:
            skip_here = self._skip_text_stack.pop()
            if skip_here and self._skip_text_depth:
                self._skip_text_depth -= 1

    def handle_data(self, data: str) -> None:  # type: ignore[override]
        # Preserve original spacing inside text nodes to avoid
        # introducing extra spaces around inline tags when we join.
        text = data
        if not text.strip():
            return

        if self._in_math_script:
            self._current_paragraph.append(f"${text.strip()}$")
            return

        # Ignore visual/assistive MathJax HTML; we only want the LaTeX from
        # the <script> blocks.
        if self._skip_text_depth:
            return

        if self._in_heading_level == 1:
            prefix = "# "
            self._chunks.append(f"{prefix}{text}")
            self._chunks.append("")  # blank line after heading
            return

        if self._in_bold:
            text = f"**{text}**"
        if self._in_italic:
            text = f"*{text}*"

        self._current_paragraph.append(text)

    def handle_comment(self, data: str) -> None:  # type: ignore[override]
        """
        Pass through HTML comments to the generated Markdown.
        """
        self._current_paragraph.append(f"<!--{data}-->")

    def _flush_paragraph(self) -> None:
        if self._current_paragraph:
            paragraph = "".join(self._current_paragraph).strip()
            if paragraph:
                self._chunks.append(paragraph)
            self._current_paragraph = []

    def get_markdown(self) -> str:
        self._flush_paragraph()
        # Remove any leading/trailing blank lines
        lines = [line.rstrip() for line in self._chunks]
        # Ensure there is at most one blank line between blocks
        normalized: List[str] = []
        previous_blank = False
        for line in lines:
            is_blank = not line
            if is_blank and previous_blank:
                continue
            normalized.append(line)
            previous_blank = is_blank
        # Convert math-only paragraphs ($...$ on their own line) to block math
        # $$...$$ for nicer Markdown rendering.
        for i, line in enumerate(normalized):
            stripped = line.strip()
            if (
                stripped.startswith("$")
                and stripped.endswith("$")
                and len(stripped) >= 2
                and stripped.count("$") == 2
            ):
                inner = stripped[1:-1].strip()
                normalized[i] = f"$$ {inner} $$"
        # Drop a trailing closing tag for the outer MathJax loader span if it
        # survived, since we never emit its opening tag.
        if normalized and normalized[-1].strip() == "</span>":
            normalized.pop()
        return "\n".join(normalized).strip()


def html_to_markdown(html: str) -> str:
    """
    Convert MathJax-rendered HTML into a simple Markdown representation.

    This function focuses on:
    - Converting <b>/<strong> to **bold**
    - Converting <i>/<em> to *italic*
    - Converting <h1> to a Markdown level-1 heading
    - Converting MathJax <script type="math/tex"> blocks to inline $...$ math
    - Keeping plain text paragraphs
    """
    parser = _MathJaxHTMLToMarkdownParser()
    parser.feed(html)
    parser.close()
    return parser.get_markdown()
