"""
階段 1：最基本的 LLM API 呼叫
------------------------------
重點：LLM API 本質上是「一個函式」——丟進 messages，拿回文字。
它沒有記憶、不會上網、不會執行任何東西。

執行：python 01_basic_call.py
"""
import anthropic
from config import MODEL, MAX_TOKENS

client = anthropic.Anthropic()  # 自動讀取環境變數 ANTHROPIC_API_KEY

response = client.messages.create(
    model=MODEL,
    max_tokens=MAX_TOKENS,
    system="你是一位說話簡潔的台灣工程師導師。",  # system：設定角色與規則
    messages=[
        {"role": "user", "content": "用三句話解釋什麼是 API？"},
    ],
)

# response.content 是「內容區塊（block）」的列表，不是單純字串！
# 現在只有文字區塊；到了階段 3 會出現 tool_use 區塊。
print("=== 回覆 ===")
print(response.content[0].text)

print("\n=== 看看回傳物件裡有什麼 ===")
print("stop_reason :", response.stop_reason)   # end_turn = 自然說完
print("input tokens:", response.usage.input_tokens)
print("output tokens:", response.usage.output_tokens)
