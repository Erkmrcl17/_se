"""商業邏輯層：短碼產生與資料庫操作。

路由層（main.py）只負責處理 HTTP，所有「怎麼做」都集中在這裡，
這樣可以不啟動伺服器就直接對這些函式做單元測試。
"""

import secrets
import string

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Url

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_RETRIES = 5

# 這些名稱已被系統路由使用，不能當作短代碼
RESERVED_CODES = {"api", "docs", "redoc", "openapi", "static", "health"}


class CodeAlreadyExistsError(Exception):
    """自訂短代碼已被使用。"""


class ReservedCodeError(Exception):
    """自訂短代碼是系統保留字。"""


def generate_code(length: int = CODE_LENGTH) -> str:
    """用密碼學安全的亂數產生隨機短碼（62^6 約 568 億種組合）。"""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def create_short_url(db: Session, original_url: str, custom_code: str | None = None) -> Url:
    if custom_code is not None:
        if custom_code.lower() in RESERVED_CODES:
            raise ReservedCodeError(custom_code)
        return _insert(db, original_url, custom_code, on_conflict=CodeAlreadyExistsError)

    # 隨機短碼極少碰撞，萬一撞到就重新產生
    for _ in range(MAX_RETRIES):
        try:
            return _insert(db, original_url, generate_code(), on_conflict=CodeAlreadyExistsError)
        except CodeAlreadyExistsError:
            continue
    raise RuntimeError("無法產生不重複的短代碼，請稍後再試")


def _insert(db: Session, original_url: str, code: str, on_conflict: type[Exception]) -> Url:
    url = Url(code=code, original_url=original_url)
    db.add(url)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise on_conflict(code) from None
    db.refresh(url)
    return url


def get_url(db: Session, code: str) -> Url | None:
    return db.scalar(select(Url).where(Url.code == code))


def record_click(db: Session, code: str) -> None:
    """用資料庫端 clicks + 1，避免同時多個請求造成計數遺失。"""
    db.execute(update(Url).where(Url.code == code).values(clicks=Url.clicks + 1))
    db.commit()


def delete_url(db: Session, code: str) -> bool:
    url = get_url(db, code)
    if url is None:
        return False
    db.delete(url)
    db.commit()
    return True
