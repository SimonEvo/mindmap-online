def _mk_folder(client, h, name="张三"):
    return client.post("/api/folders", json={"name": name}, headers=h).json()


def test_folder_crud(client, auth_headers):
    h = auth_headers
    r = client.post("/api/folders", json={"name": "张三"}, headers=h)
    assert r.status_code == 201
    fid = r.json()["id"]
    assert r.json()["map_count"] == 0

    # duplicate name
    assert client.post("/api/folders", json={"name": "张三"}, headers=h).status_code == 409

    # rename
    r = client.patch(f"/api/folders/{fid}", json={"name": "李四"}, headers=h)
    assert r.status_code == 200 and r.json()["name"] == "李四"

    # list
    r = client.get("/api/folders", headers=h)
    assert r.status_code == 200 and len(r.json()) == 1


def test_map_crud_and_list_omits_data(client, auth_headers):
    h = auth_headers
    fid = _mk_folder(client, h)["id"]

    r = client.post(
        f"/api/folders/{fid}/maps",
        json={"title": "光合作用", "data": '{"nodeData":{"topic":"root"}}'},
        headers=h,
    )
    assert r.status_code == 201
    mid = r.json()["id"]

    # list omits data
    r = client.get(f"/api/folders/{fid}/maps", headers=h)
    assert r.status_code == 200
    assert "data" not in r.json()[0]

    # detail includes data
    r = client.get(f"/api/maps/{mid}", headers=h)
    assert r.json()["data"] == '{"nodeData":{"topic":"root"}}'

    # update bumps updated_at
    before = r.json()["updated_at"]
    r = client.put(f"/api/maps/{mid}", json={"data": '{"nodeData":{"topic":"x"}}'}, headers=h)
    assert r.status_code == 200 and r.json()["updated_at"] >= before

    # folder map_count reflects 1
    folders = client.get("/api/folders", headers=h).json()
    assert folders[0]["map_count"] == 1


def test_nested_folders_and_reparent(client, auth_headers):
    h = auth_headers
    root = client.post("/api/folders", json={"name": "高三"}, headers=h).json()
    child = client.post(
        "/api/folders", json={"name": "张三", "parent_id": root["id"]}, headers=h
    ).json()
    assert child["parent_id"] == root["id"]

    # second top-level folder
    other = client.post("/api/folders", json={"name": "高二"}, headers=h).json()

    # move child under `other`
    r = client.patch(
        f"/api/folders/{child['id']}",
        json={"parent_id": other["id"], "move_parent": True},
        headers=h,
    )
    assert r.status_code == 200 and r.json()["parent_id"] == other["id"]

    # move child back to top level (parent_id null)
    r = client.patch(
        f"/api/folders/{child['id']}",
        json={"parent_id": None, "move_parent": True},
        headers=h,
    )
    assert r.status_code == 200 and r.json()["parent_id"] is None


def test_reparent_cycle_rejected(client, auth_headers):
    h = auth_headers
    a = client.post("/api/folders", json={"name": "A"}, headers=h).json()
    b = client.post(
        "/api/folders", json={"name": "B", "parent_id": a["id"]}, headers=h
    ).json()
    # moving A under its own child B must fail
    r = client.patch(
        f"/api/folders/{a['id']}",
        json={"parent_id": b["id"], "move_parent": True},
        headers=h,
    )
    assert r.status_code == 409


def test_sibling_name_uniqueness_scoped(client, auth_headers):
    h = auth_headers
    p1 = client.post("/api/folders", json={"name": "P1"}, headers=h).json()
    p2 = client.post("/api/folders", json={"name": "P2"}, headers=h).json()
    # same name "张三" allowed under different parents
    assert (
        client.post(
            "/api/folders", json={"name": "张三", "parent_id": p1["id"]}, headers=h
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/folders", json={"name": "张三", "parent_id": p2["id"]}, headers=h
        ).status_code
        == 201
    )
    # but duplicate under the same parent rejected
    assert (
        client.post(
            "/api/folders", json={"name": "张三", "parent_id": p1["id"]}, headers=h
        ).status_code
        == 409
    )


def test_move_map_between_folders(client, auth_headers):
    h = auth_headers
    f1 = _mk_folder(client, h, "f1")["id"]
    f2 = _mk_folder(client, h, "f2")["id"]
    mid = client.post(f"/api/folders/{f1}/maps", json={"title": "m"}, headers=h).json()[
        "id"
    ]
    r = client.put(f"/api/maps/{mid}", json={"folder_id": f2}, headers=h)
    assert r.status_code == 200 and r.json()["folder_id"] == f2
    assert len(client.get(f"/api/folders/{f1}/maps", headers=h).json()) == 0
    assert len(client.get(f"/api/folders/{f2}/maps", headers=h).json()) == 1


def test_delete_folder_cascades_subfolders(client, auth_headers):
    h = auth_headers
    a = client.post("/api/folders", json={"name": "A"}, headers=h).json()
    b = client.post(
        "/api/folders", json={"name": "B", "parent_id": a["id"]}, headers=h
    ).json()
    mid = client.post(f"/api/folders/{b['id']}/maps", json={"title": "m"}, headers=h).json()[
        "id"
    ]
    assert client.delete(f"/api/folders/{a['id']}", headers=h).status_code == 204
    # subfolder B and its map gone
    assert client.get(f"/api/folders/{b['id']}/maps", headers=h).status_code == 404
    assert client.get(f"/api/maps/{mid}", headers=h).status_code == 404


def test_cascade_delete(client, auth_headers):
    h = auth_headers
    fid = _mk_folder(client, h)["id"]
    mid = client.post(
        f"/api/folders/{fid}/maps", json={"title": "m"}, headers=h
    ).json()["id"]

    assert client.delete(f"/api/folders/{fid}", headers=h).status_code == 204
    # child map gone
    assert client.get(f"/api/maps/{mid}", headers=h).status_code == 404
