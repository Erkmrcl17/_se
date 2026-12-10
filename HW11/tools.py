"""
tools.py — Agent 的「手和腳」
-----------------------------
工具 = (1) 一份給模型看的「說明書」(schema)  +  (2) 一個真正會執行的 Python 函式。
模型只會「提出」想呼叫哪個工具與參數，實際執行的永遠是你的程式碼。
"""
import ast
import operator
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# 檔案工具只能在這個資料夾內活動（安全邊界 / sandbox）
WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)


# ---------- 工具的實作（普通 Python 函式）----------

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def calculator(expression: str) -> str:
    """安全的計算機：用 ast 解析，而不是 eval()，避免執行任意程式碼。"""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("指數太大")
            return _OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("不支援的運算式")

    return str(ev(ast.parse(expression, mode="eval").body))


def get_current_time(timezone: str = "Asia/Taipei") -> str:
    """LLM 不知道現在幾點——這種「即時資訊」就要靠工具。"""
    return datetime.now(ZoneInfo(timezone)).strftime("%Y-%m-%d %H:%M:%S %Z")


def _safe_path(filename: str) -> Path:
    path = (WORKSPACE / filename).resolve()
    if not path.is_relative_to(WORKSPACE.resolve()):
        raise PermissionError("只能存取 workspace 資料夾內的檔案")
    return path


def list_files() -> str:
    files = sorted(p.name for p in WORKSPACE.iterdir() if p.is_file())
    return "\n".join(files) if files else "(workspace 是空的)"


def read_file(filename: str) -> str:
    return _safe_path(filename).read_text(encoding="utf-8")


def write_file(filename: str, content: str) -> str:
    _safe_path(filename).write_text(content, encoding="utf-8")
    return f"已寫入 {filename}（{len(content)} 字元）"


# ---------- 工具的「說明書」（JSON Schema，給模型看）----------
# description 非常重要：模型就是靠它決定「何時」以及「如何」使用工具。

TOOL_SCHEMAS = [
    {
        "name": "calculator",
        "description": "計算數學運算式，支援 + - * / // % ** 與括號。"
                       "任何需要精確數字計算的時候都應該使用，不要心算。",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "例如 '(12 + 8) * 3 / 4'"}
            },
            "required": ["expression"],
        },
    },
    {
        "name": "get_current_time",
        "description": "取得指定時區的目前日期與時間。",
        "input_schema": {
            "type": "object",
            "properties": {
                "timezone": {"type": "string",
                             "description": "IANA 時區名稱，預設 Asia/Taipei，例如 America/New_York"}
            },
        },
    },
    {
        "name": "list_files",
        "description": "列出 workspace 資料夾中的所有檔案。",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "讀取 workspace 中某個文字檔的內容。",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "檔名，例如 notes.txt"}},
            "required": ["filename"],
        },
    },
    {
        "name": "write_file",
        "description": "在 workspace 中建立或覆寫一個文字檔。",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "content": {"type": "string", "description": "要寫入的完整文字內容"},
            },
            "required": ["filename", "content"],
        },
    },
]

# 名稱 → 函式 的對照表，執行工具時用
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "get_current_time": get_current_time,
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
}


def run_tool(name: str, tool_input: dict) -> tuple[str, bool]:
    """執行工具。回傳 (結果文字, 是否出錯)。
    重點：工具出錯時『不要讓程式崩潰』，而是把錯誤訊息回報給模型，
    它常常能自己看懂錯誤、修正參數後重試——這是 Agent 韌性的來源。"""
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return f"找不到工具：{name}", True
    try:
        return str(func(**tool_input)), False
    except Exception as e:  # noqa: BLE001
        return f"工具執行失敗：{type(e).__name__}: {e}", True
