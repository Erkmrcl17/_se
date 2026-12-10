"""config.py — 全部範例共用的設定。"""
import os

# 模型名稱可用環境變數覆蓋；最新模型清單請見 https://docs.claude.com
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
MAX_TOKENS = 1024
