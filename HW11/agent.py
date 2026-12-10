"""
階段 5：完整的 Agent（可重複使用的類別 + 互動式 CLI）
-----------------------------------------------------
在階段 4 的基礎上加入「工程化」要素：
  1. Agent 類別：封裝 系統提示 / 工具 / 記憶 / 迴圈
  2. 跨輪記憶：同一個 Agent 實例可持續多輪對話
  3. 護欄（guardrails）：最大步數、工具錯誤回報、max_tokens 處理
  4. 可觀測性：verbose 印出每一步的思考與動作
  5. 記憶管理：歷史太長時簡單裁剪

執行：python agent.py
"""
from __future__ import annotations

import anthropic
from config import MODEL, MAX_TOKENS
from tools import TOOL_SCHEMAS, run_tool

SYSTEM_PROMPT = """你是一個能使用工具的助理 Agent。
原則：
1. 需要精確計算、即時資訊、檔案內容時，一定要用工具，不要憑空猜測。
2. 複雜任務先在心中拆解步驟，再逐步執行；工具失敗時，閱讀錯誤訊息並修正後重試。
3. 完成後，用繁體中文簡潔回報你做了什麼與結果。
4. 檔案只能存取 workspace 內的檔案。"""


class Agent:
    def __init__(
        self,
        system: str = SYSTEM_PROMPT,
        tools: list[dict] = TOOL_SCHEMAS,
        max_steps: int = 10,
        max_history: int = 40,
        verbose: bool = True,
    ):
        self.client = anthropic.Anthropic()
        self.system = system
        self.tools = tools
        self.max_steps = max_steps
        self.max_history = max_history
        self.verbose = verbose
        self.messages: list[dict] = []  # 短期記憶：整段對話歷史

    # ---- 對外唯一入口 ----
    def run(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})

        for step in range(1, self.max_steps + 1):
            response = self._call_llm()
            self.messages.append({"role": "assistant", "content": response.content})
            self._log_thinking(step, response)

            if response.stop_reason == "tool_use":
                self.messages.append({"role": "user", "content": self._execute_tools(response)})
                continue

            if response.stop_reason == "max_tokens":
                return self._text(response) + "\n\n（⚠️ 回覆因長度限制被截斷）"

            return self._text(response)  # end_turn：任務完成

        return "⚠️ 已達最大步數，任務可能尚未完成。你可以要我『繼續』。"

    # ---- 內部步驟 ----
    def _call_llm(self):
        self._trim_history()
        return self.client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=self.system,
            tools=self.tools, messages=self.messages,
        )

    def _execute_tools(self, response) -> list[dict]:
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            output, is_error = run_tool(block.name, block.input)
            if self.verbose:
                flag = "❌" if is_error else "🔧"
                print(f"  {flag} {block.name}({block.input}) → {output[:100]}")
            results.append({"type": "tool_result", "tool_use_id": block.id,
                            "content": output, "is_error": is_error})
        return results

    def _trim_history(self):
        """簡單的記憶管理：只保留最近 N 則，且確保第一則是『純文字的 user 訊息』。
        （tool_result 必須緊跟在對應的 tool_use 之後，所以不能從中間切斷。）
        正式產品常改用『摘要舊對話』或向量資料庫做長期記憶。"""
        if len(self.messages) <= self.max_history:
            return
        trimmed = self.messages[-self.max_history:]
        while trimmed and not (
            trimmed[0]["role"] == "user" and isinstance(trimmed[0]["content"], str)
        ):
            trimmed.pop(0)
        self.messages = trimmed

    def _log_thinking(self, step: int, response):
        if not self.verbose:
            return
        text = self._text(response)
        if text and response.stop_reason == "tool_use":
            print(f"[第 {step} 輪] 💭 {text}")

    @staticmethod
    def _text(response) -> str:
        return "".join(b.text for b in response.content if b.type == "text")


if __name__ == "__main__":
    agent = Agent()
    print("Agent 已啟動！試試：")
    print("  • 算一下 (1234 * 56) / 7，然後把結果存成 result.txt")
    print("  • 列出 workspace 的檔案，讀 result.txt 並告訴我內容")
    print("輸入 exit 離開\n")
    while True:
        try:
            q = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in {"exit", "quit"}:
            break
        if q:
            print(f"\n🤖 {agent.run(q)}\n")
