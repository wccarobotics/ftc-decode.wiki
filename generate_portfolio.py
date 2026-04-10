"""
Generate a printable PDF portfolio from wiki Markdown pages.

Uses the `markdown` library to convert Markdown to HTML, then Playwright
to render the styled HTML to a PDF.

Markers in wiki pages:
  <!-- portfolio-start -->  Begin including content from here
  <!-- portfolio-end -->    Stop including content here

If no markers are present, the entire page is included.
Multiple start/end pairs per page are supported.

Usage:
  pip install markdown playwright
  python -m playwright install chromium
  python generate_portfolio.py
"""

import re
from markdown_it import MarkdownIt
from pathlib import Path
from playwright.sync_api import sync_playwright

# ── Configuration ──────────────────────────────────────────────────────────────

WIKI_DIR = Path(__file__).parent

# Pages to include in the portfolio, in order.
# Each entry is (filename, page_break_before).
PORTFOLIO_PAGES = [
    ("Portfolio-Cover.md", False),
    ("Portfolio-Think-Award.md", True),
    ("Portfolio-Control-Award.md", True),
    ("Portfolio-Connect-Award.md", True),
    ("Portfolio-Reach-Award.md", True),
    # ("Portfolio-Sustain-Award.md", True),  # uncomment when content is ready
]

OUTPUT_FILE = "ftc-decode-portfolio-32314.pdf"

# ── Extract portfolio content from a markdown file ─────────────────────────────

def extract_portfolio_content(text: str) -> str:
    """Extract content between <!-- portfolio-start --> and <!-- portfolio-end --> markers.

    If no markers exist, returns the full text.
    If only start markers exist, returns from first start to end of text.
    If only end markers exist, returns from beginning to last end.
    Multiple start/end pairs return their concatenated contents.
    """
    has_start = "<!-- portfolio-start -->" in text
    has_end = "<!-- portfolio-end -->" in text

    if not has_start and not has_end:
        return text

    parts = []
    if has_start and has_end:
        # Extract all content between paired markers
        pattern = r"<!-- portfolio-start -->(.*?)<!-- portfolio-end -->"
        for match in re.finditer(pattern, text, re.DOTALL):
            parts.append(match.group(1).strip())
    elif has_start:
        # Everything after the first start marker
        idx = text.index("<!-- portfolio-start -->") + len("<!-- portfolio-start -->")
        parts.append(text[idx:].strip())
    elif has_end:
        # Everything before the last end marker
        idx = text.rindex("<!-- portfolio-end -->")
        parts.append(text[:idx].strip())

    return "\n\n".join(parts)

# ── CSS for print layout ──────────────────────────────────────────────────────

CSS_FILE = WIKI_DIR / "portfolio.css"

# ── Build HTML ────────────────────────────────────────────────────────────────

def build_html(pages: list[tuple[str, bool]]) -> str:
    md = MarkdownIt("gfm-like")
    sections = []

    for filename, page_break in pages:
        filepath = WIKI_DIR / filename
        if not filepath.exists():
            print(f"  WARNING: {filename} not found, skipping")
            continue

        raw = filepath.read_text(encoding="utf-8")
        content = extract_portfolio_content(raw)

        if not content.strip():
            print(f"  WARNING: {filename} has no portfolio content, skipping")
            continue

        html = md.render(content)

        div_class = ' class="page-break"' if page_break else ""
        sections.append(f"<section{div_class}>\n{html}\n</section>")
        print(f"  Added {filename}")

    body = "\n".join(sections)

    # AI usage endnote (FTC rule A201)
    body += """
<div class="ai-endnote">
Portfolio created by Team 32314 with assistance from GitHub Copilot (Claude).
AI was used for portfolio layout, photo annotation, diagram generation, and writing assistance.
</div>
"""

    css = CSS_FILE.read_text(encoding="utf-8")

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
{css}
</style>
</head>
<body>
{body}
</body>
</html>"""

# ── Render PDF ────────────────────────────────────────────────────────────────

def render_pdf(html: str, output: str):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        # Navigate to a file URL so relative image paths resolve correctly
        html_path = WIKI_DIR / "portfolio.html"
        page.goto(html_path.as_uri(), wait_until="networkidle")
        page.pdf(
            path=output,
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template='<span></span>',
            footer_template='''
                <div style="width: 100%; text-align: center; font-size: 9px; color: #888;">
                    <span class="pageNumber"></span>
                </div>
            ''',
            margin={"top": "0.75in", "bottom": "0.75in", "left": "0.75in", "right": "0.75in"},
        )
        browser.close()

# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Building portfolio PDF...")
    html = build_html(PORTFOLIO_PAGES)

    # Save intermediate HTML for debugging
    html_path = WIKI_DIR / "portfolio.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"  HTML saved to {html_path}")

    render_pdf(html, str(WIKI_DIR / OUTPUT_FILE))
    print(f"  PDF saved to {OUTPUT_FILE}")
