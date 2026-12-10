"""
階段 2：多輪對話（記憶）＋ 串流輸出
-----------------------------------
重點：LLM 本身「沒有記憶」。所謂記憶，就是你每次都把完整的歷史
(messages 列表) 重新送給它。這個 list 就是 Agent 的「短期記憶」。

執行：python 02_chat_memory.py   （輸入 exit 離開）
"""
import anthropic
from config import MODEL, MAX_TOKENS

client = anthropic.Anthropic()
SYSTEM = "你是友善的助理，請用繁體中文回答，保持簡短。"

messages = []  # ← 這個 list 就是「記憶」

while True:
    user_input = input("\n你：").strip()
    if user_input.lower() in {"exit", "quit"}:
        break

    messages.append({"role": "user", "content": user_input})

    print("Claude：", end="", flush=True)
    # 串流：邊產生邊顯示，使用者體驗更好
    with client.messages.stream(
        model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM, messages=messages
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        final = stream.get_final_message()
    print()

    # 關鍵：把助理的回覆也存回歷史，下一輪它才「記得」自己說過什麼
    messages.append({"role": "assistant", "content": final.content})
