#!/usr/bin/env python3
"""Check every relative link and image in the Markdown files under a folder.

Usage
  python3 check_links.py [ROOT]          (default: the current folder)

Reads Markdown links [text](target), images ![alt](src), reference definitions
[name]: target and HTML <a href> / <img src>. Code spans and fenced blocks are skipped,
and so are URLs with a scheme (https:, mailto:, ...). A target must exist on disk; a
#fragment pointing into a Markdown file must match one of its headings (GitHub-style
slugs). Folders named `fixtures` below ROOT are skipped (test data with deliberate
breaks). Prints one line per broken link and exits 1 when any link is broken.
"""
from __future__ import annotations

import functools
import re
import sys
from pathlib import Path
from urllib.parse import unquote

INLINE = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'(][^)]*)?\)")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$")
HTML = re.compile(r"<(?:a|img)\b[^>]*?\s(?:href|src)\s*=\s*[\"']([^\"']+)[\"']", re.I)
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCE = re.compile(r"^\s{0,3}(```|~~~)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")


def slug(text):
    """GitHub heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", text)
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def markdown_lines(path):
    """(line number, text) outside fenced blocks, with code spans blanked."""
    fenced = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fence = FENCE.match(line)
        if fence:
            fenced = None if fenced == fence.group(1) else (fenced or fence.group(1))
            continue
        if not fenced:
            yield number, CODE_SPAN.sub("", line)


@functools.lru_cache(maxsize=None)
def anchors(path):
    """Heading anchors of a Markdown file, with GitHub's -1, -2 suffixes for repeats."""
    seen, found = {}, set()
    for _, line in markdown_lines(path):
        match = HEADING.match(line)
        if match:
            base = slug(match.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
    return frozenset(found)


def links(path):
    for number, line in markdown_lines(path):
        for pattern in (INLINE, HTML, REFERENCE):
            for match in pattern.finditer(line):
                yield number, match.group(1)


def markdown_files(root):
    root = Path(root)
    return sorted(md for md in root.rglob("*.md") if "fixtures" not in md.relative_to(root).parts[:-1])


def broken_links(root):
    """Yield (file, line, target, reason) for every broken relative link under root."""
    for md in markdown_files(root):
        for number, target in links(md):
            if SCHEME.match(target) or target.startswith("//"):
                continue
            file_part, _, fragment = target.partition("#")
            dest = (md.parent / unquote(file_part)).resolve() if file_part else md.resolve()
            if not dest.exists():
                yield md, number, target, "missing file"
            elif fragment and dest.suffix.lower() == ".md" and unquote(fragment).lower() not in anchors(dest):
                yield md, number, target, "no such heading"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path(".")
    if not root.is_dir():
        print(f"ERROR: {root} is not a folder", file=sys.stderr)
        return 2
    files = markdown_files(root)
    total = sum(1 for md in files for _ in links(md))
    broken = list(broken_links(root))
    print(f"check_links: {len(files)} Markdown file(s), {total} link(s), {len(broken)} broken")
    for md, number, target, reason in broken:
        print(f"ERROR: {md}:{number}: {target} ({reason})")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
