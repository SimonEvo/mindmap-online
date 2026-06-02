"""JSON (mind-elixir) ↔ OPML.

OPML is structure-only: we map node `topic` ↔ outline `text`. Positions, colors,
collapse state are intentionally dropped (OPML can't represent them). A
JSON→OPML→JSON round-trip therefore preserves the topic tree but not styling —
this is by design and asserted in tests.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.dom import minidom

from .tree import get_root, make_node, wrap_root


# ---- JSON → OPML ----
def _node_to_outline(node: dict) -> ET.Element:
    el = ET.Element("outline", {"text": node.get("topic", "")})
    for child in node.get("children", []) or []:
        el.append(_node_to_outline(child))
    return el


def data_to_opml(data: dict, title: str = "mindmap") -> str:
    root_node = get_root(data)
    opml = ET.Element("opml", {"version": "2.0"})
    head = ET.SubElement(opml, "head")
    ET.SubElement(head, "title").text = title
    body = ET.SubElement(opml, "body")
    body.append(_node_to_outline(root_node))
    rough = ET.tostring(opml, encoding="unicode")
    return minidom.parseString(rough).toprettyxml(indent="  ")


# ---- OPML → JSON ----
def _outline_to_node(el: ET.Element) -> dict:
    node = make_node(el.get("text", el.get("title", "")))
    for child in el.findall("outline"):
        node["children"].append(_outline_to_node(child))
    return node


def opml_to_data(opml_text: str) -> dict:
    root = ET.fromstring(opml_text)
    body = root.find("body")
    if body is None:
        raise ValueError("OPML has no <body>")
    outlines = body.findall("outline")
    if not outlines:
        raise ValueError("OPML <body> has no outlines")
    if len(outlines) == 1:
        return wrap_root(_outline_to_node(outlines[0]))
    # Multiple top-level outlines: nest under a synthetic root.
    root_node = make_node("中心主题")
    root_node["children"] = [_outline_to_node(o) for o in outlines]
    return wrap_root(root_node)
