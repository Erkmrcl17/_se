"""
階段 3：工具呼叫（Tool Use）——手動走一遍
-----------------------------------------
重點：模型不會「自己執行」工具。流程是一場對話：

  你 ──問題＋工具說明書──▶ 模型
  你 ◀──「我想呼叫 calculator(...)」── 模型     (stop_reason = "tool_use")
  你 ──（你自己執行函式）──▶ 把結果以 tool_result 回傳
  你 ◀──────── 最終答案 ────────── 模型         (stop_reason = "end_turn")

這支程式把每個步驟都印出來，讓你看清楚。

執行：python 03_tool_use_manual.py
"""
import json
import anthropic
from config import MODEL, MAX_TOKENS
from tools import TOOL_SCHEMAS, run_tool

client = anthropic.Anthropic()
messages = [{"role": "user", "content": "我買了 3 杯 65 元的紅茶和 2 個 120 元的便當，再加 10% 服務費，總共多少？"}]

# ---- 第一次呼叫：附上工具說明書 ----
r1 = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                            tools=TOOL_SCHEMAS, messages=messages)
print("第一次回應 stop_reason =", r1.stop_reason)

for block in r1.content:
    print(" 區塊類型:", block.type)
    if block.type == "tool_use":
        print("   模型想呼叫:", block.name, json.dumps(block.input, ensure_ascii=False))

# ---- 把模型的回覆原封不動放進歷史 ----
messages.append({"role": "assistant", "content": r1.content})

# ---- 由「我們」執行工具，並把結果包成 tool_result ----
tool_results = []
for block in r1.content:
    if block.type == "tool_use":
        output, is_error = run_tool(block.name, block.input)
        print(f"   我們執行結果 → {output}")
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": block.id,   # 必須對應到該次 tool_use 的 id
            "content": output,
            "is_error": is_error,
        })

messages.append({"role": "user", "content": tool_results})

# ---- 第二次呼叫：模型看到結果後，產生最終答案 ----
r2 = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                            tools=TOOL_SCHEMAS, messages=messages)
print("\n第二次回應 stop_reason =", r2.stop_reason)
print("最終答案：", "".join(b.text for b in r2.content if b.type == "text"))

# 思考題：如果問題需要先查時間、再計算，兩次呼叫夠嗎？
# → 不夠。「重複這個流程直到模型說完」，就是下一階段的 Agent 迴圈。
