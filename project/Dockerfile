FROM python:3.12-slim

WORKDIR /app

# 先複製 requirements 再裝套件：程式碼改動時可重用快取，建置更快
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# 不使用 root 執行，降低安全風險
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser /app/data
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
