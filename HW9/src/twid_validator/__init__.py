"""twid-validator: 驗證台灣身分證字號 / 居留證統一證號格式與檢查碼。"""

from .validator import is_valid, normalize

__all__ = ["is_valid", "normalize"]
__version__ = "0.1.0"
