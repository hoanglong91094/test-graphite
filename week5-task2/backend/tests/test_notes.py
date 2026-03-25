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

    # Search: no query returns paginated result with all notes
    r = client.get("/notes/search")
    assert r.status_code == 200
    result = r.json()
    assert "items" in result
    assert "total" in result
    assert result["page"] == 1
    assert result["page_size"] == 10

    # Search: query matches by content
    r = client.get("/notes/search", params={"q": "Hello"})
    assert r.status_code == 200
    result = r.json()
    assert result["total"] >= 1
    assert len(result["items"]) >= 1


def _create_notes(client, count: int) -> list:
    """Helper: create `count` notes and return them."""
    notes = []
    for i in range(count):
        r = client.post("/notes/", json={"title": f"Note {i:02d}", "content": f"Content {i}"})
        assert r.status_code == 201
        notes.append(r.json())
    return notes


def test_search_returns_envelope(client):
    """Search endpoint always returns the paginated envelope shape."""
    _create_notes(client, 3)
    r = client.get("/notes/search")
    assert r.status_code == 200
    data = r.json()
    assert set(data.keys()) >= {"items", "total", "page", "page_size"}
    assert isinstance(data["items"], list)
    assert data["total"] == 3


def test_search_no_results(client):
    """Query that matches nothing returns empty items and total=0."""
    _create_notes(client, 2)
    r = client.get("/notes/search", params={"q": "xyzzy_no_match"})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_search_case_insensitive(client):
    """Search is case-insensitive on title and content."""
    client.post("/notes/", json={"title": "Python Tips", "content": "Use list comprehensions"})
    # Match on uppercase query
    r = client.get("/notes/search", params={"q": "PYTHON"})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] >= 1
    titles = [n["title"] for n in data["items"]]
    assert any("Python" in t for t in titles)

    # Match on content
    r = client.get("/notes/search", params={"q": "LIST COMPREHENSIONS"})
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_search_pagination(client):
    """Pagination: page_size limits results; total reflects the full count."""
    _create_notes(client, 15)
    r = client.get("/notes/search", params={"page": 1, "page_size": 5})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 15
    assert len(data["items"]) == 5
    assert data["page"] == 1
    assert data["page_size"] == 5

    # Page 2 also returns 5 items
    r2 = client.get("/notes/search", params={"page": 2, "page_size": 5})
    assert r2.status_code == 200
    data2 = r2.json()
    assert len(data2["items"]) == 5
    assert data2["page"] == 2

    # Last page (page 3) returns remaining 5
    r3 = client.get("/notes/search", params={"page": 3, "page_size": 5})
    assert r3.status_code == 200
    assert len(r3.json()["items"]) == 5


def test_search_out_of_range_page(client):
    """Requesting a page beyond the last returns empty items but correct total."""
    _create_notes(client, 3)
    r = client.get("/notes/search", params={"page": 999, "page_size": 10})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 3
    assert data["items"] == []


def test_search_sort_title_asc(client):
    """sort=title_asc returns notes ordered alphabetically by title."""
    client.post("/notes/", json={"title": "Zebra", "content": "z"})
    client.post("/notes/", json={"title": "Apple", "content": "a"})
    client.post("/notes/", json={"title": "Mango", "content": "m"})

    r = client.get("/notes/search", params={"sort": "title_asc"})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()["items"]]
    assert titles == sorted(titles)


def test_search_sort_created_desc(client):
    """sort=created_desc returns newest notes first (highest id first)."""
    notes = _create_notes(client, 3)
    ids_expected_desc = sorted([n["id"] for n in notes], reverse=True)

    r = client.get("/notes/search", params={"sort": "created_desc"})
    assert r.status_code == 200
    ids_returned = [n["id"] for n in r.json()["items"]]
    assert ids_returned == ids_expected_desc


def test_search_invalid_page_size(client):
    """page_size=0 should return a 422 validation error."""
    r = client.get("/notes/search", params={"page_size": 0})
    assert r.status_code == 422


def test_search_pagination_with_query(client):
    """Pagination works correctly when combined with a search query."""
    for i in range(7):
        client.post("/notes/", json={"title": f"Meeting {i}", "content": "agenda"})
    # One note that should NOT match
    client.post("/notes/", json={"title": "Unrelated", "content": "other stuff"})

    r = client.get("/notes/search", params={"q": "Meeting", "page": 1, "page_size": 4})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 7
    assert len(data["items"]) == 4

    r2 = client.get("/notes/search", params={"q": "Meeting", "page": 2, "page_size": 4})
    assert r2.status_code == 200
    assert len(r2.json()["items"]) == 3
