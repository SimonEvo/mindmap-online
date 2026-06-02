"""Markdown indented-list → mind-elixir node tree (import-only seed).

Accepts `-`, `*`, or `+` bullets. Indentation depth (spaces, tabs = 4 spaces)
determines nesting. A single leading line with no bullet becomes the root topic;
otherwise the first bullet is the root and siblings nest under a synthetic root.
"""

from __future__ import annotations

from .tree import make_node, wrap_root


def _indent_width(line: str) -> int:
    expanded = line.replace("\t", "    ")
    return len(expanded) - len(expanded.lstrip(" "))


def _strip_bullet(line: str) -> str | None:
    s = line.strip()
    for b in ("- ", "* ", "+ "):
        if s.startswith(b):
            return s[2:].strip()
    if s in ("-", "*", "+"):
        return ""
    return None  # not a bullet line


def markdown_to_data(text: str, root_title: str = "中心主题") -> dict:
    rows: list[tuple[int, str]] = []
    plain_first: str | None = None

    for raw in text.splitlines():
        if not raw.strip():
            continue
        topic = _strip_bullet(raw)
        if topic is None:
            # Non-bullet line: use as root title if it's the very first content.
            if not rows and plain_first is None:
                plain_first = raw.strip()
            continue
        rows.append((_indent_width(raw), topic))

    if not rows:
        return wrap_root(make_node(plain_first or root_title))

    root = make_node(plain_first or root_title)
    # Stack of (indent, node). Root sits at indent -1 so all bullets nest under it.
    stack: list[tuple[int, dict]] = [(-1, root)]

    for indent, topic in rows:
        node = make_node(topic)
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        stack[-1][1]["children"].append(node)
        stack.append((indent, node))

    return wrap_root(root)
