"""`.xmind` import.

A .xmind file is a ZIP. We support both:
- XMind Zen / 2020+ : `content.json` (array of sheets, topics nest under
  `children.attached`)
- XMind 8 / legacy   : `content.xml` (namespaced; topics nest under
  `<children><topics type="attached"><topic>`)

Each sheet becomes one map (we have no sheet layer). Returns a list of
(title, data) pairs. Styling/positions are dropped — structure + topics only.
"""

from __future__ import annotations

import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

from .tree import make_node, wrap_root


# ---- content.json (Zen) ----
def _json_topic_to_node(topic: dict) -> dict:
    node = make_node(topic.get("title", ""))
    attached = (topic.get("children") or {}).get("attached") or []
    for child in attached:
        node["children"].append(_json_topic_to_node(child))
    return node


def _parse_content_json(raw: bytes) -> list[tuple[str, dict]]:
    sheets = json.loads(raw.decode("utf-8"))
    if isinstance(sheets, dict):  # some exports wrap a single sheet
        sheets = [sheets]
    out: list[tuple[str, dict]] = []
    for i, sheet in enumerate(sheets):
        root = sheet.get("rootTopic") or {}
        title = root.get("title") or sheet.get("title") or f"Sheet {i + 1}"
        out.append((title, wrap_root(_json_topic_to_node(root))))
    return out


# ---- content.xml (legacy) ----
def _strip_ns(xml_text: str) -> str:
    # Remove namespace declarations and prefixes so findall is simple.
    xml_text = re.sub(r'\sxmlns(:\w+)?="[^"]*"', "", xml_text)
    xml_text = re.sub(r"<(/?)\w+:", r"<\1", xml_text)
    return xml_text


def _xml_topic_to_node(topic: ET.Element) -> dict:
    title_el = topic.find("title")
    node = make_node(title_el.text if title_el is not None and title_el.text else "")
    for topics in topic.findall("children/topics"):
        if topics.get("type", "attached") != "attached":
            continue
        for child in topics.findall("topic"):
            node["children"].append(_xml_topic_to_node(child))
    return node


def _parse_content_xml(raw: bytes) -> list[tuple[str, dict]]:
    root = ET.fromstring(_strip_ns(raw.decode("utf-8")))
    out: list[tuple[str, dict]] = []
    sheets = root.findall("sheet") or [root]
    for i, sheet in enumerate(sheets):
        topic = sheet.find("topic")
        if topic is None:
            continue
        node = _xml_topic_to_node(topic)
        out.append((node["topic"] or f"Sheet {i + 1}", wrap_root(node)))
    return out


def xmind_to_maps(file_bytes: bytes) -> list[tuple[str, dict]]:
    """Return [(title, mind-elixir data), ...], one entry per sheet."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(file_bytes))
    except zipfile.BadZipFile:
        raise ValueError("Not a valid .xmind (zip) file")
    names = set(zf.namelist())
    if "content.json" in names:
        maps = _parse_content_json(zf.read("content.json"))
    elif "content.xml" in names:
        maps = _parse_content_xml(zf.read("content.xml"))
    else:
        raise ValueError("No content.json or content.xml inside .xmind")
    if not maps:
        raise ValueError("No sheets found in .xmind")
    return maps
