from mathjax2md import html_to_markdown


def test_bold_tag_is_converted():
    html = "<p>This is <b>bold</b> text.</p>"
    md = html_to_markdown(html)
    assert "This is **bold** text." == md


def test_strong_tag_is_converted():
    html = "<p>This is <strong>strong</strong> text.</p>"
    md = html_to_markdown(html)
    assert "This is **strong** text." == md


def test_italic_tag_is_converted():
    html = "<p>This is <i>italic</i> text.</p>"
    md = html_to_markdown(html)
    assert "This is *italic* text." == md


def test_em_tag_is_converted():
    html = "<p>This is <em>emphasis</em> text.</p>"
    md = html_to_markdown(html)
    assert "This is *emphasis* text." == md


def test_h1_is_converted_to_markdown_heading():
    html = "<h1>Title</h1><p>Paragraph.</p>"
    md = html_to_markdown(html)
    assert md.splitlines()[0] == "# Title"
    assert "Paragraph." in md


def test_unknown_inline_tags_pass_through():
    html = '<p>Text <a href="https://example.com">link</a> <sup>1</sup></p>'
    md = html_to_markdown(html)
    assert md == 'Text <a href="https://example.com">link</a><sup>1</sup>'

