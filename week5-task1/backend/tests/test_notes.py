def test_create_and_list_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _create_notes(client, notes):
    """Bulk-create notes; returns list of created note dicts."""
    created = []
    for title, content in notes:
        r = client.post("/notes/", json={"title": title, "content": content})
        assert r.status_code == 201
        created.append(r.json())
    return created


# ---------------------------------------------------------------------------
# Search envelope shape
# ---------------------------------------------------------------------------

def test_search_returns_envelope(client):
    _create_notes(client, [("Alpha", "some content")])
    r = client.get("/notes/search/")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data


# ---------------------------------------------------------------------------
# Case-insensitive matching
# ---------------------------------------------------------------------------

def test_search_case_insensitive_title(client):
    _create_notes(client, [("Python Tips", "irrelevant"), ("Java Notes", "other")])
    r = client.get("/notes/search/", params={"q": "python"})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Python Tips"


def test_search_case_insensitive_content(client):
    _create_notes(client, [("Note A", "Hello WORLD"), ("Note B", "goodbye")])
    r = client.get("/notes/search/", params={"q": "hello world"})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1


def test_search_matches_title_or_content(client):
    _create_notes(client, [
        ("Meeting notes", "nothing special"),
        ("Random", "contains meeting agenda"),
        ("Unrelated", "completely different"),
    ])
    r = client.get("/notes/search/", params={"q": "meeting"})
    assert r.status_code == 200
    assert r.json()["total"] == 2


def test_search_no_results(client):
    _create_notes(client, [("Alpha", "Beta")])
    r = client.get("/notes/search/", params={"q": "zzznomatch"})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_search_empty_query_returns_all(client):
    _create_notes(client, [("A", "a"), ("B", "b"), ("C", "c")])
    r = client.get("/notes/search/")
    assert r.status_code == 200
    assert r.json()["total"] == 3


def test_search_whitespace_only_query_returns_all(client):
    _create_notes(client, [("X", "x")])
    r = client.get("/notes/search/", params={"q": "   "})
    assert r.status_code == 200
    assert r.json()["total"] == 1


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------

def test_pagination_page_size(client):
    _create_notes(client, [(f"Note {i}", f"content {i}") for i in range(5)])
    r = client.get("/notes/search/", params={"page": 1, "page_size": 2})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2


def test_pagination_second_page(client):
    _create_notes(client, [(f"Note {i}", f"content {i}") for i in range(5)])
    r = client.get("/notes/search/", params={"page": 2, "page_size": 2})
    assert r.status_code == 200
    data = r.json()
    assert len(data["items"]) == 2
    assert data["page"] == 2


def test_pagination_last_partial_page(client):
    _create_notes(client, [(f"Note {i}", f"content {i}") for i in range(5)])
    r = client.get("/notes/search/", params={"page": 3, "page_size": 2})
    assert r.status_code == 200
    data = r.json()
    # 5 items, page_size=2: page 3 has 1 item
    assert len(data["items"]) == 1


def test_pagination_beyond_last_page_returns_empty(client):
    _create_notes(client, [("Only", "one")])
    r = client.get("/notes/search/", params={"page": 99, "page_size": 10})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["items"] == []


def test_pagination_invalid_page_rejected(client):
    r = client.get("/notes/search/", params={"page": 0})
    assert r.status_code == 422


def test_pagination_invalid_page_size_rejected(client):
    r = client.get("/notes/search/", params={"page_size": 0})
    assert r.status_code == 422


# ---------------------------------------------------------------------------
# Sorting
# ---------------------------------------------------------------------------

def test_sort_title_asc(client):
    _create_notes(client, [("Zebra", "z"), ("Apple", "a"), ("Mango", "m")])
    r = client.get("/notes/search/", params={"sort": "title_asc"})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()["items"]]
    assert titles == sorted(titles)


def test_sort_title_desc(client):
    _create_notes(client, [("Zebra", "z"), ("Apple", "a"), ("Mango", "m")])
    r = client.get("/notes/search/", params={"sort": "title_desc"})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()["items"]]
    assert titles == sorted(titles, reverse=True)


def test_sort_created_asc(client):
    created = _create_notes(client, [("First", "1"), ("Second", "2"), ("Third", "3")])
    ids_inserted = [n["id"] for n in created]
    r = client.get("/notes/search/", params={"sort": "created_asc"})
    assert r.status_code == 200
    ids_returned = [n["id"] for n in r.json()["items"]]
    assert ids_returned == ids_inserted  # oldest first


def test_sort_created_desc(client):
    created = _create_notes(client, [("First", "1"), ("Second", "2"), ("Third", "3")])
    ids_inserted = [n["id"] for n in created]
    r = client.get("/notes/search/", params={"sort": "created_desc"})
    assert r.status_code == 200
    ids_returned = [n["id"] for n in r.json()["items"]]
    assert ids_returned == list(reversed(ids_inserted))  # newest first


def test_sort_invalid_option_rejected(client):
    r = client.get("/notes/search/", params={"sort": "bogus"})
    assert r.status_code == 422


# ---------------------------------------------------------------------------
# Combined: search + pagination + sort
# ---------------------------------------------------------------------------

def test_search_with_pagination_and_sort(client):
    _create_notes(client, [
        ("Banana note", "tropical"),
        ("Apple note", "fruit"),
        ("Cherry note", "red fruit"),
        ("Date note", "desert fruit"),
        ("Elderberry note", "berry"),
    ])
    # Filter by 'fruit', sort title_asc, page 1 with page_size 2
    r = client.get("/notes/search/", params={
        "q": "fruit", "sort": "title_asc", "page": 1, "page_size": 2
    })
    assert r.status_code == 200
    data = r.json()
    # Apple, Cherry, Date contain 'fruit' in content
    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["items"][0]["title"] == "Apple note"
    assert data["items"][1]["title"] == "Cherry note"
