# 短網址服務（URL Shortener）

輸入一個很長的網址，系統產生短代碼，例如 `http://localhost:8000/aB3xY9`。之後訪問這個短網址會自動跳轉到原始網址，並累計點擊次數。

這是一個以「現代軟體工程實務」為主軸的小型專案：重點不在功能多，而在展示完整的開發流程，包含分層架構、自動化測試、程式碼品質檢查、容器化與持續整合（CI）。

## 功能

- 建立短網址，可自訂短代碼
- 訪問短網址自動跳轉（HTTP 302）
- 點擊次數統計
- 查詢與刪除短網址
- 網址格式驗證（只接受 `http` / `https`，拒絕 `javascript:` 等危險協定）
- 網頁操作介面，支援複製與深色模式
- 自動產生 API 文件（Swagger）

## 技術選擇

| 項目 | 選用 | 選擇原因 |
|---|---|---|
| 語言 | Python 3.11+ | 語法簡潔，適合說明 |
| 後端框架 | FastAPI | 內建資料驗證與自動 API 文件 |
| 資料庫 | SQLite + SQLAlchemy 2.0 | 免安裝；ORM 讓之後可換成 PostgreSQL |
| 前端 | 單一 HTML + 原生 JavaScript | 不需建置工具 |
| 測試 | pytest + pytest-cov | 測試與覆蓋率報告 |
| 程式碼品質 | ruff | 同時處理 lint 與格式檢查 |
| 容器化 | Docker + docker-compose | 環境一致，一行指令啟動 |
| CI | GitHub Actions | push 後自動檢查與測試 |

## 快速開始

### 方式一：Docker（建議，報告時使用）

```bash
docker compose up --build
```

開啟 <http://localhost:8000> 即可使用。資料存放在 Docker volume，容器重啟後不會消失。

### 方式二：本機執行

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

### 常用網址

| 網址 | 說明 |
|---|---|
| <http://localhost:8000> | 操作介面 |
| <http://localhost:8000/docs> | Swagger API 文件（可直接在網頁測試） |
| <http://localhost:8000/health> | 健康檢查 |

## API 使用範例

```bash
# 建立短網址（自動產生短代碼）
curl -X POST http://localhost:8000/api/urls \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.python.org/about/"}'

# 建立短網址（自訂短代碼）
curl -X POST http://localhost:8000/api/urls \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.python.org/about/", "custom_code": "pyorg"}'

# 查詢資訊與點擊數（不會增加點擊數）
curl http://localhost:8000/api/urls/pyorg

# 跳轉（-i 可看到 302 與 Location 標頭）
curl -i http://localhost:8000/pyorg

# 刪除
curl -X DELETE http://localhost:8000/api/urls/pyorg
```

| 方法 | 路徑 | 說明 | 成功 | 失敗 |
|---|---|---|---|---|
| POST | `/api/urls` | 建立短網址 | 201 | 400 保留字、409 代碼重複、422 格式錯誤 |
| GET | `/api/urls/{code}` | 查詢資訊 | 200 | 404 |
| DELETE | `/api/urls/{code}` | 刪除 | 204 | 404 |
| GET | `/{code}` | 跳轉並計數 | 302 | 404 |
| GET | `/health` | 健康檢查 | 200 | - |

## 專案結構

```
url-shortener/
├── app/
│   ├── main.py          # 路由層：處理 HTTP 請求與回應
│   ├── services.py      # 服務層：短碼產生、建立、查詢、刪除等商業邏輯
│   ├── models.py        # 資料層：資料表模型
│   ├── schemas.py       # 請求與回應格式驗證
│   ├── database.py      # 資料庫連線與 Session 管理
│   └── static/index.html  # 前端頁面
├── tests/
│   ├── conftest.py      # 測試共用設定（記憶體資料庫）
│   ├── test_services.py # 單元測試
│   └── test_api.py      # API 整合測試
├── .github/workflows/ci.yml   # CI 流程
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml       # ruff 與 pytest 設定
├── requirements.txt     # 執行所需套件
└── requirements-dev.txt # 開發與測試套件
```

## 系統架構

```mermaid
flowchart LR
    B[瀏覽器 / curl] -->|HTTP| R[路由層 main.py]
    R -->|驗證| S[schemas.py]
    R --> V[服務層 services.py]
    V --> M[資料層 models.py]
    M --> D[(SQLite)]
```

採用三層式架構，每一層只負責一件事：

- **路由層**：接收請求、回傳狀態碼，不寫商業邏輯。
- **服務層**：真正的邏輯都在這裡，不依賴 HTTP，所以可以直接做單元測試。
- **資料層**：定義資料表與資料庫連線。

好處是改動彼此獨立。例如想把 SQLite 換成 PostgreSQL，只需修改環境變數 `DATABASE_URL`，其他程式不用動。

### 設計決定

| 問題 | 做法 | 原因 |
|---|---|---|
| 短碼怎麼產生？ | `secrets` 隨機產生 6 碼英數字（約 568 億種組合） | 不可預測，無法被依序猜出別人的連結 |
| 隨機短碼撞到怎麼辦？ | 依賴資料庫 unique 限制，衝突時重試最多 5 次 | 比「先查再寫」安全，避免多請求同時進來的競爭條件 |
| 點擊數怎麼加？ | 資料庫端執行 `clicks = clicks + 1` | 避免同時多人點擊時計數遺失 |
| 為什麼用 302 而不是 301？ | 302 不會被瀏覽器永久快取 | 301 被快取後，之後的點擊不會再經過伺服器，無法統計 |
| 怎麼防止濫用？ | 只接受 http/https；保留字（`api`、`docs` 等）不可當短碼 | 避免 `javascript:` 注入與路由衝突 |

## 測試

```bash
pytest                      # 執行全部測試並顯示覆蓋率
pytest --cov-report=html    # 產生 htmlcov/ 網頁版報告
```

共 25 個測試，覆蓋率約 94%：

- **單元測試**（`test_services.py`）：短碼隨機性、自訂短碼、重複與保留字、點擊累計、刪除、短碼碰撞重試。
- **整合測試**（`test_api.py`）：透過 HTTP 驗證各 API 的成功與錯誤情況、跳轉與計數的完整流程。

每個測試都使用獨立的記憶體資料庫，彼此不會互相影響，也不會碰到正式資料。

## 程式碼品質

```bash
ruff check .           # 檢查潛在錯誤與風格問題
ruff format .          # 自動格式化
ruff format --check .  # 只檢查格式（CI 使用）
```

## 持續整合（CI）

`.github/workflows/ci.yml` 在每次 push 與 Pull Request 時自動執行：

1. 安裝套件
2. `ruff check`：程式碼檢查
3. `ruff format --check`：格式檢查
4. `pytest --cov-fail-under=90`：測試，覆蓋率低於 90% 就視為失敗
5. 測試通過後才建置 Docker 映像檔

任何一步失敗，GitHub 上就會顯示紅燈，問題在合併前就會被發現。

## 設定（環境變數）

| 變數 | 預設值 | 說明 |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data/shortener.db` | 資料庫連線字串 |
| `BASE_URL` | 自動偵測 | 短網址的對外網域，部署到正式網域時設定，例如 `https://sho.rt` |

## 軟體工程實務對照

| 軟體工程概念 | 在本專案的體現 |
|---|---|
| 分層架構、關注點分離 | 路由層 / 服務層 / 資料層分開 |
| 相依性注入 | `Depends(get_db)`，測試時可替換成記憶體資料庫 |
| 輸入驗證 | Pydantic schemas 自動驗證網址與短碼格式 |
| 自動化測試 | 單元測試 + 整合測試，覆蓋率門檻 90% |
| 靜態分析 | ruff 檢查潛在錯誤與風格 |
| 持續整合（CI） | GitHub Actions 自動檢查、測試、建置 |
| 容器化 | Dockerfile 與 docker-compose，環境一致 |
| 設定與程式分離 | 以環境變數控制資料庫與網域（十二要素應用） |
| 安全性 | 非 root 執行容器、限制網址協定、不可預測的短碼 |
| 可觀測性 | `/health` 健康檢查與 Docker healthcheck |
| 文件即程式碼 | FastAPI 自動產生 Swagger 文件 |
| 版本控制 | Git + 建議的分支流程（見下方） |

### 建議的 Git 流程

```bash
git init && git add . && git commit -m "feat: initial URL shortener"
git checkout -b feature/xxx      # 每個功能一個分支
# 開發完成後推上 GitHub 發 Pull Request，CI 通過再合併到 main
```

提交訊息建議使用 `feat:`、`fix:`、`test:`、`docs:` 等前綴，讓歷史紀錄一目了然。

---

## 報告重點整理

### 建議的簡報順序（約 10 分鐘）

| 順序 | 內容 | 時間 |
|---|---|---|
| 1 | 專題動機：短網址是什麼、為什麼選它 | 1 分鐘 |
| 2 | 功能與技術選擇 | 1 分鐘 |
| 3 | 系統架構圖與三層式設計 | 2 分鐘 |
| 4 | 現場 Demo（見下方） | 3 分鐘 |
| 5 | 軟體工程實務：測試、CI、Docker | 2 分鐘 |
| 6 | 設計決定與未來改進 | 1 分鐘 |

### Demo 流程

1. `docker compose up --build` 啟動專案
2. 開啟網頁，貼上長網址並建立短網址
3. 點擊短網址，示範跳轉；回到頁面按「更新點擊數」，數字增加
4. 輸入錯誤網址（如 `abc`），示範驗證錯誤訊息
5. 開啟 `/docs`，在 Swagger 上直接試打 API
6. 終端機執行 `pytest`，展示測試通過與覆蓋率
7. 展示 GitHub Actions 綠燈（若已推上 GitHub）

### 可能被問到的問題

**Q：為什麼用 302 而不是 301？**
301 是永久轉址，瀏覽器會快取，之後的點擊不會再經過伺服器，就無法統計點擊數。

**Q：短碼會不會重複？怎麼處理？**
會有極低機率。資料庫對短碼設有 unique 限制，若撞到就重新產生，最多重試 5 次。

**Q：同時很多人點擊，計數會不會錯？**
不會。計數用資料庫端的 `clicks = clicks + 1` 一次完成，不是先讀出來再寫回去。

**Q：為什麼分成 routes / services / models？**
關注點分離。服務層不依賴 HTTP，可以單獨測試；換資料庫或換框架時影響範圍小。

**Q：為什麼用 SQLite？能擴充嗎？**
專題規模下免安裝、方便展示。透過 SQLAlchemy 與 `DATABASE_URL`，只改設定就能換成 PostgreSQL。

**Q：安全性怎麼考慮？**
只接受 http/https 防止 `javascript:` 注入；短碼用 `secrets` 產生，無法被猜出；容器以非 root 使用者執行；前端用 `textContent` 渲染，避免 XSS。

**Q：測試怎麼做到互不影響？**
每個測試使用全新的記憶體資料庫，並透過依賴注入替換掉正式資料庫。

### 目前的限制與未來改進

- 沒有使用者登入：任何人都可以刪除任何短網址（知道代碼即可）
- 沒有速率限制：可加入 rate limiting 防止濫用
- 沒有過期時間：可加入短網址有效期限
- 點擊統計很簡單：可擴充來源、時間、裝置等分析
- 資料庫 schema 沒有版本管理：正式環境建議導入 Alembic
- 高流量時可加入快取（如 Redis）加速跳轉
