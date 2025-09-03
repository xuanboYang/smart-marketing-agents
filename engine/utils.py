import json
import re
from typing import Union, Dict, Any, Optional


def safe_json_loads(s: str):
    try:
        return json.loads(s)
    except:
        return {"error": "无法解析JSON", "raw": s}


def safe_extract_json(text: str) -> Dict[str, Any]:
    """
    安全地从文本中提取并解析 JSON。
    支持格式：```json{...}```, ```{...}```, {...} 等。

    :param text: 包含 JSON 的原始字符串
    :return: 字典，包含 'success', 'data', 'error', 'raw_extracted' 等字段
    """
    result = {
        "success": False,
        "data": None,
        "error": None,
        "raw_extracted": None  # 便于调试
    }

    if not isinstance(text, str) or not text.strip():
        result["error"] = "输入为空或非字符串"
        return result

    text = text.strip()

    # 🔍 步骤1：优先匹配 ```json ... ``` 或 ``` ... ```
    pattern = r"```(?:json|JSON|)\s*\n?(.*?)\n?\s*```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)

    if match:
        json_str = match.group(1).strip()
    else:
        # 🔍 步骤2：尝试直接匹配最外层 { ... } 或 [ ... ]
        # ✅ 正确：匹配第一个 { ... } 或 [ ... ]
        brace_match = re.search(r"(\{[\s\S]*?\}|\[[\s\S]*?\])", text, re.DOTALL)
        if brace_match:
            json_str = brace_match.group(1).strip()
        else:
            result["error"] = "未找到 JSON 代码块或对象/数组"
            return result

    # 🛠 步骤3：预处理修复常见问题
    try:
        # 修复1：移除对象/数组末尾的多余逗号
        json_str = re.sub(r",\s*([}\]])", r"\1", json_str)

        # 修复2：移除行内注释（仅限 // ... 到行尾）
        json_str = re.sub(r"//.*?$", "", json_str, flags=re.MULTILINE)

        # 修复3：移除多行注释 /* ... */
        json_str = re.sub(r"/\*[\s\S]*?\*/", "", json_str)

        # 修复4：将单引号替换为双引号（谨慎！仅当无双引号时）
        if '"' not in json_str.replace("'", ''):
            json_str = re.sub(r"'([^']*)':", r'"\1":', json_str)  # 键
            json_str = re.sub(r": '([^']*)'", r': "\1"', json_str)  # 值

        json_str = json_str.strip()
        if not json_str:
            result["error"] = "JSON 内容为空（可能被注释或格式错误)"
            return result

        result["raw_extracted"] = json_str  # 保留原始提取内容用于调试

        # 🧪 步骤4：尝试解析
        data = json.loads(json_str)
        result["success"] = True
        result["data"] = data

    except json.JSONDecodeError as e:
        result["error"] = f"JSON 解析失败: {str(e)} (第 {e.lineno} 行, 第 {e.colno} 列)"
    except Exception as e:
        result["error"] = f"其他错误: {str(e)}"

    return result["data"]
