"""Shared node-tree helpers.

mind-elixir `getData()` shape (the parts we touch):

    {"nodeData": {"id": "...", "topic": "...", "children": [ <node>, ... ]}}

Each node: {"id": str, "topic": str, "children": [...]}. We treat everything
else (style, expanded, tags, ...) as opaque and preserve it when present.
"""

from __future__ import annotations

import itertools

_counter = itertools.count(1)


def new_id() -> str:
    # mind-elixir uses string ids; uniqueness within a map is all that matters.
    return f"me{next(_counter)}"


def make_node(topic: str, children: list | None = None) -> dict:
    return {"id": new_id(), "topic": topic, "children": children or []}


def wrap_root(root: dict) -> dict:
    return {"nodeData": root}


def get_root(data: dict) -> dict:
    """Extract the root node dict from a full mind-elixir data object."""
    if "nodeData" in data:
        return data["nodeData"]
    return data  # already a bare node
