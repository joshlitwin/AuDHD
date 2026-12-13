"""Build index.html from source/guide.md.

Usage: python3 build.py
Needs: pip install markdown
"""
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC = ROOT / "source" / "guide.md"
OUT = ROOT / "index.html"

TITLE = "AuDHD, sex and long&#8209;term relationships"
SUBTITLE = "A starter guide for both partners"
UPDATED = "December 2026"

TAG_CLASS = {
    "Research": "research",
    "Clinical": "clinical",
    "Lived experience": "lived",
    "Inference": "inference",
}


def tagify(html: str) -> str:
    pattern = re.compile(r"\[(Research|Clinical|Lived experience|Inference)([^\]\[<]*)\]")

    def repl(m):
        kind, note = m.group(1), m.group(2)
        note_html = f'<span class="tag-note">{note}</span>' if note else ""
        return f'<span class="tag tag-{TAG_CLASS[kind]}">{kind}{note_html}</span>'

    return pattern.sub(repl, html)


def wrap_tables(html: str) -> str:
    return re.sub(
        r"<table>(.*?)</table>",
        r'<div class="table-wrap" role="region" aria-label="Table (scrolls sideways on small screens)" tabindex="0"><table>\1</table></div>',
        html,
        flags=re.S,
    )


def build_toc(tokens) -> str:
    items = []
    for t in tokens:
        children = "".join(
            f'<li><a href="#{c["id"]}">{c["name"]}</a></li>' for c in t.get("children", [])
        )
        sub = f"<ol>{children}</ol>" if children else ""
        items.append(f'<li><a href="#{t["id"]}">{t["name"]}</a>{sub}</li>')
    return "<ol>" + "".join(items) + "</ol>"


def main():
    text = SRC.read_text(encoding="utf-8")
    md = markdown.Markdown(
        extensions=["tables", "attr_list", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
    )
    body = md.convert(text)
    body = tagify(body)
    body = wrap_tables(body)
    body = body.replace("<ol>", '<ol class="steps">', 1)
    toc = build_toc(md.toc_tokens)
    template = (ROOT / "source" / "template.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{TITLE}}", TITLE)
        .replace("{{SUBTITLE}}", SUBTITLE)
        .replace("{{UPDATED}}", UPDATED)
        .replace("{{TOC}}", toc)
        .replace("{{BODY}}", body)
    )
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT} ({len(page):,} bytes)")


if __name__ == "__main__":
    main()
