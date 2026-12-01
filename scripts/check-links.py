#!/usr/bin/env python3
"""Static check: every internal href/src and every assets/ path referenced by the site exists.

Run: python scripts/check-links.py
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "Portfolio Website"
PAT = re.compile(r"""(?:href|src)=\\?["']([^"'\\]+)|"(assets/[^"\\]+)\"""")


def main() -> int:
    refs: dict[str, set] = {}
    files = list(ROOT.glob("*.html")) + list(ROOT.glob("js/*.js")) + [ROOT / "data/projects.json", ROOT / "data/case-studies.json"]
    for f in files:
        text = f.read_text(encoding="utf-8")
        for m in PAT.finditer(text):
            u = m.group(1) or m.group(2) or ""
            if not u or u.startswith(("http", "mailto:", "data:", "javascript:", "#")) or "${" in u:
                continue
            refs.setdefault(u.split("#")[0].split("?")[0], set()).add(f.name)
    missing = {u: sorted(s) for u, s in refs.items() if u and not (ROOT / urllib.parse.unquote(u)).exists()}
    print("internal references checked:", len(refs))
    if missing:
        print("MISSING:", json.dumps(missing, indent=1))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
