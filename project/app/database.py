"""資料庫連線設定。

連線字串由環境變數 DATABASE_URL 決定，預設使用本機 SQLite 檔案。
這樣測試時可以換成記憶體資料庫，部署時也能換成 PostgreSQL，不必改程式。
"""

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/shortener.db")

# SQLite 預設限制同一執行緒使用連線，FastAPI 會跨執行緒，所以要關閉檢查
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """所有資料表模型的共同父類別。"""


def get_db() -> Iterator[Session]:
    """FastAPI 依賴注入：每個請求取得一個 Session，結束後自動關閉。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
