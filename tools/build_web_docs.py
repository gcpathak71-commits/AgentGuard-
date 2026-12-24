"""Generate safe, offline documentation pages from the repository Markdown originals."""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "README",
    "CONTRIBUTING",
    "SECURITY",
    "CODE_OF_CONDUCT",
    "COMMUNITY_BACKLOG",
    "ROADMAP",
    "CHANGELOG",
    "COMMUNITY_READINESS_REPORT",
]


def render(text):
    output, code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            output.append("</code></pre>" if code else "<pre><code>")
            code = not code
        elif code:
            output.append(html.escape(line) + "\n")
        elif line.startswith("#"):
            match = re.match(r"^(#{1,6}) (.*)", line)
            if match:
                level = min(len(match[1]) + 1, 6)
                output.append(f"<h{level}>{html.escape(match[2])}</h{level}>")
        elif line.strip():
            output.append("<p>" + html.escape(line) + "</p>")
    if code:
        output.append("</code></pre>")
    return "\n".join(output)


for name in PAGES:
    title = name.replace("_", " ").title()
    nav = "".join(f'<a href="/docs/{p.lower()}">{p.replace("_", " ").title()}</a>' for p in PAGES)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} / AgentGuard</title><link rel="stylesheet" href="/app.css"></head><body><main class="docs-shell"><a class="docs-back" href="/">[ ← BACK TO CONSOLE ]</a><p class="eyebrow">AGENTGUARD / FIELD MANUAL</p><h1>{title}</h1><nav class="docs-nav" aria-label="Documentation">{nav}</nav><article>{render((ROOT / (name + ".md")).read_text(encoding="utf-8"))}</article><p class="docs-source">SOURCE / {name}.md · ORIGINAL MARKDOWN RETAINED FOR GITHUB</p></main></body></html>"""  # noqa: E501
    (ROOT / "src/agentguard/web_assets" / ("doc-" + name.lower() + ".html")).write_text(
        page, encoding="utf-8"
    )
