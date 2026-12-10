import re

# 英文字母對應的兩位數代碼
_LETTER_CODES = {
    "A": 10, "B": 11, "C": 12, "D": 13, "E": 14, "F": 15, "G": 16,
    "H": 17, "I": 34, "J": 18, "K": 19, "L": 20, "M": 21, "N": 22,
    "O": 35, "P": 23, "Q": 24, "R": 25, "S": 26, "T": 27, "U": 28,
    "V": 29, "W": 32, "X": 30, "Y": 31, "Z": 33,
}

# 1 碼英文 + 第二碼(1/2 為國民, 8/9 為新式居留證) + 8 碼數字
_PATTERN = re.compile(r"^[A-Z][1289]\d{8}$")

_WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 1, 1)


def normalize(value: str) -> str:
    """去除空白並轉成大寫。"""
    return value.strip().upper()


def is_valid(value: str) -> bool:
    """檢查字串是否為合法的身分證字號（格式與檢查碼皆正確）。

    >>> is_valid("A123456789")
    True
    >>> is_valid("A123456780")
    False
    """
    if not isinstance(value, str):
        return False

    value = normalize(value)
    if not _PATTERN.match(value):
        return False

    code = _LETTER_CODES[value[0]]
    total = code // 10 + (code % 10) * 9
    total += sum(int(d) * w for d, w in zip(value[1:], _WEIGHTS))
    return total % 10 == 0
