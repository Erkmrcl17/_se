import pytest
from twid_validator import is_valid, normalize


def test_valid_id():
    assert is_valid("A123456789")


def test_lowercase_and_spaces_are_normalized():
    assert is_valid("  a123456789 ")
    assert normalize(" a123456789 ") == "A123456789"


@pytest.mark.parametrize("bad", [
    "A123456780",   # 檢查碼錯誤
    "A323456789",   # 第二碼不合法
    "A12345678",    # 長度不足
    "1234567890",   # 沒有英文字母
    "",
])
def test_invalid_ids(bad):
    assert not is_valid(bad)


def test_non_string():
    assert not is_valid(None)
    assert not is_valid(123456789)
