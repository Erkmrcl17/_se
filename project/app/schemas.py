"""請求與回應的資料格式（Pydantic 負責自動驗證）。"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

CODE_PATTERN = r"^[A-Za-z0-9_-]{3,32}$"


class UrlCreate(BaseModel):
    url: HttpUrl = Field(description="要縮短的原始網址，必須是 http 或 https")
    custom_code: str | None = Field(
        default=None,
        pattern=CODE_PATTERN,
        description="自訂短代碼（3–32 字元，限英數、底線、連字號）",
    )


class UrlInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    original_url: str
    clicks: int
    created_at: datetime
    short_url: str
