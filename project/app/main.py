"""程式進入點與路由層：只處理 HTTP 請求與回應，邏輯交給 services。"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app import services
from app.database import Base, engine, get_db
from app.models import Url
from app.schemas import UrlCreate, UrlInfo

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    # 啟動時建立資料表（專案規模小，不需要 migration 工具）
    if engine.url.get_backend_name() == "sqlite" and engine.url.database:
        Path(engine.url.database).parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="短網址服務",
    description="輸入長網址，取得短網址；訪問短網址即跳轉並統計點擊數。",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _to_info(url: Url, request: Request) -> UrlInfo:
    # 可用 BASE_URL 指定對外網址（部署在網域後面時需要）
    base = os.getenv("BASE_URL") or str(request.base_url)
    return UrlInfo(
        code=url.code,
        original_url=url.original_url,
        clicks=url.clicks,
        created_at=url.created_at,
        short_url=f"{base.rstrip('/')}/{url.code}",
    )


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["系統"])
def health() -> dict[str, str]:
    """健康檢查，供 Docker 與監控使用。"""
    return {"status": "ok"}


@app.post("/api/urls", response_model=UrlInfo, status_code=status.HTTP_201_CREATED, tags=["短網址"])
def create_url(payload: UrlCreate, request: Request, db: Session = Depends(get_db)) -> UrlInfo:
    """建立短網址，可自訂短代碼。"""
    try:
        url = services.create_short_url(db, str(payload.url), payload.custom_code)
    except services.ReservedCodeError:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "這個短代碼是系統保留字，請換一個"
        ) from None
    except services.CodeAlreadyExistsError:
        raise HTTPException(status.HTTP_409_CONFLICT, "這個短代碼已被使用，請換一個") from None
    return _to_info(url, request)


@app.get("/api/urls/{code}", response_model=UrlInfo, tags=["短網址"])
def read_url(code: str, request: Request, db: Session = Depends(get_db)) -> UrlInfo:
    """查詢短網址資訊與點擊次數（不會增加點擊數）。"""
    url = services.get_url(db, code)
    if url is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "找不到這個短網址")
    return _to_info(url, request)


@app.delete("/api/urls/{code}", status_code=status.HTTP_204_NO_CONTENT, tags=["短網址"])
def remove_url(code: str, db: Session = Depends(get_db)) -> None:
    """刪除短網址。"""
    if not services.delete_url(db, code):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "找不到這個短網址")


# 這條萬用路由必須放在最後，否則會攔截上面的路徑
@app.get("/{code}", include_in_schema=False)
def redirect(code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    url = services.get_url(db, code)
    if url is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "找不到這個短網址")
    services.record_click(db, code)
    return RedirectResponse(url.original_url, status_code=status.HTTP_302_FOUND)
