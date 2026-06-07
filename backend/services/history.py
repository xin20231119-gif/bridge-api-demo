import json
import os
from typing import List, Dict, Any

_DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/inspection_history.json")

def _load() -> Dict[str, Any]:
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def get_history(bridge_id: str) -> Dict[str, Any]:
    """返回指定桥梁的历史整治记录和趋势提示。"""
    data = _load()
    bridge_data = data.get(bridge_id, {})
    return {
        "records": bridge_data.get("records", []),
        "trend_warning": bridge_data.get("trend_warning", "暂无历史整治趋势数据")
    }
