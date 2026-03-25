def test_notes_crud_flow_for_frontend(client):
    create_payload = {"title": "Draft", "content": "Body"}
    created = client.post("/notes/", json=create_payload)
    assert created.status_code == 201
    note = created.json()

    listed = client.get("/notes/")
    assert listed.status_code == 200
    listed_ids = [item["id"] for item in listed.json()]
    assert note["id"] in listed_ids

    updated = client.put(
        f"/notes/{note['id']}",
        json={"title": "Updated draft", "content": "Updated body"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated draft"

    deleted = client.delete(f"/notes/{note['id']}")
    assert deleted.status_code == 204

    missing = client.get(f"/notes/{note['id']}")
    assert missing.status_code == 404


def test_action_items_create_list_complete_flow(client):
    created = client.post("/action-items/", json={"description": "Do work"})
    assert created.status_code == 201
    item = created.json()
    assert item["completed"] is False

    listed = client.get("/action-items/")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == item["id"]

    completed = client.put(f"/action-items/{item['id']}/complete")
    assert completed.status_code == 200
    assert completed.json()["completed"] is True
