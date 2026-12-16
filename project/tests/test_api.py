"""整合測試：透過 HTTP 呼叫 API，驗證完整流程。"""


def create(client, url="https://example.com/page", **extra):
    return client.post("/api/urls", json={"url": url, **extra})


def test_create_returns_short_url(client):
    res = create(client)
    assert res.status_code == 201
    body = res.json()
    assert body["original_url"] == "https://example.com/page"
    assert body["clicks"] == 0
    assert body["short_url"].endswith("/" + body["code"])


def test_create_with_custom_code(client):
    res = create(client, custom_code="hello")
    assert res.status_code == 201
    assert res.json()["code"] == "hello"


def test_duplicate_custom_code_returns_409(client):
    create(client, custom_code="taken")
    assert create(client, custom_code="taken").status_code == 409


def test_reserved_code_returns_400(client):
    assert create(client, custom_code="api").status_code == 400


def test_invalid_url_returns_422(client):
    assert create(client, url="not a url").status_code == 422


def test_non_http_scheme_rejected(client):
    assert create(client, url="javascript:alert(1)").status_code == 422
    assert create(client, url="ftp://example.com/file").status_code == 422


def test_invalid_custom_code_returns_422(client):
    assert create(client, custom_code="a b").status_code == 422
    assert create(client, custom_code="ab").status_code == 422


def test_redirect_and_click_count(client):
    code = create(client).json()["code"]

    res = client.get(f"/{code}", follow_redirects=False)
    assert res.status_code == 302
    assert res.headers["location"] == "https://example.com/page"

    client.get(f"/{code}", follow_redirects=False)
    assert client.get(f"/api/urls/{code}").json()["clicks"] == 2


def test_read_does_not_count_click(client):
    code = create(client).json()["code"]
    client.get(f"/api/urls/{code}")
    assert client.get(f"/api/urls/{code}").json()["clicks"] == 0


def test_unknown_code_returns_404(client):
    assert client.get("/nope123", follow_redirects=False).status_code == 404
    assert client.get("/api/urls/nope123").status_code == 404
    assert client.delete("/api/urls/nope123").status_code == 404


def test_delete(client):
    code = create(client).json()["code"]
    assert client.delete(f"/api/urls/{code}").status_code == 204
    assert client.get(f"/{code}", follow_redirects=False).status_code == 404


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_index_page_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "短網址" in res.text
