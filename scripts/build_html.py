"""Inline local images referenced in an HTML file as base64 data URIs.

Produces a single self-contained HTML that can be shared / opened offline.

Usage:
    python build_html.py <template.html> <output.html>

Inlines every  src="<relative-path>.jpg|jpeg|png|webp"  found in the template,
resolved relative to the template's directory.
All print() output is ASCII-only (Windows cp1252 terminals).
"""

import base64
import re
import sys
from pathlib import Path

MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".webp": "image/webp"}


def main():
    template = Path(sys.argv[1])
    output = Path(sys.argv[2])
    base = template.parent
    html = template.read_text(encoding="utf-8")

    def inline(match):
        rel = match.group(1)
        p = base / rel
        if not p.exists():
            print(f"WARNING: missing image {rel} (left as-is)")
            return match.group(0)
        mime = MIME.get(p.suffix.lower(), "application/octet-stream")
        data = base64.b64encode(p.read_bytes()).decode("ascii")
        return f'src="data:{mime};base64,{data}"'

    html, n = re.subn(
        r'src="((?!data:|https?:)[^"]+\.(?:jpe?g|png|webp))"', inline, html)
    output.write_text(html, encoding="utf-8")
    size_mb = output.stat().st_size / 1024 / 1024
    print(f"inlined {n} images -> output ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
