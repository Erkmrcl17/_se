"""單元測試：直接測試商業邏輯，不經過 HTTP。"""

import pytest

from app import services


def test_generate_code_length_and_charset():
    code = services.generate_code()
    assert len(code) == services.CODE_LENGTH
    assert all(c in services.ALPHABET for c in code)


def test_generate_code_is_random():
    assert len({services.generate_code() for _ in range(100)}) == 100


def test_create_and_get(db_session):
    url = services.create_short_url(db_session, "https://example.com/")
    found = services.get_url(db_session, url.code)
    assert found is not None
    assert found.original_url == "https://example.com/"
    assert found.clicks == 0


def test_custom_code(db_session):
    url = services.create_short_url(db_session, "https://example.com/", "my-link")
    assert url.code == "my-link"


def test_duplicate_custom_code_raises(db_session):
    services.create_short_url(db_session, "https://a.com/", "dup")
    with pytest.raises(services.CodeAlreadyExistsError):
        services.create_short_url(db_session, "https://b.com/", "dup")


@pytest.mark.parametrize("code", ["api", "DOCS", "static", "health"])
def test_reserved_code_raises(db_session, code):
    with pytest.raises(services.ReservedCodeError):
        services.create_short_url(db_session, "https://example.com/", code)


def test_record_click_increments(db_session):
    url = services.create_short_url(db_session, "https://example.com/")
    services.record_click(db_session, url.code)
    services.record_click(db_session, url.code)
    db_session.refresh(url)
    assert url.clicks == 2


def test_delete(db_session):
    url = services.create_short_url(db_session, "https://example.com/")
    assert services.delete_url(db_session, url.code) is True
    assert services.get_url(db_session, url.code) is None
    assert services.delete_url(db_session, url.code) is False


def test_random_code_retries_on_collision(db_session, monkeypatch):
    services.create_short_url(db_session, "https://a.com/", "aaaaaa")
    codes = iter(["aaaaaa", "bbbbbb"])  # 第一次撞到已存在的，第二次成功
    monkeypatch.setattr(services, "generate_code", lambda: next(codes))
    url = services.create_short_url(db_session, "https://b.com/")
    assert url.code == "bbbbbb"
