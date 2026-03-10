# Agent Best Practices

When working on `mathjax2md`:

1.  **Dependency & Task Management**: Always use `uv` to run commands. 
    - E.g., `uv run pytest`, `uv run python script.py`.
2.  **Updating Snapshots**: If math parsing behavior changes, verify the changes locally by regenerating the test snapshots. Use:
    - `uv run python tests/update_snapshots.py`
    - Then `uv run pytest tests/test_sample_file.py` to ensure all tests pass.
3.  **Math Conversion Rules**: 
    - Text parsed directly within `<p>` tags with inline script nodes should have spaces stripped and remain inline (e.g., `$x=y$`).
    - Entire block components matching the parsed logic should convert neatly into isolated `$$...$$` segments if they occupy the full paragraph.
4.  **Tests Framework**: New markdown verification tests should go into the parameterize structure in `tests/test_sample_file.py` by placing `.html` paired test samples in the `tests/` directory.
