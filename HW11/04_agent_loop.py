"""
階段 4：Agent 迴圈（最小版本，約 20 行核心）
--------------------------------------------
重點：Agent = 把階段 3 放進 while 迴圈。
模型自己決定「要不要用工具、用哪個、用幾次」，直到它認為完成為止。

執行：python 04_agent_loop.py
"""
import anthropic
from config import MODEL, MAX_TOKENS
from tools import TOOL_SCHEMAS, run_tool

client = anthropic.Anthropic()

task = "請把現在的台北時間與紐約時間寫進 time.txt，然後讀回來確認內容，最後告訴我兩地時差幾小時。"
messages = [{"role": "user", "content": task}]

for step in range(1, 11):  # 最多 10 圈，避免無限迴圈燒錢
    response = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                                      tools=TOOL_SCHEMAS, messages=messages)
    messages.append({"role": "assistant", "content": response.content})

    # 結束條件：模型不再要求工具 → 任務完成
    if response.stop_reason != "tool_use":
        print(f"\n✅ 完成（共 {step} 輪）")
        print("".join(b.text for b in response.content if b.type == "text"))
        break

    # 否則：執行它要的所有工具，把結果送回去，進入下一圈
    results = []
    for block in response.content:
        if block.type == "tool_use":
            output, is_error = run_tool(block.name, block.input)
            print(f"[第 {step} 輪] {block.name}({block.input}) → {output[:80]}")
            results.append({"type": "tool_result", "tool_use_id": block.id,
                            "content": output, "is_error": is_error})
    messages.append({"role": "user", "content": results})
else:
    print("⚠️ 達到最大輪數仍未完成")
