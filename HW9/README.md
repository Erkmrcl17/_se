# twid-validator

驗證台灣身分證字號（及新式居留證號）的格式與檢查碼，零相依套件。

## 安裝

```bash
pip install twid-validator
```

## 使用

```python
from twid_validator import is_valid

is_valid("A123456789")  # True
is_valid("A123456780")  # False
```

## 授權

MIT
