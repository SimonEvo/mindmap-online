import io
import json
import zipfile

from app.format.markdown import markdown_to_data
from app.format.opml import data_to_opml, opml_to_data
from app.format.xmind import xmind_to_maps


def _make_xmind(content_json: list) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("content.json", json.dumps(content_json))
    return buf.getvalue()


def _topics(node):
    """Flatten tree to (topic, [child topic-trees]) for structural compare."""
    return (node["topic"], [_topics(c) for c in node.get("children", [])])


def test_opml_round_trip_preserves_tree():
    data = {
        "nodeData": {
            "id": "r",
            "topic": "光合作用",
            "children": [
                {"id": "a", "topic": "光反应", "children": [
                    {"id": "a1", "topic": "类囊体", "children": []},
                ]},
                {"id": "b", "topic": "暗反应", "children": []},
            ],
        }
    }
    opml = data_to_opml(data, title="光合作用")
    back = opml_to_data(opml)
    assert _topics(back["nodeData"]) == _topics(data["nodeData"])


def test_markdown_indent_to_levels():
    md = """\
- 光合作用
  - 光反应
    - 类囊体
  - 暗反应
"""
    data = markdown_to_data(md)
    root = data["nodeData"]
    # First bullet becomes a child of synthetic root (single top bullet -> root)
    # Structure: 中心主题 > 光合作用 > {光反应 > 类囊体, 暗反应}
    assert root["topic"] == "中心主题"
    guang = root["children"][0]
    assert guang["topic"] == "光合作用"
    sub = [c["topic"] for c in guang["children"]]
    assert sub == ["光反应", "暗反应"]
    assert guang["children"][0]["children"][0]["topic"] == "类囊体"


def test_markdown_import_endpoint(client, auth_headers):
    h = auth_headers
    fid = client.post("/api/folders", json={"name": "x"}, headers=h).json()["id"]
    r = client.post(
        f"/api/folders/{fid}/maps/import",
        json={"format": "markdown", "content": "- A\n  - B\n  - C", "title": "T"},
        headers=h,
    )
    assert r.status_code == 201
    import json
    data = json.loads(r.json()["data"])
    assert data["nodeData"]["children"][0]["topic"] == "A"


def test_xmind_zen_parse():
    content = [
        {
            "title": "Sheet 1",
            "rootTopic": {
                "title": "中心",
                "children": {
                    "attached": [
                        {"title": "A", "children": {"attached": [{"title": "A1"}]}},
                        {"title": "B"},
                    ]
                },
            },
        }
    ]
    maps = xmind_to_maps(_make_xmind(content))
    assert len(maps) == 1
    title, data = maps[0]
    assert title == "中心"
    root = data["nodeData"]
    assert [c["topic"] for c in root["children"]] == ["A", "B"]
    assert root["children"][0]["children"][0]["topic"] == "A1"


def test_xmind_multi_sheet_makes_multiple_maps(client, auth_headers):
    h = auth_headers
    fid = client.post("/api/folders", json={"name": "xm"}, headers=h).json()["id"]
    content = [
        {"rootTopic": {"title": "图一", "children": {"attached": [{"title": "x"}]}}},
        {"rootTopic": {"title": "图二", "children": {"attached": [{"title": "y"}]}}},
    ]
    r = client.post(
        f"/api/folders/{fid}/maps/import-xmind",
        files={"file": ("t.xmind", _make_xmind(content), "application/octet-stream")},
        headers=h,
    )
    assert r.status_code == 201
    titles = [m["title"] for m in r.json()]
    assert titles == ["图一", "图二"]


def test_xmind_bad_file_422(client, auth_headers):
    h = auth_headers
    fid = client.post("/api/folders", json={"name": "z"}, headers=h).json()["id"]
    r = client.post(
        f"/api/folders/{fid}/maps/import-xmind",
        files={"file": ("t.xmind", b"not a zip", "application/octet-stream")},
        headers=h,
    )
    assert r.status_code == 422


def test_opml_export_endpoint(client, auth_headers):
    h = auth_headers
    fid = client.post("/api/folders", json={"name": "y"}, headers=h).json()["id"]
    mid = client.post(
        f"/api/folders/{fid}/maps",
        json={"title": "M", "data": '{"nodeData":{"topic":"root","children":[]}}'},
        headers=h,
    ).json()["id"]
    r = client.post(f"/api/maps/{mid}/export/opml", headers=h)
    assert r.status_code == 200
    assert "<opml" in r.text and "root" in r.text
