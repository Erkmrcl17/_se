# 從 LLM API 到 Agent：一步一步親手打造

> 目標：讀完並跑完這個專案，你會真正理解 **Agent 不是魔法，而是「LLM + 工具 + 迴圈 + 記憶」**。

## 一句話總結

```
Agent = LLM（大腦） + Tools（手腳） + Loop（持續行動直到完成） + Memory（對話歷史） + Guardrails（護欄）
```

## 學習路線圖

| 階段 | 檔案 | 你學到什麼 | 新增的概念 |
|------|------|-----------|-----------|
| 1 | `01_basic_call.py` | 呼叫 LLM API | `messages`、`system`、`content blocks` |
| 2 | `02_chat_memory.py` | 讓它「記得」前文、串流輸出 | 記憶 = 重送歷史 |
| 3 | `03_tool_use_manual.py` | 讓模型「請求」執行工具 | `tool_use` / `tool_result` |
| 4 | `04_agent_loop.py` | 把階段 3 放進迴圈 → Agent！ | 迴圈、停止條件 |
| 5 | `agent.py` | 工程化的完整 Agent | 護欄、錯誤處理、記憶管理 |

輔助檔案：`tools.py`（工具定義）、`config.py`（模型設定）。

## 快速開始

```bash
# 1. 建立虛擬環境並安裝
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 設定 API Key（到 https://console.anthropic.com 申請）
export ANTHROPIC_API_KEY="sk-ant-..."   # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."

# 3. 依序執行，每一支都是上一支的進化
python 01_basic_call.py
python 02_chat_memory.py
python 03_tool_use_manual.py
python 04_agent_loop.py
python agent.py
```

> 💡 模型名稱預設為 `claude-sonnet-5-5`，可用環境變數 `CLAUDE_MODEL` 覆蓋。API 會計費，範例都有限制 `max_tokens` 與最大步數。

---

## 階段 1：LLM API 就是一個「函式」

```python
response = client.messages.create(
    model=MODEL, max_tokens=1024,
    system="你是…",
    messages=[{"role": "user", "content": "問題"}],
)
print(response.content[0].text)
```

重點觀念：

- **無狀態**：每次呼叫都是獨立的，模型不記得上一次。
- **只會產生文字**：它不能上網、不能算數學、不能讀檔案、不知道現在幾點。
- `response.content` 是 **區塊（block）列表**，而不是字串。目前只有 `text` 區塊，階段 3 會出現 `tool_use` 區塊。
- `stop_reason` 告訴你模型為什麼停下來：`end_turn`（說完了）、`max_tokens`（被截斷）、`tool_use`（想用工具）。

## 階段 2：「記憶」只是你重新送出的歷史

```python
messages.append({"role": "user", "content": user_input})
reply = client.messages.create(..., messages=messages)
messages.append({"role": "assistant", "content": reply.content})   # ← 關鍵
```

- 整個 `messages` 列表就是 Agent 的**短期記憶**。
- 歷史越長 → token 越多 → 越貴、越慢，所以後面需要「記憶管理」。
- `client.messages.stream()` 讓文字邊產生邊顯示。

## 階段 3：工具呼叫（Tool Use）— 最關鍵的一步

模型**不會**自己執行任何東西，它只會用結構化的方式「提出請求」。實際流程是一場對話：

```
你  ── 問題 + 工具說明書 ─────────▶ 模型
你  ◀─ tool_use: calculator(...) ── 模型     stop_reason = "tool_use"
你  ── 自己執行函式 ──▶ 回傳 tool_result ──▶ 模型
你  ◀─────── 最終答案 ──────────── 模型     stop_reason = "end_turn"
```

一個工具由兩部分組成（見 `tools.py`）：

1. **說明書（JSON Schema）**：`name`、`description`、`input_schema`，給模型看。
   `description` 寫得好不好，直接決定模型會不會在對的時機用對工具。
2. **實作**：普通的 Python 函式，由**你的程式**執行。

必須注意的細節：

- 要把模型的 `response.content` **原封不動**放回歷史（含 `tool_use` 區塊）。
- `tool_result` 的 `tool_use_id` 必須對應到那一次 `tool_use` 的 `id`。
- 同一回合模型可能一次要求**多個**工具，要全部執行並放在**同一則 user 訊息**中回傳。

## 階段 4：Agent = 工具呼叫 + `while` 迴圈

```python
for step in range(MAX_STEPS):
    response = call_llm(messages)
    messages.append(assistant(response))
    if response.stop_reason != "tool_use":   # 模型覺得做完了
        break
    messages.append(user(execute_tools(response)))   # 把結果餵回去，再來一圈
```

這 10 幾行就是所有 Agent 框架（LangChain、Claude Agent SDK…）的核心。差別在於：

- **普通程式**：流程由你寫死（if/else）。
- **Agent**：流程由模型在執行時**自己決定**——用不用工具、用哪個、用幾次、何時停。

試試看 `04_agent_loop.py`：任務需要「查兩地時間 → 寫檔 → 讀檔 → 計算時差」，你並沒有告訴它步驟，它會自己規劃並依序呼叫工具。

## 階段 5：工程化 — 讓 Agent 可靠、可控

`agent.py` 在核心迴圈外加了這些「讓它能上線」的要素：

| 要素 | 程式中的位置 | 為什麼重要 |
|------|-------------|-----------|
| **最大步數** | `max_steps` | 防止無限迴圈與天價帳單 |
| **錯誤回報給模型** | `run_tool()` 回傳 `is_error=True` | 模型看得懂錯誤並自我修正，Agent 才有韌性 |
| **安全邊界** | `_safe_path()`、`calculator` 用 `ast` 而非 `eval` | 模型的輸出視為「不可信輸入」 |
| **可觀測性** | `verbose` 印出每步動作 | Agent 出問題時，你得看得到它在想什麼 |
| **記憶管理** | `_trim_history()` | 控制成本；注意不可切斷 `tool_use`/`tool_result` 配對 |
| **System Prompt** | `SYSTEM_PROMPT` | 定義角色、原則、何時該用工具 |

## 專案結構

```
llm-to-agent/
├── README.md
├── requirements.txt
├── .env.example
├── config.py                # 模型與共用設定
├── tools.py                 # 工具說明書 + 實作 + run_tool()
├── 01_basic_call.py         # 階段 1
├── 02_chat_memory.py        # 階段 2
├── 03_tool_use_manual.py    # 階段 3
├── 04_agent_loop.py         # 階段 4
├── agent.py                 # 階段 5：完整 Agent
└── workspace/               # 檔案工具的沙盒（執行後自動建立）
```

## 動手練習（強烈建議）

1. **新增工具**：在 `tools.py` 加一個 `word_count(text)`，同時補上 schema 與 `TOOL_FUNCTIONS`，不用改 `agent.py` 就能被使用。
2. **故意寫爛 description**，觀察模型是否選錯工具，體會「工具說明就是 prompt」。
3. **製造錯誤**：要 Agent 讀一個不存在的檔案，看它如何根據錯誤訊息調整。
4. **調小 `max_steps` 為 2**，看護欄如何生效。
5. **加入人工確認**：在 `write_file` 執行前用 `input()` 詢問「是否允許？」——這就是 human-in-the-loop。
6. **接上真實資料**：寫一個查天氣或搜尋的工具（用 `requests` 呼叫公開 API）。

## 常見問題

| 症狀 | 原因與解法 |
|------|-----------|
| `AuthenticationError` | 沒設定或打錯 `ANTHROPIC_API_KEY` |
| `tool_use ids were found without tool_result blocks` | 歷史中有 `tool_use` 卻沒有對應的 `tool_result`；每個 `tool_use` 都必須回應，且要在緊接的下一則 user 訊息 |
| 模型一直不用工具 | 檢查 `description` 是否清楚；在 system prompt 明確寫出「需要…時請使用工具」 |
| 回覆被截斷 | `stop_reason == "max_tokens"`，調高 `MAX_TOKENS` |
| Windows 找不到時區 | `pip install tzdata` |

## 接下來可以往哪裡走

- **RAG**：加一個「向量搜尋」工具，讓 Agent 查你自己的文件。
- **MCP（Model Context Protocol）**：標準化的工具協定，直接接上現成的外部服務。
- **Sub-agents / 多 Agent**：讓一個 Agent 把子任務派給另一個專門的 Agent。
- **規劃與反思**：先產生計畫、執行後自我檢查。
- **評測（Evals）**：準備一組任務，持續量測 Agent 成功率，這是改進品質的根本。
- **正式框架**：理解本專案後，再看 Claude Agent SDK 等框架，你會發現它們只是把上面這些事做得更完整。

官方文件：<https://docs.claude.com>（可查 Tool use、Streaming、Models 等最新說明）

> ⚠️ **安全提醒**：Agent 能執行動作，就可能出錯或被惡意內容誘導。請遵守最小權限原則、限制檔案與網路範圍，對刪除、付款、寄信等不可逆操作務必加入人工確認。
